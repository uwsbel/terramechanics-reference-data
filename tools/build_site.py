"""Generate the Quarto site pages under site/ from the repository's CSV and JSON files.

Usage:
    python tools/build_site.py            # write site/**/*.qmd and copy thumbnails from the cache
    python tools/build_site.py --check    # regenerate into a temporary directory and compare
                                          # byte for byte with site/; exit 1 on any difference

Rules (docs/MAINTAINING.md, "Website"): every page is a generated view; no fact is typed here.
Each page ends with a note naming its inputs and the regeneration command, as an HTML comment in the
page source (a reader of the website does not see it). Nothing time- or
commit-dependent is written into a page body: the footer with commit and render date is written
at render time by tools/render_site.py into site/_footer.html, which is not committed. Output is
deterministic: sorted keys, fixed formatting, LF line endings, UTF-8.

Thumbnails: page images are rendered by tools/render_pages.py into work/site-cache/<source>/thumb110/
(outside git) and copied into site/img/<source>/ (ignored by git through *.png) so Quarto can
include them. A missing thumbnail is reported, never invented.
"""

import csv
import json
import math
import re
import shutil
import statistics
import sys
import tempfile
from collections import Counter, OrderedDict, defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from to_si import FACTORS, to_si  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
CACHE = ROOT / "work" / "site-cache" / "bendix-1968-vol1" / "thumb110"
IMG_REL = "img/1968"
# Volume II (NASA CR-92215) thumbnails live in their own cache and image folder.
CACHE2 = ROOT / "work" / "site-cache" / "bendix-1968-vol2" / "thumb110"
IMG_REL2 = "img/1968-vol2"
# The WES Lunar Roving Vehicle wheel reports (D-057): their tables, printed sideways, are rendered upright
# (tools/render_pages.py --rotate 90) into a cache of their own; their records get a page of their own (page_wes_record).
WES = {
    "wes-m71-10-rpt1": {"n": "1", "short": "WES M-71-10 Rpt. 1", "img": "img/wes-rpt1",
                        "cache": ROOT / "work" / "site-cache" / "wes-m71-10-rpt1" / "thumb110"},
    "wes-m71-10-rpt2": {"n": "2", "short": "WES M-71-10 Rpt. 2", "img": "img/wes-rpt2",
                        "cache": ROOT / "work" / "site-cache" / "wes-m71-10-rpt2" / "thumb110"},
}
# Files the public release leaves out (tools/make_public_release.py passes its EXCLUDE to generate): the pages that render
# or link them are left out of the public site, so no page points at a file a reader cannot open. Empty for this
# repository's own site, which shows everything. A file that is not there counts as left out too, so this script also
# builds the public site from a checkout of the public repository (Codex's review of the export, 2026-11-23).
PRIVATE = ()


def private(rel):
    return (bool(PRIVATE) and rel.startswith(PRIVATE)) or not (ROOT / rel).exists()


# Plots of recovered observations and overlays of the readings on the page, built by
# tools/figures/build_plot_cache.py (needs matplotlib), copied like the thumbnails.
PLOTS = ROOT / "work" / "site-cache" / "plots"
IMG_PLOTS = "img/plots"
OVERLAYS = ROOT / "work" / "site-cache" / "overlays"
IMG_OVERLAYS = "img/overlays"
REGEN = "python tools/build_site.py"
SOURCE_CITE = "AM-68-1 Vol. I"
# The DOI that stands for all versions of the data set and always leads to the newest version. It comes from the Zenodo
# record of the data set (the box "Cite all versions" on https://doi.org/10.5281/zenodo.24477009). CITATION.cff holds
# only the DOI of one version, so the all-versions DOI is typed here and nowhere else.
ZENODO_ALL_VERSIONS_DOI = "10.5281/zenodo.24477008"
# The versions of the data set whose website text was revised for clarity after the version was archived on Zenodo, with
# the data left unchanged. For these versions only, the Download page (the About page's "How to cite" until round 4 of the
# site text) says that the archived file holds the older text. Add a version here when its website text is revised after its archive, and not before, so that the
# page never reports a revision that did not happen.
WEBSITE_TEXT_REVISED_AFTER_ARCHIVE = ("1.0.0",)
# The data license named in CITATION.cff (an SPDX id), in words for the Download page: name, short name, address.
DATA_LICENSES = {"CC-BY-4.0": ("Creative Commons Attribution 4.0 International license", "CC BY 4.0",
                               "https://creativecommons.org/licenses/by/4.0/")}

# ----------------------------------------------------------------------------- helpers

def read_csv(rel):
    with (ROOT / rel).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def read_json(rel):
    return json.loads((ROOT / rel).read_text(encoding="utf-8"))


def esc(s):
    """Escape a cell for a Markdown pipe table."""
    return (s or "").replace("|", "\\|").replace("\n", " ").strip()


def status_span(s):
    s = (s or "").strip()
    return f'[{s}]{{.status .status-{s}}}' if s else ""


LONG_CODE = re.compile(r"(?<![^\s|])[\w;,.\-]{25,}(?![^\s|])")   # a code with no space, such as a list of read flags


def breakable(cell):
    """A long code with no spaces gets line-break opportunities after `_`, `;` and `,`, so it cannot force its
    column wide and squeeze the others (2026-11-19, Dan's look at the soils table). Only plain text: a cell with a
    code span, a link or HTML is left alone, since a `<wbr>` inside a code span shows literally and one inside an
    attribute changes it (Codex's review)."""
    if any(ch in cell for ch in "`<>[]="):
        return cell
    return LONG_CODE.sub(lambda m: re.sub(r"([_;,])", r"\1<wbr>", m.group(0)), cell)


def table(headers, rows, caption=None, num_cols=(), widths=None):
    """A pipe table. site/table-wrap.lua puts every table in a box that scrolls sideways when the table is wider
    than the text column, so a wide table never runs under the page's table of contents (2026-11-19), and sets the
    column widths from the content (2026-11-20); Pandoc's equal widths from the separator dashes stay off
    (`tbl-colwidths: false` in site/_quarto.yml). `widths` is kept for the callers' record of the intended proportions
    and only orders the separator dashes."""
    seps = ["-" * max(4, int(w)) for w in widths] if widths else ["----"] * len(headers)
    out = ["| " + " | ".join(headers) + " |",
           "| " + " | ".join(sp[:-1] + ":" if h in num_cols else sp[:-1] if not widths else sp for h, sp in zip(headers, seps)) + " |"]
    for r in rows:
        out.append("| " + " | ".join(c if c.startswith(("[", "![")) else breakable(esc(c)) for c in r) + " |")
    if caption:
        out += ["", f": {caption}"]
    return "\n".join(out)


def page(title, body, inputs, extra_yaml=None, depth=0, reader=False):
    # the sonic modulus as the plots write it (2026-11-21, Dan); the data files keep the ASCII name "rho c^2"
    title, body = str(title).replace("rho c^2", "ρc²"), body.replace("rho c^2", "ρc²")
    front = ["---", f"title: {json.dumps(str(title))}"]
    if extra_yaml:
        for k, v in extra_yaml.items():
            if isinstance(v, (list, dict)):
                front.append(f"{k}:")
                if isinstance(v, list):
                    front += [f"  - {json.dumps(x)}" for x in v]
                else:
                    front += [f"  {kk}: {json.dumps(vv)}" for kk, vv in v.items()]
            elif isinstance(v, bool):
                front.append(f"{k}: {str(v).lower()}")
            else:
                front.append(f"{k}: {json.dumps(str(v))}")
    front += ["---", ""]
    text = (f"Generated view. Inputs: {', '.join('`' + i + '`' for i in inputs)}. "
            f"Regenerate with `{REGEN}`; do not edit this file, fix the inputs.")
    # Every page keeps the maintainers' note in its source only, as an HTML comment that a reader of the website does not
    # see (plan v3, A6.8, for the reader pages; all pages since the site text revision of 2026-11-28, decided with Codex:
    # the note had shown on public pages since v1.0.0). `reader` is kept for the callers' record of which pages are
    # reader pages. An HTML comment may not hold "--": the inputs and REGEN hold none.
    return "\n".join(front) + body.rstrip() + f"\n\n<!-- {text} -->\n"


MISSING = {"nr": "*not reported*", "nye": "*not yet extracted*", "unr": "*unreadable*",
           "conf": "*conflicting evidence*", "na": "*not applicable*"}


def missing(v, key="nr"):
    return v if (v or "").strip() else MISSING[key]


def nums(s):
    return [float(x) for x in re.findall(r"\d+\.?\d*", s or "")]


def fmt(v, nd):
    return f"{v:.{nd}f}"


def grp(s):
    """Thousands separators in the numbers of a prose string that this script formatted (8462 N/m³ -> 8,462 N/m³), as
    the site's style asks for numbers of four digits or more. Only for numbers the script computed: never on a string
    that may hold an id, a year, a page or a figure number (Wedron 4040, AM-68-1)."""
    return re.sub(r"(?<![\w.,-])(\d{4,})(?![\w,])", lambda m: f"{int(m.group(1)):,}", s)


def conv_text(s, from_unit, to_unit, nd, to_label):
    """Convert every number in a printed string; keep the words (to, approx) between them."""
    if not (s or "").strip():
        return ""
    out = s
    for x in sorted(set(re.findall(r"\d+\.?\d*", s)), key=len, reverse=True):
        out = out.replace(x, "\u0000" + x + "\u0000")
    parts = out.split("\u0000")
    res = []
    for p in parts:
        if re.fullmatch(r"\d+\.?\d*", p):
            res.append(grp(fmt(to_si(float(p), from_unit, to_unit), nd)))
        else:
            res.append(p)
    return "".join(res).strip() + f" {to_label}"


def inch_text(s):
    """'18 by 36' -> '0.457 by 0.914 m'; '4 inch cylinder' -> '0.102 m cylinder'."""
    if not (s or "").strip():
        return ""
    if re.search(r"\bft\b", s):   # a bed printed in feet ('18 by 12 ft', the model-drop bed): feet, not inches
        # an exact conversion without trailing zeros ('5 ft' is 1.524 m; cold read 5, finding 25: "1.5240 m")
        t = re.sub(r"\d+(?:\.\d+)?(?=\s*(?:by|ft\b))",
                   lambda m: f"{float(m.group(0)) * 0.3048:.4f}".rstrip("0").rstrip(".") + " m", s)
        t = re.sub(r" m ft\b", " m", t)
        # a depth in inches beside it ('soil depth 11 to 12 in', the drag bins): both ends of a range converted
        t = re.sub(r"(\d+(?:\.\d+)?)(\s+to\s+)(\d+(?:\.\d+)?)\s*(?:in|inch|inches)\b",
                   lambda m: f"{fmt(float(m.group(1)) * 0.0254, 4)} m{m.group(2)}{fmt(float(m.group(3)) * 0.0254, 4)} m", t)
        # and a single depth in inches ('RS intermediate beds 18 in thick', the model-drop table, 2026-11-20), a mixed
        # fraction whole ('2 1/2 in' is 2.5 in, not 2 and 1/(2 in): Codex's review)
        return re.sub(r"(?<![\d./-])(\d+(?:\s+|-)\d+/\d+|\d+/\d+|\d+(?:\.\d+)?)\s*(?:in|inch|inches)\b",   # '2 1/2', '2-1/2'
                      lambda m: f"{fmt(sum(float(Fraction(p)) for p in re.split(r'\s+|-', m.group(1))) * 0.0254, 4)} m", t)
    def rep(m):
        v = m.group(0).replace("-", " ")
        tot = 0.0
        for tok in v.split():
            if "/" in tok:
                a, b = tok.split("/"); tot += float(a) / float(b)
            else:
                tot += float(tok)
        return fmt(tot * 0.0254, 4) + " m"
    # the last number of '108 by 36' is followed by nothing; without the $ it stayed in inches
    t = re.sub(r"\d+(?:-\d+/\d+)?(?:\.\d+)?(?=\s*(?:inch|in\b|by|$))", rep, s)
    t = t.replace(" inch", "").replace(" m by ", " m by ")
    return t

# ----------------------------------------------------------------------------- data

def load():
    d = {}
    d["experiments"] = read_csv("data/experiments/index.csv")
    d["experiments_meta"] = read_json("data/experiments/index.json")
    d["materials"] = read_csv("data/materials/materials.csv")
    d["materials_meta"] = read_json("data/materials/materials.json")
    d["figures"] = read_csv("corpus/1968/figures.csv")
    d["figures_meta"] = read_json("corpus/1968/figures.json")
    d["figures_vol2"] = read_csv("corpus/1968-vol2/figures.csv")
    d["figures_vol2_meta"] = read_json("corpus/1968-vol2/figures.json")
    d["register"] = read_csv("sources/register.csv")
    # every record's source must carry the register's website columns; a source added without them stops the build
    # here, with the row named, instead of producing pages that name no source
    check_sources(d)
    d["leads"] = read_csv("sources/leads.csv")
    d["audits"] = read_csv("qa/audits.csv")
    d["decisions"] = read_csv("docs/decisions.csv")
    d["insights"] = sorted(p.name for p in (ROOT / "insights").glob("*.md"))
    d["observation_files"] = sorted(p.relative_to(ROOT).as_posix()
                                    for p in (ROOT / "data" / "experiments").glob("*/observations.csv"))
    d["reviews"] = sorted(p.relative_to(ROOT).as_posix() for p in (ROOT / "qa").glob("*/review.md"))
    d["fig_by_id"] = {r["id"]: r for r in d["figures"]}
    d["fig2_by_id"] = {r["id"]: r for r in d["figures_vol2"]}
    d["mat_by_no"] = {m["soil_no"]: m for m in d["materials"]}
    d["cells_by_id"] = {c["experiment_id"]: c for c in d["experiments_meta"]["cells"]}
    alts = {}
    for a in d["experiments_meta"]["descriptive_alternates"]:
        alts.setdefault(a["experiment_id"], []).append(a)
    d["alts_by_id"] = alts
    d["thumbs"] = {p.stem: p for p in CACHE.glob("p*.png")} if CACHE.exists() else {}
    d["thumbs2"] = {p.stem: p for p in CACHE2.glob("p*.png")} if CACHE2.exists() else {}
    d["plots"] = {p.stem: p for p in PLOTS.glob("*.png")} if PLOTS.exists() else {}
    d["overlays"] = {p.stem: p for p in OVERLAYS.glob("*.png")} if OVERLAYS.exists() else {}
    d["observations"] = {}
    for p in (ROOT / "data" / "experiments").glob("*/observations.csv"):
        meta_p = p.with_name("series.json")
        d["observations"][p.parent.name] = {"rows": read_csv(p.relative_to(ROOT).as_posix()),
                                             "meta": read_json(meta_p.relative_to(ROOT).as_posix()) if meta_p.exists() else {}}
    d["runs"] = {}   # records of kind run-table: a printed table of runs (tools/build_run_table.py, D-050)
    for p in (ROOT / "data" / "experiments").glob("*/runs.csv"):
        meta_p = p.with_name("runs.json")
        d["runs"][p.parent.name] = {"rows": read_csv(p.relative_to(ROOT).as_posix()),
                                    "meta": read_json(meta_p.relative_to(ROOT).as_posix()) if meta_p.exists() else {}}
    # the WES wheel reports (D-057): their table indexes and page thumbnails, by source
    d["wes_tables"], d["wes_thumbs"], d["wes_notes"] = {}, {}, []
    for src, w in WES.items():
        p = ROOT / "corpus" / src / "tables.csv"
        if p.exists():
            d["wes_tables"].update({t["id"]: dict(t, source_id=src) for t in read_csv(p.relative_to(ROOT).as_posix())})
        p = ROOT / "corpus" / src / "table-notes.csv"   # the source's own inconsistencies, from the batch reviews
        if p.exists():
            d["wes_notes"] += read_csv(p.relative_to(ROOT).as_posix())
        d["wes_thumbs"][src] = {q.stem: q for q in w["cache"].glob("p*.png")} if w["cache"].exists() else {}
    p = ROOT / "data" / "materials" / "wes-soil-conditions.csv"
    d["wes_soils"] = read_csv(p.relative_to(ROOT).as_posix()) if p.exists() else []
    d["wes_soils_meta"] = read_json(p.with_suffix(".json").relative_to(ROOT).as_posix()) if p.with_suffix(".json").exists() else {}
    return d


def counters(d):
    ex = d["experiments"]
    single = [r for r in ex if r["kind"] == "single"]
    complete = [r["experiment_id"] for r in ex if r["setup_status"] == "complete"]
    # Shown on Project records only. Until the site text revision of 2026-11-28 the first row left out the run tables, and
    # the audit row did not say what one row of qa/audits.csv is. Cold read 4 (reader F, items 10 and 26): the complete
    # setups are named, and "bin", "bin samples" and "experiment index" are explained.
    return OrderedDict([
        ("Records", (len(ex), "records of the data set, of every kind (single tests, run tables, averaged and derived "
                     "series, correlations, text summaries, and soil samples taken from a test bin): the rows of the "
                     "experiment index, `data/experiments/index.csv`, the list of all records")),
        ("Single physical tests", (len(single), "records of kind `single`, each one physical test on one soil bed; the "
                                   "physical tests in the rows of a run table are not counted here")),
        ("Records with a complete printed setup", (len(complete),
                                                  "records for which the report prints the bed state, the tool's geometry, "
                                                  "the bin (the container of the soil bed, with its size) and the loading "
                                                  "rate: " + ", ".join(f"[{i}](../experiments/{i}.qmd)" for i in complete))),
        ("Records with points read off a figure", (len(d["observation_files"]), "records with an `observations.csv` file "
                                                   "under `data/experiments/`, holding points read off a figure of the report")),
        ("Human audit answers recorded", (len(d["audits"]), "rows of `qa/audits.csv`, each one human reviewer's answer on "
                                          "one point" + (" or table cell" if table_cell_audits(d) else "")
                                          + "; agreement between the two AI readings is not an audit")),
    ])


# The state word of a chart whose axis is the relative density of a numbered soil (the density charts and the friction
# angle charts of Volume II, Appendix A): the chart covers every state of the soil, so the soil table's state word of the
# numbered soil ("loose" for soil No. 2, PS Loose) would be wrong (cold read 5, finding 11; 8 records as of 2026-11-28).
ALL_DENSITIES = "all densities (the chart spans relative density 0 to 1)"


def state_of_row(d, r):
    if r["soil_no"] in d["mat_by_no"]:
        m = d["mat_by_no"][r["soil_no"]]
        if axis_of(plot_axes(d, r), r"relative density|\bdr\b"):
            return m["family"], ALL_DENSITIES
        return m["family"], m["state"]
    fam = r["soil_family"] or "unknown"
    if r["soil_no_status"] == "conflict":
        return fam, "conflicting evidence"
    sp = r["state_printed"].lower()
    # every state the printed text names, in printed order: a record of several beds (a run table) names each
    found = sorted({{"inter": "intermediate"}.get(w, w): sp.find(w) for w in ("dense", "intermediate", "inter", "loose")
                    if w in sp and not (w == "inter" and "intermediate" in sp)}.items(), key=lambda kv: kv[1])
    words = [w for w, _ in found]
    state = (" and ".join(words) + " (printed; not a numbered soil)") if words else "state not printed"
    return fam, state


def coverage(d):
    cells = Counter(); types = set()
    for r in d["experiments"]:
        if r["kind"] != "single":
            continue
        fam, state = state_of_row(d, r)
        for t in r["test_type"].split(";"):
            cells[(fam, state, t)] += 1; types.add(t)
    types = sorted(types)
    keys = sorted({(f, s) for (f, s, _) in cells})
    return types, keys, cells


def thumb(d, pdf_page, width=None, depth=1, vol=1):
    name = f"p{int(pdf_page):04d}"
    thumbs, img_rel = (d["thumbs"], IMG_REL) if vol == 1 else (d["thumbs2"], IMG_REL2)
    if name not in thumbs:
        return f"*thumbnail not rendered (PDF {pdf_page})*"
    rel = "../" * depth + f"{img_rel}/{name}.png"
    # a sized thumbnail opens full size on click too: the figures page says so (Codex's review, 2026-11-20)
    w = f"{{width={width} .lightbox}}" if width else "{.lightbox}"
    return f"![{'' if vol == 1 else 'Vol. II '}PDF page {pdf_page}]({rel}){w}"


def copy_thumbs(d, out_dir):
    copied, missing = 0, []
    for figs, thumbs, img_rel in ((d["figures"], d["thumbs"], IMG_REL), (d["figures_vol2"], d["thumbs2"], IMG_REL2)):
        dst = out_dir / img_rel
        dst.mkdir(parents=True, exist_ok=True)
        needed = {f"p{int(r['pdf_page']):04d}" for r in figs}
        for name in sorted(needed):
            src = thumbs.get(name)
            if src and not (dst / src.name).exists():
                shutil.copy2(src, dst / src.name); copied += 1
        missing += sorted(f"{img_rel}/{n}" for n in needed if n not in thumbs)
    # Plots and overlays: every cached image is copied (they are regenerated with the data).
    for cache, img_rel in ((d["plots"], IMG_PLOTS), (d["overlays"], IMG_OVERLAYS)):
        dst = out_dir / img_rel
        dst.mkdir(parents=True, exist_ok=True)
        for src in cache.values():
            if not (dst / src.name).exists() or (dst / src.name).stat().st_mtime < src.stat().st_mtime:
                shutil.copy2(src, dst / src.name); copied += 1
    for vol, pdf in sorted(LINKED_PAGES):   # pages a citation opens (page_link); rendered by tools/render_pages.py
        thumbs, img_rel = (d["thumbs"], IMG_REL) if vol == 1 else (d["thumbs2"], IMG_REL2)
        src = thumbs.get(f"p{pdf:04d}")
        if src and not (out_dir / img_rel / src.name).exists():
            shutil.copy2(src, out_dir / img_rel / src.name); copied += 1
        elif not src:
            missing.append(f"{img_rel}/p{pdf:04d}")
    for r in d["experiments"]:   # the sheets of the WES tables, rendered upright in their own cache (D-057)
        if r["source_id"] in WES:
            src = r["source_id"]
            dst = out_dir / WES[src]["img"]
            dst.mkdir(parents=True, exist_ok=True)
            for p in wes_sheet_pages(d, d["runs"].get(r["experiment_id"], {}).get("meta", {}).get("figure_id", "")):
                q = d["wes_thumbs"].get(src, {}).get(f"p{p:04d}")
                if q and not (dst / q.name).exists():
                    shutil.copy2(q, dst / q.name); copied += 1
                elif not q:
                    missing.append(f"{WES[src]['img']}/p{p:04d}")
    for exp in d["observations"]:
        if exp not in d["plots"]:
            missing.append(f"{IMG_PLOTS}/{exp}")
    return copied, missing


def observations_section(d, i):
    """The recovered-data section of an experiment page: plots, overlays, counts, calibrations, files."""
    obs = d["observations"].get(i)
    if not obs:
        return []
    rows, meta = obs["rows"], obs["meta"]
    fig_id = meta.get("figure_id", "")
    figs = meta.get("figures") or [fig_id]   # a record from several figures (series.json `figures`, 2026-11-19)
    panels_m = meta.get("panels", {})
    if len(figs) > 1:
        per = {f: sum(1 for r in rows if panels_m.get(r["panel"], {}).get("figure_id") == f) for f in figs}
        src = "; ".join(f"{n} from {f}" for f, n in per.items())
    else:
        src = f"from {fig_id or 'the figure'}"
    b = ["## Recovered observations", ""]
    # The values beside the SI ones are in the units of the plot: read off a curve, they were never printed (until
    # 2026-11-28: "the printed-unit values"). The bounds sentence of series.json says "plus the location error of the two
    # lines around it", which Codex's fact check of 2026-11-28 found inexact (the map varies the point and the grid-line
    # positions together); it is reworded here, not quoted, until series.json is regenerated with the new wording.
    # From 2026-11-28 (Codex's phase-2 fact check) the sentence names the five evaluated positions of
    # tools/calibrate_axes.py (interval_ends) instead of "over the point's pixel interval", which suggested a continuous search.
    b.append(f"{len(rows)} points ({src}) read by two independent AI readings and reconciled "
             f"(batch `{meta.get('batch', '')}`, rules `{meta.get('reading_rules', '')}`). Values are SI; the values in the "
             "units of the plot and the pixel coordinates on the page image are kept beside them, so every point can be "
             "checked against the scan. Reading bounds are plus-or-minus half-widths: `x_read_bound` and `y_read_bound` in "
             "the units of the plot, `x_bound_si` and `y_bound_si` in SI. Each is the largest change of the value on the "
             "piecewise map between the verified grid lines, evaluated at the center and the four corners of the point's "
             "pixel box with both bracketing grid lines shifted to the ends of their location-error intervals (decision "
             # D-026 amends D-025 (cold read 5, finding 18); the Decisions page lists both
             "D-025, as amended by D-026 on the [Decisions](../decisions.qmd) page; the global calibration residual is not "
             "added). They are not standard deviations.")
    b.append("")
    if "FC-1B" in figs:   # the one figure whose differences were not settled blind (qa/curves-pilot-b1/review.md)
        b.append("Fig. C-1B of Volume II was the first figure read. Many of the differences between its two readings were "
                 "settled before the blind procedure with two AI reviewers was in place: Claude re-read the scanned figure, "
                 "knowing which reading was whose. The note of each point (column `note`) records how its decision was made.")
        b.append("")
    # D-019: the scan overlays are shown once per figure, on the Figures page; until 2026-11-28 every provenance page of a
    # figure's records repeated them (cold read 5, finding 29). The page links the figure's anchor instead.
    ov_figs = [f for f in figs if any(k.startswith(f + "-") for k in d["overlays"])]
    if ov_figs:
        b.append("Both AI readings drawn on the page image: "
                 + "; ".join(f"[{fig_label(f)}](../figures/index.qmd#check-{re.sub(r'[^a-z0-9]+', '-', f.lower())})"
                             for f in ov_figs)
                 + ", on the Figures page (the canonical reading of each panel is named in the batch review).")
        b.append("")
    pts = meta.get("points", {})
    b.append(table(["panel", "quantity (x)", "quantity (y)", "points"],
                   [[p + (f" ({v['figure_id']} panel {v['figure_panel']})" if v.get("figure_id") else ""),
                     f"{v['x_quantity']} ({v['x_unit_si']}, from {v['x_unit_native']})", f"{v['y_quantity']} ({v['y_unit_si']}, from {v['y_unit_native']})",
                     str(pts.get("by_panel", {}).get(p, ""))] for p, v in sorted(meta.get("panels", {}).items(), key=lambda kv: int(kv[0]))]))
    for p, v in sorted(panels_m.items(), key=lambda kv: int(kv[0])):   # a panel's relation and note (series.json)
        extra = "; ".join(x for x in (f"{v['relation']}" if v.get("relation") else "", v.get("note", "")) if x)
        if extra:
            b.append(f"Panel {p}: {extra.rstrip('.')}.")
            b.append("")
    for br in meta.get("breaks", []):
        b.append(f"Panel {br['panel']}, {br['series_id']}: the line is broken after {br['after']['source']} sample "
                 f"{br['after']['sequence']}: {br['reason']}.")
        b.append("")
    b.append("")
    b.append("Points by status: " + ", ".join(f"{status_span(k)} {v}" for k, v in sorted(pts.get("by_status", {}).items()))
             + "; by kind: " + ", ".join(f"`{k}` {v}" for k, v in sorted(pts.get("by_kind", {}).items())) + ".")
    b.append("")
    cal_rows = []
    for reader, panels in meta.get("calibrations", {}).items():
        for pname, c in panels.items():
            cal_rows.append([reader, pname, str(c["n_anchors"]), f"{c['rms_residual_x']:.3g} / {c['max_residual_x']:.3g}",
                             f"{c['rms_residual_y']:.3g} / {c['max_residual_y']:.3g}"])
    if cal_rows:
        b.append(table(["reader", "panel", "anchors", "x residual rms / max (printed units)", "y residual rms / max"], cal_rows,
                       caption="Axis calibration of each reading: affine fit on the grid intersections; residuals in the printed units."))
        b.append("")
    b.append(f"Files: [observations.csv](../files/data/experiments/{i}/observations.csv), "
             f"[series.json](../files/data/experiments/{i}/series.json) (repository paths `data/experiments/{i}/`).")
    b.append("")
    return b

# ----------------------------------------------------------------------------- pages

# ----------------------------------------------------------------------------- reader-facing pages
# Plan v3, Part A (approved by Dan 2026-11-05): the site is rewritten for human readers, pilot first. The
# pilot is the navbar, the landing page, the Glossary, "Simulate a test", About, Contribute, Project records
# and ONE record page built around the virtual experiment card (PILOT_RECORD); the other record pages keep
# the older template until Dan has looked at the pilot. Codes (soil names, test names, symbols) are spelled
# out at first use and carry a hover definition (term()); undefined_terms() fails the build when a page of
# PILOT_PAGES uses a code without defining it on that page (A2.3).

PILOT_RECORD = "b68-lpt-024"
START_OVERLAY = "F2-42-p1"   # the overlay the home page's example use case links (the pilot record's figure)
GITHUB = "https://github.com/uwsbel/terramechanics-reference-data"
ISSUE_FORM = f"{GITHUB}/issues/new?template=report-a-value.yml"   # .github/ISSUE_TEMPLATE/report-a-value.yml
CONTACT = "Dan Negrut, [negrut@wisc.edu](mailto:negrut@wisc.edu)"

# Plain names of the test soils, worded from the report's own glossary (AM-68-1 Vol. I, printed 2-2 and 2-3,
# PDF 27 and 28) and, for SS, from its soil table (Table 2-3, printed 2-16, PDF 41). The mixes are stated as the
# glossary states them ("five parts of RS material and seven parts of crushed marble by weight"; a cold reader took
# "5 to 7" for a percent range). LSM: "air-floated kaolin clay" (Vol. I, printed 2-15, PDF 40), mixed with the RC2
# cinders "1:1 (by weight)" (Vol. II, printed A-73, PDF 74); "fine, dry clay powder" paraphrases the candidate table's
# "Dry-200 Mesh" (Vol. I, Table 2-2, printed 2-14, PDF 39). The order is the order in which each soil first appears
# in the soil table (soils No. 1 to 12), so the home page and the Glossary list the soils as the report does.
SOIL_NAMES = OrderedDict([
    ("RS", "red crushed volcanic scoria, narrowly graded"),
    ("PS", "white crushed pumice, narrowly graded"),
    ("RSM-a", "RS mixed with crushed marble, five parts of RS to seven parts of marble by weight, narrowly graded"),
    ("RC2", "red crushed volcanic scoria, broadly graded"),
    ("SS", "white silica sand (Wedron 4040), narrowly graded"),
    ("LSM", "broadly graded scoria (RC2) mixed one to one by weight with air-floated kaolin clay, a fine, dry clay powder"),
    ("RSM-b", "RS mixed with crushed marble, one part of RS to three parts of marble by weight, narrowly graded"),
])
SOIL_SHORT = {"RS": "red scoria", "PS": "white pumice", "RSM-a": "scoria and marble mix", "RSM-b": "scoria and marble mix",
              "RC2": "broadly graded red scoria", "SS": "silica sand", "LSM": "scoria and clay mix", "RSM": "scoria and marble mix"}
# Hover definitions. A title attribute is plain text: no double quotes, no markup.
TERMS = dict(SOIL_NAMES)
TERMS.update({
    "RSM": "RS mixed with crushed marble (RSM-a or RSM-b)",
    "LPT": "load-penetration test: a tool is pushed into a soil bed and the load is recorded against depth",
    "DPT": "dynamic penetrometer test: a probe of fixed mass falls from a fixed height into the bed and its peak deceleration is recorded",
    "Dr": "relative density: 0 at the soil's maximum void ratio (loosest) and 1 at its minimum (densest), from the reference void-ratio limits; a bed packed past the reference densest state reads above 1",
    "Gp": "peak deceleration of the dynamic penetrometer, in g: the report's index of the density and uniformity of a bed",
    "D50": "grain size that half of the soil, by weight, is finer than",
    "D95": "grain size that 95 percent of the soil, by weight, is finer than",
    "Cu": "uniformity coefficient: D60 divided by D10; near 1 for a narrowly graded soil",
    "D10": "effective size: the grain size that 10 percent of the soil, by weight, is finer than",
    "D60": "the grain size that 60 percent of the soil, by weight, is finer than",
    # the model-drop symbols, worded from the legend of Table 5-T3 (AM-68-1 Vol. I, printed 5-45, PDF 325) and the text
    # beside it (printed 5-44, PDF 324); Dan, 2026-11-20: hover definitions for the new families' symbols too
    "V_v": "vertical velocity of the LM model at touchdown; Table 5-T3 prints it negative, the downward direction",
    "V_h": "horizontal velocity of the LM model at touchdown",
    "tau": "time from the release of the LM model to its touchdown, measured from an accelerometer record",
    "phi": "angle of internal friction of the soil",
})
# Plain names used at a code's first use on a page ("median grain size (D50)": D50, the 50 percent finer point, is the
# median by weight. The report calls it "mean grain size (by weight), D50" (AM-68-1 Vol. I, printed 2-26, PDF 51), and the
# data column `mean_grain_size_mm` keeps the report's name; cold read of 2026-11-28, item T-F3).
SHORT = dict(SOIL_SHORT, LPT="load-penetration test", DPT="dynamic penetrometer test", Dr="relative density",
             Gp="dynamic penetrometer reading", D50="median grain size", D95="95 percent size", Cu="uniformity coefficient",
             D10="effective size", D60="60 percent size")
PILOT_PAGES = ("index.qmd", "about/index.qmd", "contribute/index.qmd", "glossary/index.qmd", "simulate/index.qmd",
               "records/index.qmd", f"experiments/{PILOT_RECORD}.qmd")


def term(code, text=None):
    """A code with its definition: a tooltip on hover, and on tap or keyboard focus (tabindex; site.css shows the
    title on :focus). A code with no definition is returned as it is."""
    return f'[{text or code}]{{.term title="{TERMS[code]}" tabindex="0"}}' if code in TERMS else (text or code)


def define(code):
    """First use of a code on a page: the plain name, then the code with its definition."""
    return f"{SHORT.get(code) or TERMS[code].split(':')[0]} ({term(code)})"


def undefined_terms(text):
    """Problems with codes on a reader page (plan v3, A2.3), in reading order over the title, the subtitle and the body
    (link text and image descriptions included; code spans, link targets, attributes and comments left out):
    1. a definition span whose text is not a known code, or whose definition is not that code's;
    2. a code whose first use is neither a definition span nor written in parentheses after its plain name, as in
       'red scoria (RS)'. Later uses may be bare: the definition is on the page."""
    front, body = (text.split("\n---\n", 1) + [""])[:2] if text.startswith("---") else ("", text)
    heads = " ".join(json.loads(v) for k, v in re.findall(r"^(title|subtitle): (\".*\")$", front, re.M))
    body = re.sub(r"<!--.*?-->", " ", body, flags=re.S).split("::: {.generated-note}")[0]
    problems = []
    for m in re.finditer(r"\[([^\[\]]*)\]\{\.term title=\"([^\"]*)\"[^}]*\}", body):
        if TERMS.get(m.group(1)) != m.group(2):
            problems.append(f"definition span [{m.group(1)}] does not define it")
    seq = heads + "\n" + body
    seq = re.sub(r"\[([^\[\]]*)\]\{\.term [^}]*\}", lambda m: "\x01" + m.group(1) + "\x02", seq)
    seq = re.sub(r"`[^`]*`", " ", seq)
    seq = re.sub(r"\]\([^)]*\)", "]", seq)
    seq = re.sub(r"\{[^}]*\}", " ", seq)
    for c in TERMS:
        m = re.search(rf"(?<![\w-]){re.escape(c)}(?![\w-])", seq)
        if m and not (seq[m.start() - 1: m.start()] == "\x01" or (seq[m.start() - 1: m.start()] == "(" and seq[m.end(): m.end() + 1] == ")")):
            problems.append(f"{c} used before it is defined")
    return problems


def btn(text, href, primary=False):
    return f"[{text}]({href}){{.btn {'.btn-primary' if primary else '.btn-outline-primary'} .me-2 .mb-2}}"


def fig_label(fid):
    """'F2-42' -> 'Fig. 2-42', 'FC-7B' -> 'Fig. C-7B', 'T2-3' -> 'Table 2-3', 'W2-T8' -> 'Table 8' (a WES table:
    W<report>-T<table>, D-057). Section V numbers its tables 'Table 5-T1' to
    '5-T3' (AM-68-1 Vol. I, printed 5-2, 5-28, 5-45; PDF 281, 308, 325), so T5-3 is 'Table 5-T3', as the page text says.
    The page-locator ids of the indexes (D-016: a table with no number, or a later page of a figure or table) are said in
    words: 'T-p302' -> 'unnumbered table (PDF page 302)', 'T5-2-p309' -> 'Table 5-T2 (continued on PDF page 309)'.
    Until the cold read of 2026-11-28 (reader F, item 21) the pages showed 'Table -p302' and 'Table 5-3'."""
    if re.fullmatch(r"W\d-T\d+", fid):
        return "Table " + fid.split("-T")[1]
    m = re.fullmatch(r"T(A?)-p0*(\d+)", fid)
    if m:
        return f"unnumbered table{' of Appendix A' if m.group(1) else ''} (PDF page {m.group(2)})"
    m = re.fullmatch(r"(.+)-p0*(\d+)", fid)
    if m:
        return f"{fig_label(m.group(1))} (continued on PDF page {m.group(2)})"
    if re.fullmatch(r"T5-\d+", fid):
        return "Table 5-T" + fid.split("-")[1]
    return ("Table " + fid[1:]) if fid.startswith("T") else ("Fig. " + fid[1:])


def wes_cite(d, fid):
    """A WES table cited in the AGENTS.md form: report, table, sheets, PDF pages (the sheets carry no printed page)."""
    t = d["wes_tables"].get(fid)
    if not t:
        return fid
    sheets = f"{t['sheets']} sheets, " if t["sheets"] != "1" else ""
    return f"{WES[t['source_id']]['short']}, {fig_label(fid)}, {sheets}PDF {t['pdf_pages']}"


def fig_cite(d, fid):
    """A figure cited in the AGENTS.md form: report, volume, figure, printed page, PDF page."""
    if fid in d.get("wes_tables", {}):
        return wes_cite(d, fid)
    f, vol = (d["fig_by_id"].get(fid), "Vol. I") if fid in d["fig_by_id"] else (d["fig2_by_id"].get(fid), "Vol. II")
    return f"AM-68-1 {vol}, {fig_label(fid)}, printed {f['printed_page']}, PDF {f['pdf_page']}" if f else fid


# The test types, in the Glossary's order: the name, its plural, and what the test measures. The Glossary's table of
# test types and the home page's counts both use this one list, so the home page's pointer "the Glossary says what each
# test measures" holds for every type it counts. `imp` and `mdrop` are worded from the measured channels of their
# records in data/experiments/index.csv; `wheel` and `wstat` (the WES wheel tests, D-057) from the titles, measured
# channels and apparatus of their records there (WES M-71-10 Reports 1 and 2, Tables 4 to 8; only Report 2 says that its
# static data were taken on a hard surface, so the wording leaves the surface out). A type missing here is shown under its
# code, so a new type cannot vanish.
TEST_TYPES = OrderedDict([
    ("lpt", ("load-penetration test", "load-penetration tests",
             "the load on a tool (a cylinder or a footpad) pushed into a soil bed, against how deep the tool has gone")),
    ("ds", ("direct shear test", "direct shear tests",
            "the shear stress that makes a soil sample slide along a plane, at a set normal stress, and how much the sample "
            "swells or shrinks")),
    ("dpt", ("dynamic penetrometer test", "dynamic penetrometer tests", "the deceleration of a probe dropped into the bed")),
    ("imp", ("footpad impact test", "footpad impact tests",
             "the force on a footpad that strikes a soil bed, and how far the footpad moves")),
    ("mdrop", ("drop of a 1/6-scale Lunar Module model", "drops of a 1/6-scale Lunar Module model",
               "the loads in the legs of the model and the motion of the model as it lands on a soil bed")),
    ("drag", ("footpad drag test", "footpad drag tests",
              "the drag load and the vertical load on a footpad pulled sideways through a soil bed at a set depth and a "
              "constant speed")),
    ("wheel", ("single-wheel test of a Lunar Roving Vehicle wheel", "single-wheel tests of Lunar Roving Vehicle wheels",
               "the pull and the torque of a wheel driven under a set load through a soil bed, and in most tables its "
               "sinkage, against its slip, pass by pass")),
    # a table of wheel data describes the wheels and holds no test of soil (Codex's review of the 1.1.0 candidate)
    ("wstat", ("static wheel data", "static wheel data",
               "not a test of soil: the dimensions of a wheel unloaded and under a static load (its radii, its section "
               "heights and its deflection), one row per load case")),
    ("dens", ("density test", "density tests",
              "the density a soil reaches with a given compaction, or its loosest and densest states")),
    ("gs", ("grain size analysis", "grain size analyses", "the fraction of the soil, by weight, finer than each sieve size")),
    ("sonic", ("sonic modulus test", "sonic modulus tests",
               "the stiffness of a soil sample from the speed of a sound wave through the sample")),
    ("tx", ("triaxial test", "triaxial tests", "the strength of a soil cylinder under a confining pressure"))])
TYPE_CODE = {"lpt": "LPT", "dpt": "DPT"}   # the test types whose code the pages use (defined with term())
# setup_status in words, for the Find a test listing (2026-11-21, Dan: no raw codes in a reader's table)
SETUP_WORDS = {"complete": "complete", "setup_incomplete": "incomplete", "pending": "tests not identified"}


SOURCES = {}   # source_id -> its row of sources/register.csv (filled by load, through check_sources)
# The vocabularies of the register's website columns (docs/DATA-ORGANIZATION.md, "Source register: the website columns")
SOURCE_VOCAB = {"kind": {"report", "paper", "thesis", "data-bundle", "contributed-data"},
                "locator": {"printed-and-pdf-page", "table-and-pdf-page", "page", "figure-table", "file-row"},
                "method": {"two-ai-readings", "transcribed", "supplied"},
                "page_images": {"yes", "no"}}
SOURCE_NEED = ("work_id", "kind", "work_label", "work_citation", "locator", "method", "page_images", "first_version")


def check_sources(d):
    """Index the register by source_id and check the website columns of every source that holds records: present,
    in their vocabulary, one row per source_id, and the same label and citation on every row of one work, each work
    with its BibTeX file. A source added without them stops the build with the row named (Codex's review of the
    registry, 2026-11-28: blank-looking values, unknown values, duplicate rows and disagreeing volumes passed)."""
    SOURCES.clear()
    for x in d["register"]:
        for k in x:
            x[k] = (x[k] or "").strip()
        if x["source_id"] in SOURCES:
            sys.exit(f"sources/register.csv: source_id {x['source_id']} appears twice")
        SOURCES[x["source_id"]] = x
    used = sorted({r["source_id"] for r in d["experiments"]})
    for sid in used:
        x = SOURCES.get(sid)
        if x is None:
            sys.exit(f"data/experiments/index.csv names source {sid}, which sources/register.csv lacks")
        miss = [c for c in SOURCE_NEED if not x.get(c)]
        bad = [f"{c}={x[c]}" for c, ok in SOURCE_VOCAB.items() if x.get(c) and x[c] not in ok]
        if miss or bad:
            sys.exit(f"sources/register.csv, source {sid}: " + "; ".join(
                ([f"empty {', '.join(miss)}"] if miss else []) + ([f"not in the vocabulary: {', '.join(bad)}"] if bad else []))
                + " (docs/DATA-ORGANIZATION.md, \"Source register\")")
    for wid in {SOURCES[sid]["work_id"] for sid in used}:
        rows = [x for x in d["register"] if x["work_id"] == wid]
        for c in ("work_label", "work_citation", "kind", "first_version"):
            if len({x[c] for x in rows}) > 1:
                sys.exit(f"sources/register.csv, work {wid}: its rows disagree on {c}")
        if not (ROOT / "sources" / "bib" / f"{wid}.bib").exists():
            sys.exit(f"sources/bib/{wid}.bib is missing (work {wid} holds records)")


def soil_codes(d):
    """The soil codes of the report's soil table, in table order (from the designations, 'RS Loose' -> 'RS')."""
    return list(dict.fromkeys(m["bendix_designation"].split()[0] for m in d["materials"]))


def physical_tests(d):
    """The physical tests whose results are in the data, and their kinds (test types): one per single record, plus the
    tests of each printed table of runs that has its runs.csv. A WES wheel table counts its test numbers (several passes
    make one test; a table of portions of another table's passes, or of wheel data, adds none); a 1968 table counts its
    runs. A run that a relation `same-as` ties to a single record is counted once (b68-mdrop-t5-3-rs holds the drops of
    b68-mdrop-10 and -11). The 1968 tables of runs not yet typed out add nothing (2026-11-28, the landing page)."""
    single_ids = {r["experiment_id"] for r in d["experiments"] if r["kind"] == "single"}
    n, kinds = len(single_ids), {r["test_type"] for r in d["experiments"] if r["kind"] == "single"}
    for r in d["experiments"]:
        k = table_tests(d, r, single_ids)[0]
        n += k
        if k:
            kinds.add(r["test_type"])
    return n, kinds


def table_tests(d, r, single_ids):
    """(tests, tests also counted as single records) that the table of runs r adds; (0, 0) for any other record, for a
    table not typed out, and for a table of wheel data, which describes the wheels and holds no test of soil."""
    x = d["runs"].get(r["experiment_id"]) if r["kind"] == "run-table" else None
    if not x or r["test_type"] == "wstat":
        return 0, 0
    meta = x["meta"]
    k = (meta.get("tests_identified") or 0) if meta.get("passes") else 0 if "passes" in meta else len(x["rows"])
    dup = sum(1 for e in r["relation_target"].split(";") if e.strip() in single_ids) if r["relation"] == "same-as" else 0
    return k - dup, dup


def page_index(d):
    singles = [r for r in d["experiments"] if r["kind"] == "single"]
    listed = Counter(r["test_type"] for r in singles)
    with_data = Counter(r["test_type"] for r in singles if r["experiment_id"] in d["observations"])
    b = []
    ver = read_cff()[0]["version"]
    n_tests, n_data = sum(listed.values()), sum(with_data.values())
    n_other = sum(1 for r in d["experiments"] if r["kind"] != "single")
    n_pts = len(d["observations"][PILOT_RECORD]["rows"]) if PILOT_RECORD in d["observations"] else 0
    # two rows can be the two AI readings of one point (disputed_trough, the rule of the LPT 24 page; Codex's review of
    # the 1.0.1 candidate: "26 points" was wrong where the rows describe 25)
    dup = [x for _, x in disputed_trough(d["observations"][PILOT_RECORD]["rows"])] if n_pts else []
    dup_note = (f"; {({2: 'two', 3: 'three'}).get(len(dup), len(dup))} of the rows are the two AI readings of one point, so the rows describe "
                f"{n_pts - len(dup) + 1} distinct points" if len(dup) > 1 else "")
    rec = f"experiments/{PILOT_RECORD}.qmd"
    anchor = "#check-f2-42" if START_OVERLAY in d["overlays"] else ""   # the anchor exists only with its overlay
    codes = soil_codes(d)
    n_cond = len(d["materials"])
    # 2026-11-28: Dan chose this text, written by a fresh writer from a checked fact sheet only; Claude then
    # checked the claims against the data: the writer's "every record describes its test and the test's setup" was
    # dropped (80 of the 142 test records have no soil number), the count of the other records was added, and "each
    # figure" became "each figure the points were read from" (all 84 such figures have an overlay). Dan's edits kept:
    # "human reviewer" (who the reviewer is does not matter), "One example use case" in the example's heading.
    b.append("This website contains terramechanics physical test results: for example, the force needed to push a cylinder into "
             "sand as the cylinder goes deeper, or the stress at which a soil sample fails in shear. Each test comes with "
             "what a simulator needs to set up the same test: the soil, how the soil bed was prepared, the tool, and how "
             "the tool moved. Where the source report leaves part of that setup out, the site says which part is missing. "
             "For each value taken from the source report, the web page of the test says where in the report the value "
             "appears, either on the test's own page or on a page of this site that it links to.")
    # Codex, 11-30: "Every number links to the page of the source report" overstated (the landing page's own numbers
    # are plain text); and a test page can cite a report table whose page number is on a linked page (the Soils page
    # gives the PDF page of WES Report 2 Table 1), so the sentence allows for linked pages
    # Dan, 2026-11-28: no sentence here on which report version 1.0.0 comes from (false for later versions, and the
    # source section below names it); "the source report" keeps the references above true for any version.
    b.append("")
    # Dan, 2026-11-28: the second sentence says how deep the collection is, in one sentence, every number computed
    nt, kinds = physical_tests(d)
    wes_fam = {r["soil_family"] for r in d["experiments"] if r["source_id"] in WES and r["soil_family"]}
    n_soils = len(set(codes) | wes_fam)
    n_obs = sum(len(o["rows"]) for o in d["observations"].values())
    tt = {r["experiment_id"]: r["test_type"] for r in d["experiments"]}
    n_run_rows = sum(len(x["rows"]) for e, x in d["runs"].items() if tt.get(e) != "wstat")   # wheel data: no test
    span = (" from load-penetration tests to single-wheel tests of Lunar Roving Vehicle wheels"
            if {"lpt", "wheel"} <= kinds else "")
    b.append("The purpose of the site is to collect, curate and share well-documented test data that can be used to "
             f"judge the simulation tools used in terramechanics. Currently, this collection of data draws on approximately "
             f"{round(nt, -1)} physical tests that involve {n_soils} soils and {len(kinds)} kinds of test,{span}; the data "
             f"include about {round(n_obs, -2):,} points read off the plotted curves of the source reports and "
             f"{n_run_rows:,} rows transcribed from printed tables of test runs.")
    b.append("")
    b.append(" ".join([btn("Find a test", "experiments/index.qmd", primary=True), btn("Simulate a test", "simulate/index.qmd"),
                       btn("Contribute", "contribute/index.qmd"),
                       btn("How the numbers were read and checked", "about/index.qmd#how-the-numbers-were-read-and-checked")]))
    b.append("")
    # Dan, 2026-11-28: summarize the tests rather than say which report a version comes from (that prose goes stale at
    # the next release). The counts are computed, so they follow each release; the source report is one column of the
    # table, and a new report adds rows. The 12-condition soil table lives on the Soils page.
    b.append("## What the data set holds")
    b.append("")
    # Codex's review of the 1.0.1 candidate: tests that a source prints together in a table of runs share one record,
    # so "one record for each physical test" was false; the table counts the tests that have a record of their own
    # Dan, 2026-11-28: the earlier sentence ("a record of its own for each physical test ... that the source reports on
    # its own") needed decoding; this is the same content in plain English for a sophomore reader.
    b.append("Every test in this data set is a physical test: an experiment done on real soil in a laboratory. The data "
             "set describes each test in a record, which is a web page and, for most tests, a set of data files.")
    # Codex, 11-30: 16 test records have no data files (no points read yet), so "a web page with a set of data files"
    # was not true of every record
    b.append("")
    # Dan, 2026-11-30: with the WES wheel tests, 126 of the 268 tests are in printed tables, so "a few tests" and
    # "one row per run" were no longer true; and the column headings needed plain words ("very likely clear to you,
    # but not to humans"), so the intro now says what the last column counts
    b.append("Most tests are reported one at a time in their source, and each of those tests gets a record of its own. "
             "The other tests are reported together in a printed table that lists several tests, with one or more rows "
             "per test. The data set keeps such tables as records called tables of runs.")
    b.append("")
    b.append("The table below counts the tests that have a record of their own, by kind of test and by the source "
             "report they come from. The last column says how many of these tests come with a data file of measured "
             "values. For those tests, the report shows the result in a figure, for example a curve of the force on a "
             "cylinder against its depth in the soil; points were read off that figure and saved in the record's data "
             "file. For the other tests, the record describes the test and its setup but has no such data file.")
    b.append("")
    report_of = lambda r: SOURCES[r["source_id"]]["work_id"]
    label_of = {x["work_id"]: x["work_label"] for x in d["register"] if x["work_id"]}
    groups = Counter((report_of(r), r["test_type"]) for r in singles)
    groups_data = Counter((report_of(r), r["test_type"]) for r in singles if r["experiment_id"] in d["observations"])
    order = sorted(groups, key=lambda g: (g[0], -groups_data[g], -groups[g], g[1]))

    def kind(t):
        s = TEST_TYPES[t][0] if t in TEST_TYPES else t
        s = s[:-5] if s.endswith(" test") else s
        return s[0].upper() + s[1:]
    b.append(table(["Kind of test", "Source report", "Tests with a record of their own",
                    "Of these, tests with measured values read off a figure"],
                   [[kind(t), f"[{label_of[rep]}](sources/index.qmd)", str(groups[(rep, t)]), str(groups_data[(rep, t)])]
                    for rep, t in order]
                   + [["**All kinds**", "", f"**{n_tests}**", f"**{n_data}**"]]))
    b.append("")
    # 2026-11-28: the tests that a source prints in a table of runs (the WES wheel tests among them) have no record of
    # their own, so the table above cannot show them; this table does, and the two totals add up to the count in the
    # purpose paragraph (physical_tests)
    single_ids = {r["experiment_id"] for r in singles}
    # Codex, 11-30: one printed table can be kept as several records (Table 5-T3, one record per soil), so the column
    # "Printed tables" counts printed tables, not records; a record not named here is a printed table of its own
    printed_table_of = {"b68-mdrop-t5-3-rs": "Table 5-T3", "b68-mdrop-t5-3-ss": "Table 5-T3"}
    tg, rows_g, tabs_g, dup_n = Counter(), Counter(), defaultdict(set), 0
    split_tables = defaultdict(list)
    for r in d["experiments"]:
        k, dup = table_tests(d, r, single_ids)
        if r["kind"] == "run-table" and r["experiment_id"] in d["runs"] and r["test_type"] != "wstat":
            g = (report_of(r), r["test_type"])
            tg[g] += k
            tabs_g[g].add(printed_table_of.get(r["experiment_id"], r["experiment_id"]))
            if r["experiment_id"] in printed_table_of:
                split_tables[(report_of(r), r["test_type"], printed_table_of[r["experiment_id"]])].append(r)
            rows_g[g] += len(d["runs"][r["experiment_id"]]["rows"])
            dup_n += dup
    untyped = Counter(report_of(r) for r in d["experiments"]
                      if r["kind"] == "run-table" and r["experiment_id"] not in d["runs"])
    if tg:
        # Dan, 2026-11-30: the first sentence was "very cryptic"; same content in plain words. A row of a 1968 table
        # is one test (table_tests counts its rows); a wheel test spans several rows (verified on the five WES tables:
        # the rows of one test share one wheel and one soil; 1 to 4 passes per test)
        row_tests = sorted({label_of[g[0]] for g in tg if g[1] != "wheel"})
        para = ("The next table counts the other tests, the ones without a record of their own. Their source reports "
                "list them together in printed tables, which this site keeps as records called tables of runs. The "
                "table also gives the number of rows in those printed tables, because a row is not always a test.")
        if row_tests:
            para += f" In the tables from {' and '.join(row_tests)}, each row is one test."
        if any(g[1] == "wheel" for g in tg):
            para += (" In the tables of the wheel tests, one test is one wheel driven one or more times over a prepared "
                     "soil bed, so a test usually takes up several rows.")
            # a test whose rows sit in records of two soil conditions crossed both bins in one pass
            soils_of = defaultdict(set)
            for r in d["experiments"]:
                if r["test_type"] == "wheel" and r["experiment_id"] in d["runs"]:
                    for row in d["runs"][r["experiment_id"]]["rows"]:
                        if row.get("test"):
                            soils_of[(report_of(r), row["test"])].add(r["soil_no"])
            cross = Counter(rep_ for (rep_, _t), so in soils_of.items() if len(so) > 1)
            for rep_, n_ in sorted(cross.items()):
                para += (f" In {n_} tests of {label_of[rep_]}, the wheel crossed a bin of lunar soil simulant and a bin "
                         "of Yuma sand in the same pass, and the report prints the two parts of such a pass in two "
                         "tables.")
            para += (" A row in these tables is one pass of the wheel over the soil, a part of a pass, an average that "
                     "the report prints, or a heading that names the wheel used in the rows below it.")
        b.append(para)
        b.append("")
        order2 = sorted(tg, key=lambda g: (g[0], -tg[g], g[1]))
        b.append(table(["Kind of test", "Source report", "Printed tables", "Rows in those tables",
                        "Tests in those tables, not counted in the first table"],
                       [[kind(t), f"[{label_of[rep]}](sources/index.qmd)", str(len(tabs_g[(rep, t)])),
                         str(rows_g[(rep, t)]), str(tg[(rep, t)])] for rep, t in order2]
                       + [["**All kinds**", "", f"**{sum(len(v) for v in tabs_g.values())}**", f"**{sum(rows_g.values())}**",
                           f"**{sum(tg.values())}**"]]))
        b.append("")
        notes = []
        for (rep_, t_, name), recs in sorted(split_tables.items()):
            fams = {x["soil_family"] for x in recs}
            assert len(recs) > 1 and len(fams) == len(recs), (name, fams)   # the split is one record per soil
            plural = {"mdrop": "drops of the 1/6-scale Lunar Module model", "drag": "footpad drag tests"}.get(t_, TEST_TYPES[t_][0] + "s")
            notes.append(f"{name} of {label_of[rep_]}, a printed table of {plural}, is kept as "
                         f"{({2: 'two', 3: 'three'}).get(len(recs), str(len(recs)))} tables of runs, one for each soil.")
        if dup_n:
            one = dup_n == 1
            notes.append(f"{({1: 'One test', 2: 'Two tests'}).get(dup_n, f'{dup_n} tests')} in a table of runs also "
                         f"{'has a record of its' if one else 'have records of their'} own and "
                         f"{'is' if one else 'are'} counted in the first table only.")
        for rep_, n_ in sorted(untyped.items()):
            notes.append(f"{n_} more {'table' if n_ == 1 else 'tables'} of runs from {label_of[rep_]} "
                         f"{'is' if n_ == 1 else 'are'} listed as {'a record' if n_ == 1 else 'records'}, but "
                         f"{'its rows are' if n_ == 1 else 'their rows are'} not typed out yet.")
        if notes:
            b.append(" ".join(notes))
            b.append("")
    b.append(f"Besides the {n_tests} test records, the data set holds {n_other} records that are not single tests, such as "
             "failure envelopes, density charts and tables of runs. The Glossary page lists those [other kinds of record]"
             "(glossary/index.qmd#kinds) and says [what each kind of test measures](glossary/index.qmd#tests). The [Sources page](sources/index.qmd) "
             "describes each source report.")
    b.append("")
    # the counts are of the 1968 report's soil table; the WES wheel tests (D-057) add soils of their own, said apart so
    # that the counts stay true (merge of the WES branch into the release, 2026-11-28)
    wes_conds = list(dict.fromkeys(x["soil_no"] for x in d.get("wes_soils", [])))
    b.append(f"The tests of the 1968 report used {len(codes)} soils, in {n_cond} soil conditions (one soil at one state of "
             "packing: loose, intermediate or dense)."
             + (" The WES wheel tests ran on a crushed-basalt lunar soil simulant, prepared to conditions that the WES "
                "reports label LSS1 to LSS5, and on Yuma sand; the measured properties of "
                f"{len(wes_conds)} of these conditions ("
                + ", ".join({"YUMA": "Yuma sand"}.get(c, c) for c in wes_conds) + ") are in the data." if wes_conds else "")
             + " The [Soils page](materials/index.qmd) lists the soils with their properties.")
    b.append("")
    b.append(f"Each record has a record id; for example, `{PILOT_RECORD}` is the record id of load-penetration test 24. "
             "A citation of the data names the version of the data set and the record id. The full form of a citation is "
             "under [How to cite](about/index.qmd#how-to-cite).")
    b.append("")
    # The section on how the numbers were read and checked was here until 2026-11-28; Dan: a reader of the landing page
    # does not need it, and About has it (the button "How the numbers were read and checked" leads there).
    b.append("## One example use case: load-penetration test 24")
    b.append("")
    b.append(f"Load-penetration test 24 ([{term('LPT')} 24]({rec})), from report AM-68-1 (Bendix, 1968), pushed a cylinder "
             "102 mm (4 in) in diameter into dense red scoria, a crushed volcanic rock (soil condition No. 4 of the "
             "report's soil table, to which this data set assigns the test: the report prints no soil number with it).")
    b.append("")
    # "Each value that the report gives": the card also holds inputs the report does not give (left to the user) and
    # the index's assumptions, which cite no printed page (Codex's fact check, 2026-11-28).
    b.append(f"The [web page of LPT 24]({rec}) lists what a simulation of LPT 24 needs: the soil, the soil bed, the "
             "cylinder and the cylinder's motion. For each value that the report gives, the web page names the printed "
             "page of the report where the value appears. The web page also lists the values that the report does not "
             "give.")
    b.append("")
    b.append(f"The data file of LPT 24 on this site, [`data/experiments/{PILOT_RECORD}/observations.csv`]"
             f"(files/data/experiments/{PILOT_RECORD}/observations.csv), has {n_pts} rows. Each row is one point read off "
             "the curve of LPT 24 in Fig. 2-42 of the report" + dup_note + ". A row gives the cylinder's penetration depth and the force "
             "on the cylinder, both in SI units (meters, newtons) and in the units of the plot (inches, pounds-force).")
    b.append("")
    b.append("The [Simulate a test](simulate/index.qmd) page sets up LPT 24 as a virtual experiment, that is, a simulation "
             "of the physical test. The steps on the Simulate a test page do not depend on which simulator is used.")
    b.append("")
    b.append("## Contributing")
    b.append("")
    b.append("The collection will grow with further tests. Two kinds of contributions are welcome: data from new physical "
             "tests, and scripts that run virtual experiments mirroring the physical tests on this site. See the "
             "[Contribute](contribute/index.qmd) page.")
    # The people, at the bottom (Dan, 2026-11-28): the authors from CITATION.cff, the contributors from
    # docs/contributors.csv, so no name is typed here.
    # How to cite left the landing page on 2026-11-28 (Dan: About has it); the people stay
    b.append("")
    _, authors = read_cff()
    names = [f"{a.get('given-names', '')} {a.get('family-names', '')}".strip() or a.get("name", "") for a in authors]
    people = read_csv("docs/contributors.csv")
    roles = OrderedDict()
    for x in people:
        roles.setdefault(x["role"], []).append(x["name"])
    b += ["## Authors and contributors", "",
          "Authors of the data set: " + " and ".join(names) + ", Simulation-Based Engineering Laboratory, University of "
          "Wisconsin-Madison."]
    for role, who in roles.items():
        b[-1] += f" Contributors ({role}s): " + ", ".join(who[:-1]) + (" and " if len(who) > 1 else "") + who[-1] + "."
    return page("Terramechanics Reference Data", "\n".join(b), ["data/experiments/index.csv", "data/materials/materials.csv", "sources/register.csv", "CITATION.cff", "docs/contributors.csv"],
                extra_yaml={"toc": False}, reader=True)  # no subtitle (Dan, 11-28)


def page_records(d):
    """Project records: the maintainers' material, public but off the reader's path (plan v3, A1.4)."""
    c = counters(d)
    types, keys, cells = coverage(d)
    # Until 2026-11-28 the Review entry said "every value that rests on one reading only" (the Review page lists the
    # entries of the experiment index that one AI reading supplied, not the points), and the Insights entry credited every
    # note to the report's authors (some notes are the project's own comparisons of the report's figures and tables).
    # Cold read 4 (reader F, cut i): the opening names the report instead of the preamble on why the pages are public.
    b = [DATASET_INTRO + " This web page links the project's working records, which show how the data set is built and "
         "checked; none of them is needed to use the data.", ""]
    items = ([] if private("docs/ROADMAP.md") else ["[Roadmap](../roadmap.qmd): what comes next and how far along it is."]) + [
        "[Decisions](../decisions.qmd): " + ("the decisions that shaped the method, with the options considered." if PRIVATE
                                             else "every project decision, with the options considered and the reasons."),
        "[Source search](source-search.qmd): the register of documents that may hold soil-test data, how far each "
        "has been obtained, and the candidates found by a literature search.",
        "[Review](../review/index.qmd): the human audits recorded, the written review of each batch of AI readings, and "
        "the entries of the experiment index (`data/experiments/index.csv`, the list of all records) that only one AI "
        "reading supplied.",
        "[Open questions](../open-questions.qmd): what could not be settled, with the evidence, and how to help.",
        "[Methods](../methods/index.qmd): how the data set is organized, and how each value was read off the report and "
        "checked.",
        "[Insights](../insights/index.qmd): notes on the report: judgment and caveats its authors recorded, and comparisons "
        "of its figures with its own tables and data sheets.",
        "[Figures](../figures/index.qmd): every figure and table of the parts of the report that the data set covers, with "
        "the points of Claude's and Codex's AI readings drawn over each figure whose points were read.",
        "[Sources](../sources/index.qmd): the reference and the BibTeX entries of each source of the records."]
    b += [f"{n}. {s}" for n, s in enumerate(items, 1)]
    b.append("")
    # moved here from About in round 4 of the site text (cold read of round 3: a maintainers' policy on a reader page)
    b.append("## Record ids")
    b.append("")
    b.append("A record keeps its record id and the address of its web page from one version of the data set to the next. "
             "A record that is merged into another record or withdrawn keeps a web page that says where its data went, and "
             "the changelog of the version that made the change lists the change.")
    b.append("")
    b.append("## Coverage")
    b.append("")
    # Until 2026-11-28: "A zero means the report documents no such test in the pages inventoried so far", a claim about
    # the report that the index cannot support; the table counts what the data set holds. Cold read 4 (reader F, items 10
    # and 13): the state words are defined here (state_items), and the conflicting records are counted against Review's.
    n_conflict = sum(1 for r in d["experiments"] if r["soil_no_status"] == "conflict")
    n_conflict_single = sum(1 for r in d["experiments"] if r["soil_no_status"] == "conflict" and r["kind"] == "single")
    sc = Counter(state_of_row(d, r)[1] for r in d["experiments"] if r["kind"] == "single")
    n_drag = sum(1 for r in d["experiments"] if r["test_type"] == "drag")
    b.append("The table counts the records of kind `single` (each one physical test on one soil bed) by soil and state "
             "(rows) and by test type (columns); the physical tests of a run table (a printed table of runs, one test per row) "
             "are not counted. A zero "
             "means that the data set holds no record of kind `single` for that soil, state and test type; a run table can "
             "still hold such tests"
             + (f" (every footpad drag test of the data set is a run of one of its {n_drag} drag-test run tables, and the "
                if n_drag and not any(r["test_type"] == "drag" and r["kind"] == "single" for r in d["experiments"]) else " (the ")
             + f"model drops NASA Tests 7 and 8, in loose {define('SS')}, are rows of the run "
             "table of record [b68-mdrop-t5-3-ss](../experiments/b68-mdrop-t5-3-ss.qmd)).")
    b.append("")
    # Cold read 4 (reader F, items 10 and 13): the state words are defined on Find a test (state_items); here one sentence
    # with the counts of the single tests, and the conflicting records counted against Review's.
    printed = sum(v for k, v in sc.items() if k.endswith("(printed; not a numbered soil)"))
    b.append(f"The state column uses the words that [Find a test](../experiments/index.qmd) defines. Of the "
             f"{sum(sc.values())} records of kind `single`, "
             f"{sum(v for k, v in sc.items() if k in ('loose', 'intermediate', 'dense'))} are tied to a numbered soil (one "
             "of the twelve soils of the report's soil table, Table 2-3 of Volume I, each one material at a set relative "
             f"density) and carry its state; {printed} carry a state that the report prints but no numbered soil "
             f"(\"printed; not a numbered soil\"); {sc.get('state not printed', 0)} carry neither (\"state not printed\"); and "
             f"{n_conflict_single} have \"conflicting evidence\", two places in the report that give different soil numbers or "
             "states"
             + (f" (the [Review](../review/index.qmd) page lists all {n_conflict} such records, of every kind)."
                if n_conflict != n_conflict_single else "."))
    b.append("")
    headers = ["soil", "state"] + types + ["all"]
    rows = []
    for (f, s) in keys:
        vals = [cells.get((f, s, t), 0) for t in types]
        rows.append([term(f), s] + [str(v) for v in vals] + [str(sum(vals))])
    tot = [sum(cells.get((f, s, t), 0) for (f, s) in keys) for t in types]
    rows.append(["**all**", "", *[f"**{v}**" for v in tot], f"**{sum(tot)}**"])
    b.append("::: {.coverage}")
    b.append(table(headers, rows, num_cols=types + ["all"]))
    b.append(":::")
    b.append("")
    # The test types named from the table's own columns (until 2026-11-28 a typed list that named `gs` and `tx`, which
    # have no single test, and left out `imp` and `mdrop`).
    b.append(": Test types: " + ", ".join(f"`{t}` {TEST_TYPES[t][1] if t in TEST_TYPES else t}" for t in types)
             + ". Source: `data/experiments/index.csv`, records of kind `single`.")
    b.append("")
    b.append("## Five counts that measure different things")
    b.append("")
    b.append(table(["count", "value", "what it counts"], [[k, str(v), w] for k, (v, w) in c.items()], num_cols=["value"]))
    b.append("")
    b.append("## Open decisions")
    b.append("")
    open_d = [r for r in d["decisions"] if not r["decision"].strip()]
    if open_d:
        b += ["Decisions not yet taken, from the [Decisions](../decisions.qmd) page:", ""]
    b += [f"- **{r['id']}** ({r['date']}): {r['question']} Options: {r['options']}. {r.get('note', '')}".rstrip() for r in open_d] or ["None open."]
    b.append("")
    b.append("## Recent changes")
    b.append("")
    b.append("{{< include ../_changes.md >}}")
    return page("Project records", "\n".join(b),
                ["data/experiments/index.csv", "data/materials/materials.csv", "qa/audits.csv", "docs/decisions.csv"], reader=True)


def page_about(d):
    used = {r["source_id"] for r in d["experiments"]}
    top, _ = read_cff()
    version, doi = top["version"], top.get("doi", "")
    bib, has_doi = release_bibtex()
    # both counts from the index (Codex's fact check of round 2: "most records" was false, 142 of 348 on 2026-11-28)
    n_single = sum(1 for r in d["experiments"] if r["kind"] == "single")
    # Round 4 of the site text (2026-11-28): the opening says what the tests are and what a user gets (cold read of round
    # 3, About); the review procedure is told once, in Methods, and the status words are defined once, in the Glossary.
    # static wheel data describe the wheels, not a test of soil, so they are not in the list of tests (1.1.0)
    used_types = [t for t in TEST_TYPES if t != "wstat" and any(r["test_type"] == t for r in d["experiments"])]
    b = ["Terramechanics Reference Data is a data set of measured soil tests, published so that a simulation of a test can "
         "be compared with the measurement. The tests come from the sources listed under Sources below, and include "
         + ", ".join(TEST_TYPES[t][1] for t in used_types[:-1]) + " and " + TEST_TYPES[used_types[-1]][1] + ". "
         # Codex's review of the 1.0.1 candidate: 16 of the 142 single-test records hold no points, so "for each test,
         # the points" was false; the version-specific sentence on the 1968 study moved to the source's `scope`
         "For each test, the data set gives the setup of the test, with the page of the source for each value, and, where "
         "a figure of the source that plots the test has been read, the points read off it, in SI units, each with a reading bound (how "
         "precisely the point could be read off the printed figure) and a status word that says how the point was "
         "checked. Each entry of the data set is a record, with its own web page and record id. "
         f"Of the {len(d['experiments'])} records, {n_single} are individual physical tests; the others are curves, tables "
         "or numbers that a source gives "
         "for a group of tests (the [Glossary](../glossary/index.qmd#kinds) lists the kinds of record). The "
         "Simulation-Based Engineering Laboratory (SBEL) of the University of Wisconsin-Madison maintains the data set.", ""]
    b.append("## Sources")
    b.append("")
    # Dan, 2026-11-28: the sources are listed from sources/register.csv (works that hold records), each with its record
    # count and its `scope` (the parts of the source the records draw on), not named in fixed words
    n_rec = Counter(SOURCES[r["source_id"]]["work_id"] for r in d["experiments"])
    works = OrderedDict()
    for x in d["register"]:
        if x["work_id"] in n_rec:
            works.setdefault(x["work_id"], []).append(x)
    b.append("The records of the data set come from the sources below. The [Sources](../sources/index.qmd) page gives the "
             "full reference and BibTeX entries of each.")
    b.append("")
    for k, (wid, rows) in enumerate(works.items(), 1):
        x = rows[0]
        vols = [f"[{y['volume_label'] or 'the document'}]({y['url'].split(';')[0].strip()})" for y in rows if y["url"]]
        images = (" This website shows images of the pages that the records cite, made from the archived copy, but not "
                  "the full document." if x["page_images"] == "yes" else "")
        b.append(f"{k}. **{x['work_label']}**, {n_rec[wid]} records. {x['scope']}"
                 + (f" Online copy: {', '.join(vols)}." if vols else "") + images)
    b.append("")
    b.append("## How the numbers were read and checked")
    b.append("")
    b.append("Most numbers in report AM-68-1 (Bendix, 1968) exist only as curves and plotted symbols in printed figures. Two AI systems, "
             "Claude (made by Anthropic) and Codex (made by OpenAI), each read the points off every scanned figure without "
             "seeing the other's result (each such pass is an AI reading); a script compared the two AI readings, two new AI "
             "sessions reviewed the points where they differed without knowing which reading was whose, and human "
             "reviewers then checked a sample of the points on the scan. Each point's status word records what happened "
             "to it: the [Glossary](../glossary/index.qmd#status-words) defines the seven status words in one table, and "
             "[Methods](../methods/index.qmd#the-two-agent-method-in-one-paragraph) gives the procedure, its exceptions "
             "and the counts.")
    b.append("")
    # Codex's review of the 1.1.0 candidate: "agreed on every number" was false (the WES tables hold settled and
    # unresolved cells, and 6 cells of the soil table are typography-resolved or uncertain); the counts are computed
    mc = Counter(s for r in d["materials_meta"].get("cells", []) for s in r["cell_status"].values())
    rc, wc = Counter(), Counter()   # tables of test runs; tables of wheel data (no test), counted apart as on the landing page
    tt = {r["experiment_id"]: r["test_type"] for r in d["experiments"]}
    for e, x in d["runs"].items():
        (wc if tt.get(e) == "wstat" else rc).update(x["meta"].get("by_status", {}))
    n_rows, n_cells = sum(rc.values()), sum(mc.values())
    words = {"typography-resolved": "settled as a question of typography", "uncertain": "marked uncertain",
             "pending-review": "left unresolved"}
    other = [f"{n} {'was' if n == 1 else 'were'} {words.get(s, s)}" for s, n in sorted(mc.items()) if s != "agreed"]
    b.append("Numbers that a source prints in tables were typed out twice, once by Claude and once by Codex, and a script "
             "compared the two transcriptions cell by cell. Where the two transcriptions differed, or a cell could not be "
             "read, a written rule or a further reading of the page settled the cell, or the cell is marked as unresolved."
             + (f" In the 1968 report's table of its twelve soil conditions, the two transcriptions agreed on "
                f"{mc['agreed']} of the {n_cells} cells" + ("; of the other cells, " + " and ".join(other) if other else "")
                + "." if n_cells else "")
             + (f" In the printed tables of test runs, {rc['agreed']} of the {n_rows} rows agreed in every cell"
                + (f", {rc['resolved']} {'was' if rc['resolved'] == 1 else 'were'} settled by a fresh reading of the page"
                   if rc["resolved"] else "")
                + (f", and {rc['pending-review']} contain an unresolved cell" if rc["pending-review"]
                   else "") + "; each record's web page gives its own counts." if n_rows else "")
             + (f" In the tables of wheel data, which describe the wheels and hold no test, {wc['agreed']} of the "
                f"{sum(wc.values())} rows agreed in every cell." if wc else "")
             + ("" if table_cell_audits(d) else " No human reviewer has checked a number taken from a table yet."))
    b.append("")
    b.append("The values of the data points are in SI units. Each point also keeps its coordinates in the units of the "
             "plot (for example inches and pounds-force) and its position on the scan in pixels, and each number from a "
             "table keeps its printed form. The list of all records, `data/experiments/index.csv`, keeps the setup values "
             "as the report prints them; the web page of each record gives them in SI units. The "
             "[Figures](../figures/index.qmd) page draws the two AI readings of each figure over the scan.")
    b.append("")
    b.append("## Known limitations")
    b.append("")
    b.append("1. The report rarely gives the uncertainty of its experiments. Where it repeats a test on soil beds prepared "
             "in a similar way, the repeats show how much a result varied.")
    b.append("2. Many setups are incomplete: the report often does not print the depth of a soil bed or how the soil was "
             "placed. The web page of each record names the setup values that the report does not give.")
    b.append("3. Where the report contradicts itself (for example, two figures label one test differently), the data state "
             "the contradiction and do not choose a side. The open questions, under [Project records](../records/index.qmd), "
             "list what could not be settled.")
    b.append("")
    # The citation of the data set, for a person who needs a finished reference (Dan, 2026-11-27: "It should cite Dan and
    # Radu"). The section lives here and not on the Download page; the Download page keeps a pointer under the same heading.
    # tools/make_public_release.py (CITATION_FILES) names the files that may carry the name of an author who is also a
    # student reviewer, in BibTeX's "Family, Given" form only. It lists the Download page, not this one, and it does not
    # know the "Family, G." form of the plain reference. No author is a reviewer today, so the release builds; if a
    # reviewer joins the author list, add site/about/index.qmd with its rendered files, and the plain form, there.
    b.append("## How to cite {#how-to-cite}")
    b.append("")
    b.append("A paper that uses the data cites the version of the data set that it used and, for the numbers themselves, "
             f"the source of each record used (the [Sources](../sources/index.qmd) page gives each source's reference). The "
             f"reference for version {version} of the data set:")
    b.append("")
    b.append("> " + release_reference())
    b.append("")
    b.append("The same reference as a BibTeX entry"
             + ("" if has_doi else " (the entry has no DOI, because this version has not been archived)") + ":")
    b.append("")
    b += ["```bibtex", bib, "```", ""]
    if doi.startswith("10.5281/zenodo"):
        b.append("The data set has one DOI for each version and one DOI for all versions:")
        b.append("")
        b.append(f"1. The version DOI, {doi}, identifies version {version} only. A paper that uses numbers from the data "
                 "set cites this DOI, so that a reader of the paper can retrieve the same numbers.")
        b.append(f"2. The all-versions DOI, [{ZENODO_ALL_VERSIONS_DOI}](https://doi.org/{ZENODO_ALL_VERSIONS_DOI}), always "
                 "leads to the newest version. It suits a general mention of the data set.")
        b.append("")
    fid = d["observations"].get(PILOT_RECORD, {}).get("meta", {}).get("figure_id", "")
    fig = d["fig_by_id"].get(fid)
    # the curve's printed label, from the index row's notes ("Curve C of F2-42 ..."), so that the example names the curve
    # as the home page does; no match leaves the curve out
    row = next((r for r in d["experiments"] if r["experiment_id"] == PILOT_RECORD), {})
    m = re.search(rf"Curve (\w+) of {re.escape(fid)}\b", row.get("notes_claude", "")) if fid else None
    curve = f", curve {m.group(1)}" if m else ""
    b.append("To point to a single record, a citation adds the record id and the place in the report that prints the "
             "record's numbers"
             + (f", for example: record `{PILOT_RECORD}`, AM-68-1 Vol. I, {fig_label(fid)}{curve}, printed page "
                f"{fig['printed_page']}, PDF page {fig['pdf_page']}. In this record id, `b68` stands for the 1968 Bendix "
                "report and `lpt-024` for the report's load-penetration test No. 24." if fig else ".")
             + " The web page of each record gives these items under the heading \"How to cite\".")
    b.append("")
    # Round 4 (cold read of round 3, About): the record-id policy is on Project records (page_records), the BibTeX entries
    # of the 1968 report on Sources (page_sources), and the note on the archived website text on Download (page_downloads).
    b.append("## Contribute and follow the work")
    b.append("")
    b.append("1. [Contribute](../contribute/index.qmd): how to send data from new physical tests, scripts that run virtual "
             "experiments, and corrections.")
    b.append("2. [Download](../downloads/index.qmd): the files that cover the whole data set, and the license of the data.")
    b.append("3. [Project records](../records/index.qmd): " + ("" if private("docs/ROADMAP.md") else "the roadmap, ")
             + "the decisions taken in the project, the log of the human reviewers' checks and the list of open "
             "questions.")
    return page("About", "\n".join(b), ["sources/register.csv", "CITATION.cff", "corpus/1968/figures.csv"], reader=True)


def page_contribute(d):
    # Cold read 4 (reader F, item 20): the page names the report and the repository.
    b = [DATASET_INTRO + " The data set is open to contributions of two kinds, data from a physical test and scripts that "
         "run a virtual experiment, and to corrections. The maintainers (the project's team at the Simulation-Based Engineering "
         "Laboratory, University of Wisconsin-Madison) review each contribution; an accepted one is credited and listed "
         "in the changelog of the version of the data set that adds it.", ""]
    b.append("## Data from a physical test")
    b.append("")
    b.append("A test is useful for judging a simulator when its setup can be rebuilt. A submission contains:")
    b.append("")
    b.append("1. the measured quantities, as numbers, in SI or with their units stated;")
    b.append("2. the soil: what it is, its grain size, and its density in the test;")
    b.append("3. the bed: container size, fill depth, and how the soil was placed;")
    b.append("4. the tool or vehicle: shape, size, mass where it matters;")
    b.append("5. the motion: how the tool moved or was loaded, and how fast;")
    b.append("6. what was measured, with which instrument, and anything known about its accuracy;")
    b.append("7. what is not known, said plainly;")
    b.append("8. the source (a report, a paper, or the laboratory that ran the test) and permission to share the data.")
    b.append("")
    b.append("## A script that runs a virtual experiment")
    b.append("")
    b.append("A virtual experiment script rebuilds, in a simulator, one of the tests of this data set. A submission "
             "states:")
    b.append("")
    # Until 2026-11-28 item 3 pointed to "the choices left to the user on the test's card": only the pilot record
    # (PILOT_RECORD) has a card; the other test pages mark a missing input "not reported" in "Reproduce this test".
    b.append("1. which test the script rebuilds (the record id given on the test's web page);")
    b.append("2. the simulator and its version;")
    b.append("3. the inputs the script chooses where the report gives no value (a test's web page marks such inputs *not "
             "reported* or *left to the user*), with the reason for each choice;")
    b.append("4. the script's output, in the quantity that was measured (for a load-penetration test, the load on the "
             "tool against the tool's penetration).")
    b.append("")
    b.append("## Corrections")
    b.append("")
    b.append("A correction can be a point that looks wrong, a better scan of a page of the 1968 report, or an answer to one of "
             "the [open questions](../open-questions.qmd). Name the report's volume and its printed or PDF page and, for a "
             f"point, where the point lies on the scan. For a value that looks wrong, the [Report a problem with a value]"
             f"({ISSUE_FORM}) form asks for the version of the data set (the form's field \"Release\"), the record id, the "
             "figure or table, the printed and PDF pages, and the evidence.")
    b.append("")
    b.append("## How to send it, and how it is reviewed")
    b.append("")
    b.append(f"Open an issue on the project's GitHub repository, {REPO_NAME}. The maintainers check contributed data "
             "against its source, and run a contributed script to confirm that it gives the output it states. Accepted "
             "contributions follow the same rule as the rest of the data set: every number can be traced to its source. "
             f"Feedback not meant to be public goes to {CONTACT}.")
    return page("Contribute", "\n".join(b), ["tools/build_site.py"], reader=True)


def outside_blind_review(d):
    """The points whose AI review did not go through the blind review by two AI reviewers, counted from the decision
    notes of observations.csv: a point counts when its reading status (kept in the note after 'was' once two students
    confirmed it) is `resolved` or `one-sided-verified` and its note names neither a blind adjudication nor the blind
    audit re-check. Returns (Counter, words for the other figures, record ids of the other figures' points). Counter
    keys: `c1b_resolved` and `c1b_verified`, points of Fig. C-1B of Volume II, the first figure read, which Claude
    settled or verified alone, knowing which reading was whose, before the blind procedure existed
    (qa/curves-pilot-b1/review.md); `c1b_resolved_confirmed` and `c1b_verified_confirmed`, those of them that two
    students later confirmed (status `confirmed` now; the rest keep `resolved` or `one-sided-verified`: Codex's fact
    check of round 2 asked for both numbers); `c1b_verified_own`, the verified points that Claude's own reading
    supplied; `rule_resolved`, points of other figures, of which `rule_span` were settled by a `span` decision (a broad
    crest kept with a wider bound on its time) and the rest by the 2 px rule; `rule_recs_resolved`, every `resolved`
    point (now or before a student confirmation) of the records that hold the `rule_resolved` points. On 2026-11-28 the
    rule points were 3 end and peak points of the model-drop Figs. 5-24 and 5-32 (b68-mdrop-10 and -11), settled after
    Codex's reviews: 2 line ends by the written rule that a mark more than 2 px past the line's last ink is off the line,
    and Fig. 5-24's flat top by a span decision (qa/curves-s5-b1/review.md, "Ends of the lines", items 1, 4 and 6); the
    other 2 `resolved` points of those records went through blind adjudication. Verified one-sided points of other
    figures are not counted: their decision notes do not always name the blind round, and the C-1B pilot is the only
    batch reviewed before the blind procedure (D-023)."""
    c, figs, recs = Counter(), [], []
    for o in d["observations"].values():
        panels = o["meta"].get("panels") or {}
        for x in o["rows"]:
            st, note = x["status"], x.get("note") or ""
            now_confirmed = st == "confirmed"
            if now_confirmed:
                m = re.search(r"; was ([a-z-]+)", note)
                st = m.group(1) if m else st
            if st not in ("resolved", "one-sided-verified") or "blind adjudication" in note or "audit re-check" in note:
                continue
            p = panels.get(x["panel"]) if isinstance(panels, dict) else None
            fid = (p or {}).get("figure_id") or o["meta"].get("figure_id") or ""
            if fid == "FC-1B":
                key = "c1b_resolved" if st == "resolved" else "c1b_verified"
                c[key] += 1
                c[key + "_confirmed"] += now_confirmed
                c["c1b_verified_own"] += st == "one-sided-verified" and x["source"].startswith("claude")
                # decision 5 of qa/curves-pilot-b1/review.md: peaks checked against Claude's own traced curve, first and
                # last points against end symbols already verified (Codex's wording of round 4 of the site text)
                if st == "one-sided-verified" and x["point_kind"] == "feature":
                    c["c1b_peak"] += note.startswith("peak")
                    c["c1b_end"] += note.startswith(("first point", "last point"))
            elif st == "resolved":
                c["rule_resolved"] += 1
                c["rule_span"] += "use span" in note
                if fid and fid not in figs:
                    figs.append(fid)
                if x["experiment_id"] not in recs:
                    recs.append(x["experiment_id"])
    # every resolved point of those records, blind or not, so that the page can say how the others were settled
    for i in recs:
        for x in d["observations"][i]["rows"]:
            c["rule_recs_resolved"] += x["status"] == "resolved" or (x["status"] == "confirmed"
                                                                    and "; was resolved" in (x.get("note") or ""))
    # the figures named in words, grouped by volume: "Figs. 5-24 and 5-32 of Volume I"
    words = []
    for vol, ids in (("I", [f for f in figs if f in d["fig_by_id"]]), ("II", [f for f in figs if f not in d["fig_by_id"]])):
        labels = [fig_label(f)[len("Fig. "):] if fig_label(f).startswith("Fig. ") else fig_label(f) for f in sorted(ids)]
        if labels:
            words.append(("Figs. " + ", ".join(labels[:-1]) + " and " + labels[-1] if len(labels) > 1 else "Fig. " + labels[0])
                         + f" of Volume {vol}")
    return c, " and ".join(words), sorted(recs)


def page_glossary(d):
    gl = {r["term"]: r for r in read_csv("corpus/1968/glossary.csv")}
    def cite_gl(r):
        return f"AM-68-1 Vol. I, printed {r['printed_page']}, PDF {r['pdf_page']}"
    b = ["The codes, symbols and status words used on the web pages of this site. Where the 1968 report that the data "
         "come from (Bendix, AM-68-1) defines a term itself, the report's own definition is quoted with the printed page "
         "it appears on.", ""]
    b.append("## Soils {#soils}")
    b.append("")
    rows = []
    for code, name in SOIL_NAMES.items():   # in the order of the report's soil table, Table 2-3
        r = gl.get(code)
        if r:
            rows.append([term(code), name, esc(r["definition"]), cite_gl(r)])
        else:
            m = next((m for m in d["materials"] if m["bendix_designation"].split()[0] == code), None)
            rows.append([term(code), name, esc(m["description_verbatim"]) if m else "", "AM-68-1 Vol. I, Table 2-3, printed 2-16, PDF 41"])
    b.append(table(["code", "soil", "the report's definition", "where printed"], rows, widths=(9, 25, 44, 22)))
    b.append("")
    lm = gl.get("LM SMS")
    b.append("A *narrowly graded* soil has grains of nearly one size; a *broadly graded* one mixes a wide range of sizes. "
             f"{term('RSM')} stands for either mixture of {term('RS')} and crushed marble. The LSM clay is \"air-floated kaolin "
             "clay\" (AM-68-1 Vol. I, printed 2-15, PDF 40), mixed with the RC2 cinders \"1:1 (by weight)\" (AM-68-1 Vol. II, "
             "printed A-73, PDF 74). The report's soil table gives each soil at one or more states, as 12 soil conditions "
             "numbered 1 to 12 (the [Soils](../materials/index.qmd) page)."
             + (f" In the report's definitions, LM SMS is the study itself: the {lm['definition'].rstrip('.')} ({cite_gl(lm)})." if lm else ""))
    b.append("")
    # the WES soil codes, which Find a test and the WES record pages use (Codex's review of the 1.1.0 candidate); the
    # quotations are facts both AI readings state ([both] in corpus/wes-m71-10-setup-facts.md: F1-35, F2-50, F2-60)
    if any(r["source_id"] in WES for r in d["experiments"]):
        b.append("The WES wheel tests used two soils. LSS, the lunar soil simulant, is crushed basalt: \"The soil used in this "
                 "study was crushed basalt purchased from the Basalt Rock Company, Napa, California\" (WES M-71-10 Rpt. 1, "
                 "printed 3, PDF 11). The WES reports prepare it to soil conditions labeled LSS1 to LSS5, each with its own "
                 "density and strength; for example, LSS5 is \"medium dense to dense, with essentially higher cohesion\" (WES "
                 "M-71-10 Rpt. 2, printed 3, PDF 16). YUMA stands for Yuma sand, used \"air-dry, dense\" (WES M-71-10 Rpt. 2, "
                 "printed 5, PDF 18). The [Soils](../materials/index.qmd#wes-soil-conditions) page gives the measured "
                 "properties of the WES soil conditions that are in the data; no human reviewer has checked the WES "
                 "values yet.")
        b.append("")
    b.append("## Soil states {#states}")
    b.append("")
    states = []
    for key, word in (("LOOSE", "loose"), ("INTER", "intermediate")):
        if key in gl:
            states.append([word, esc(gl[key]["definition"]), cite_gl(gl[key])])
    dense = next((r for r in gl.values() if r["definition"].startswith("Dense")), None)
    if dense:
        states.append(["dense", esc(dense["definition"]), cite_gl(dense)])
    b.append(f"A state is a range of {define('Dr')}: 0 at the soil's loosest reference state and 1 at its densest "
             "reference state (the maximum and minimum void ratios found by the minimum-maximum density tests); a bed packed past the densest "
             "reference state reads above 1.")
    b.append("")
    b.append(table(["state", "the report's definition", "where printed"], states, widths=(15, 60, 25)))
    b.append("")
    b.append("## Test types {#tests}")
    b.append("")
    b.append(table(["code on this site", "test", "what is measured"],
                   [[f"`{t}`", f"{name}, {term(TYPE_CODE[t])}" if t in TYPE_CODE else name,
                     f"{what}, and its peak, {term('Gp')}" if t == "dpt" else what] for t, (name, _, what) in TEST_TYPES.items()],
                   widths=(14, 30, 56)))
    b.append("")
    b.append("## Symbols {#symbols}")
    b.append("")
    sym = {r["symbol"]: r for r in read_csv("corpus/1968/symbols.csv")}
    def scite(s):
        r = sym.get(s)
        return f"AM-68-1 Vol. I, printed {r['printed_page']}, PDF {r['pdf_page']}" if r else ""
    b.append(table(["symbol", "meaning", "where the report defines it"], [
        [term("Dr"), "relative density: 0 at the soil's maximum void ratio (loosest reference state), 1 at its minimum (densest reference state); computed from the void ratio and those two limits, so a bed packed past the densest reference state reads above 1 (Vol. II reports up to 1.16)", scite("$D_r$")],
        ["unit weight, γ", "weight of soil per unit volume; the report prints it in pcf (pounds per cubic foot). This site gives the bulk density, mass per unit volume, in kg/m³", scite("γ")],
        ["friction angle, φ", "the angle of internal friction of the soil, from the direct shear tests", scite("φ")],
        ["E", "elastic (Young's) modulus", scite("E")],
        # Table 2-3's footnote says "measured by sonic means"; three moduli are estimates (ESTIMATED_MODULUS)
        ["", "the soil table's modulus is measured by sonic means at 27.6 kPa (4 psi) confinement, except for soils 5, 10 and 12, for which the report determined no modulus and whose moduli the soil specifications call estimates", "AM-68-1 Vol. I, Table 2-3, printed 2-16, PDF 41; " + ESTIMATED_MODULUS_CITE.replace("AM-68-1 ", "")],
        ["C", "cohesive strength, as used in the bearing capacity equation", scite("C")],
        ["", "the report found the apparent cohesion from its shear tests too large to match its bearing tests", "AM-68-1 Vol. I, printed 2-47, PDF 72"],
        [term("Gp"), "peak deceleration of the dynamic penetrometer, in g (one g is 9.81 m/s²)", "AM-68-1 Vol. I, Fig. 2-52, printed 2-89, PDF 114"],
        # D50 is a median; the report calls it the "mean grain size (by weight)" (printed 2-26, PDF 51; cold read T-F3)
        [term("D50"), "median grain size, which the report calls the mean grain size: the grain size that half of the soil, by weight, is finer than", "AM-68-1 Vol. I, printed 2-26, PDF 51"],
        [term("D10"), "effective size: the grain size that 10 percent of the soil, by weight, is finer than", "AM-68-1 Vol. I, printed 2-26, PDF 51"],
        [term("D60"), "the grain size that 60 percent of the soil, by weight, is finer than", "AM-68-1 Vol. I, printed 2-26, PDF 51"],
        [term("Cu"), "uniformity coefficient, D60 divided by D10; near 1 for a narrowly graded soil", "AM-68-1 Vol. I, printed 2-26, PDF 51"],
        [term("D95"), "the grain size that 95 percent of the soil, by weight, is finer than", "AM-68-1 Vol. I, Table 2-3, printed 2-16, PDF 41"]],
        widths=(15, 58, 27)))
    b.append("")
    b.append("## Units {#units}")
    b.append("")
    # A point read off a plotted curve was never printed as a number, so its kept value is "in the units of the plot".
    b.append("Values are in SI. The report uses customary units, and the data keep the value in the report's units beside "
             "each converted value: the number as printed, for a value from a table or the text, and the value in the units "
             "of the plot, for a point read off a curve. The conversions use exact factors, shown here rounded to seven "
             "significant digits.")
    b.append("")
    b.append(table(["unit in the report", "SI"], [
        ["inch (in)", f"{FACTORS[('in', 'm')] * 1000:g} mm"],
        ["pound-force (lb, lbf)", f"{FACTORS[('lbf', 'N')]:.6f} N"],
        ["pound per square inch (psi)", f"{FACTORS[('psi', 'Pa')] / 1000:.6f} kPa"],
        ["pound per square foot (psf)", f"{FACTORS[('psf', 'Pa')]:.6f} Pa"],
        ["pound per cubic foot (pcf), as a bulk density", f"{FACTORS[('pcf', 'kg_m3')]:.6f} kg/m³"],
        ["inch per minute (in/min)", f"{FACTORS[('in_min', 'm_s')] * 1000:.6f} mm/s"]]))
    b.append("")
    b.append("## Status words {#status-words}")
    b.append("")
    # Round 4 of the site text (2026-11-28, decided with Codex): this table is the one place that defines the seven
    # status words: what happened to the point and who did it. It does not rank `resolved` against `agreed` by
    # confidence. The procedure, its exceptions and their counts are told once, on the Methods page (page_methods_index).
    method = "../methods/index.qmd#the-two-agent-method-in-one-paragraph"
    b.append("Each point read off a figure carries one status word, which says what happened to the point and who checked "
             "it. An *AI reading* is the set of points that one AI system (Claude, made by Anthropic, or Codex, made by "
             "OpenAI) read off a figure without seeing the other system's result; every figure has two. A **reading "
             "bound** is a half-width (plus or minus) that says how precisely a point could be read off the printed "
             "figure; it is not a standard deviation, and not the uncertainty of the experiment. "
             f"[Methods]({method}) describes the procedure, its exceptions and how many points each concerns.")
    b.append("")
    b.append(table(["status", "what happened to the point", "who did it"], [
        ["`agreed`", "both AI readings hold the point, and their values match within the sum of the two readings' reading "
                     "bounds", "a script that compares the two AI readings"],
        ["`resolved`", "the two AI readings disagreed on the point, and a further look at the scan settled which reading "
                       "the point keeps",
         "as a rule, two AI reviewers, a new session of Claude and a new session of Codex, who could not tell which "
         f"reading was whose and both chose the same reading; a few points were settled by a written reading rule, and "
         f"those of Fig. C-1B of Volume II by Claude alone ([Methods]({method}))"],
        ["`one-sided-verified`", "only one AI reading holds the point, and a check found the point right",
         "usually, a new session of the AI system whose reading had omitted the point, which checked it on the scan; on "
         f"Fig. C-1B of Volume II, Claude alone, for some points against its own traced curves or against plot symbols "
         f"already checked ([Methods]({method}))"],
        ["`one-sided`", "only one AI reading holds the point, and no check has found the point right",
         "nobody yet: the point has not been reviewed, or the review did not settle it"],
        ["`pending-review`", "the two AI readings disagree on the point, and the disagreement has not been settled",
         "nobody yet: the point has not been reviewed, or the AI reviewers still differed after a second round"],
        ["`audited`", "the two AI readings had agreed on the point (`agreed`), and then two human reviewers each found "
                      "the point correct on the scan", "two human reviewers, after the script"],
        ["`confirmed`", "the point had one of the other statuses (`resolved`, `one-sided-verified`, `one-sided` or "
                        "`pending-review`), and then two human reviewers each found the point correct on the scan",
         "two human reviewers, after the AI readings and reviews"]]))
    b.append("")
    b.append("The lists of tests and soils also carry a status for each row, built the same way: `agreed`, `normalized` "
             "(matched once units or spelling were made the same), `resolved` or `resolved-with-notes` (settled by a "
             "further look at the report's page, with a note), `rule` or `convention` (settled by a documented rule), "
             "`provisional` (a count to be redone), `conflict` (the report gives two different values) and `one-sided`.")
    b.append("")
    b.append("## Missing values {#missing}")
    b.append("")
    b.append("A value the data do not have is never shown as a blank or a zero, but as one of these:")
    b.append("")
    b.append(table(["shown as", "meaning"], [
        ["not reported", "the report does not give it"], ["not yet extracted", "the report gives it, but it is not in the data yet"],
        ["unreadable", "the scan does not allow a reading"], ["conflicting evidence", "the report gives two different values"],
        ["not applicable", "the quantity has no meaning for this test"]]))
    b.append("")
    b.append("## Kinds of record {#kinds}")
    b.append("")
    b.append("A record is one entry of the data set, with its own web page and record id, such as `b68-lpt-024` (`b68` for "
             "the 1968 Bendix report, `lpt-024` for load-penetration test No. 24). Each record is of one of these kinds:")
    b.append("")
    b.append(table(["kind", "meaning", "an independent test?"], [
        ["single", "one physical test on one soil bed", "yes"],
        ["averaged-series", "a curve the report says is averaged from several tests", "no"],
        ["derived-series", "a result the authors drew from identified tests, such as a failure envelope from several shear tests", "no"],
        ["correlation", "a fitted curve drawn without the points behind it", "no"],
        ["summary", "a number that exists only in the text", "no"],
        ["sample", "a sample from a soil bin, analyzed for grain size and density", "a measurement, not a test on a bed"],
        ["run-table", "a printed table of separate runs, one physical test per row (the subscale drag tests; the detail "
                      "correlation drops of the LM model, one record per soil family); in a WES wheel table, one line per "
                      "pass of a test, with printed average lines (the column `row_kind` of `runs.csv` says which)",
         "yes, each run (in a WES wheel table, each test, over its passes)"]]))
    return page("Glossary", "\n".join(b), ["corpus/1968/glossary.csv", "corpus/1968/symbols.csv", "data/materials/materials.csv", "tools/to_si.py"], reader=True)


# ---- the virtual experiment card (plan v3, A3): docs/MAINTAINING.md, "Virtual experiment card"

# The labels are the headings of the card's tables, one table per group, since the fresh page text of 2026-11-28 (Dan
# chose it); until then one table held every group and the last two read "Measured" and "Missing: choices left to the
# user". The Tool row about the cylinder's position points to the last label by name.
CARD_GROUPS = (("terrain", "Soil"), ("domain", "Bed"), ("body", "Tool"), ("motion", "Motion"),
               ("environment", "Environment"), ("measured", "Measured quantities"), ("choices", "Left to the user"))
# Table 2-3's moduli are "measured by sonic means" (its footnote), except three that the soil specifications of Volume II
# call estimates: soil No. 5, 7,800 psi (printed A-41, PDF 42); soil No. 10, 4,000 psi (printed A-79, PDF 80); soil
# No. 12, about 20,000 psi (printed A-93, PDF 94). Soil No. 10 was left out until Codex's final fact check of phase 2
# (2026-11-28), and the setup rows called all three sound-wave measurements. {soil_no: (printed page, PDF page)}
ESTIMATED_MODULUS = {"5": ("A-41", 42), "10": ("A-79", 80), "12": ("A-93", 94)}
ESTIMATED_MODULUS_CITE = ("AM-68-1 Vol. II, " + "; ".join(f"printed {pp}, PDF {pdf}" for pp, pdf in ESTIMATED_MODULUS.values()))
KIND_TAG = {"test": "[reported]{.vk .vk-test}", "ref": "[soil reference]{.vk .vk-ref}",
            "choice": "[left to the user]{.vk .vk-choice}"}
# The report's density chart for each soil family (Vol. II, Appendix A): unit weight against relative density, with the
# 95 percent confidence limits. Used to read a bed's relative density from its printed unit weight (RS only so far).
DENSITY_CHART = {"RS": "b68-dens-fa-3"}
LINKED_PAGES = set()   # (volume, PDF page) of every page a reader page links to; copy_thumbs() copies their images


def page_link(pdf, label, vol=1, depth=1, nowrap=True):
    """A citation that opens the page image (a rendered page in the thumbnail cache), never split across lines unless
    `nowrap` is False: a long citation in running text ("AM-68-1 Vol. I, Table 2-3, printed page 2-16, PDF page 41", on
    Simulate a test) would run past the edge of a phone's screen if it could not wrap."""
    LINKED_PAGES.add((vol, int(pdf)))
    return f"[{label}]({'../' * depth}{IMG_REL if vol == 1 else IMG_REL2}/p{int(pdf):04d}.png)" + ("{.nw}" if nowrap else "")


def fig_cite_short(d, fid):
    """A figure cited briefly inside the card (the card's lead names the report), linked to its page image."""
    if fid in d["fig_by_id"]:
        f = d["fig_by_id"][fid]
        return page_link(f["pdf_page"], f"{fig_label(fid)}, p. {f['printed_page']} (PDF {f['pdf_page']})")
    f = d["fig2_by_id"].get(fid)
    return page_link(f["pdf_page"], f"Vol. II, {fig_label(fid)}, p. {f['printed_page']} (PDF {f['pdf_page']})", vol=2) if f else fid


def text_page(printed, pdf, prefix=""):
    """A Volume I text page cited briefly inside the card, linked to its page image."""
    return page_link(pdf, f"{prefix}p. {printed} (PDF {pdf})")


def inches_mm(s):
    """'4 inch cylinder' -> (101.6, '4 in'); the first number of a printed length in inches."""
    m = re.search(r"\d+(?:\.\d+)?", s or "")
    return (float(m.group(0)) * 25.4, f"{m.group(0)} in") if m else (None, "")


def rate_mm_s(r):
    m = re.fullmatch(r"(\d+(?:\.\d+)?) in/min", (r["rate_printed"] or "").strip())
    return to_si(float(m.group(1)), "in_min", "m_s") * 1000.0 if m else None


def page_text(pdf_page):
    p = ROOT / "corpus" / "1968" / "pages" / f"p{int(pdf_page):04d}.md"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def printed_in(d, r, figs, pattern):
    """The record's figures that print a value matching `pattern` for THIS test, cited: first in the legend entry
    that names the test (from its label to the next test or entry), else anywhere on the page. An empty string when
    no page prints it, so a missing citation shows instead of a guess."""
    num = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
    label = re.compile(rf"LPT No\.?\s*{re.escape(num)}\b")
    def entries(f):
        legend = next((l for l in page_text(d["fig_by_id"][f]["pdf_page"]).splitlines() if l.startswith("legend:")), "")
        out = []
        for m in label.finditer(legend):
            rest = legend[m.end():]
            stop = min([k for k in (rest.find(";"), rest.find("LPT No")) if k >= 0] or [len(rest)])
            out.append(legend[m.start(): m.end() + stop])
        return out
    hit = [f for f in figs if any(re.search(pattern, e, re.I) for e in entries(f))]
    hit = hit or [f for f in figs if re.search(pattern, page_text(d["fig_by_id"][f]["pdf_page"]), re.I)]
    return "; ".join(fig_cite_short(d, f) for f in hit)


def density_chart_dr(d, family, gamma):
    """Relative density at unit weight `gamma` (N/m^3) on the report's density chart of the soil family: the mean
    curve and the two 95 percent confidence limits, by linear interpolation; None where a curve does not reach it."""
    rec = DENSITY_CHART.get(family)
    obs = d["observations"].get(rec) if rec else None
    if not obs:
        return None, {}
    out = {}
    for sid in ("mean", "lower", "upper"):
        pts = sorted((float(x["x_si"]), float(x["y_si"])) for x in obs["rows"] if x["series_id"] == sid and x["point_kind"] == "trace")
        out[sid] = next((x0 + (gamma - y0) / (y1 - y0) * (x1 - x0) for (x0, y0), (x1, y1) in zip(pts, pts[1:])
                         if min(y0, y1) <= gamma <= max(y0, y1) and y1 != y0), None)
    return rec, out


def curve_letter(d, fid, r):
    """The letter that a Volume I figure's legend gives the curve of this load-penetration test ('C LPT No. 24' on
    Fig. 2-42), or "" when the legend gives none or gives the letter to another curve too (Fig. 2-44 labels two curves
    A). Read from the page transcription, as printed_in does."""
    f = d["fig_by_id"].get(fid)
    if not f:
        return ""
    legend = next((l for l in page_text(f["pdf_page"]).splitlines() if l.startswith("legend:")), "")
    num = re.escape(re.sub(r"^LPT No\. ?", "", r["test_label_printed"]))
    m = re.findall(rf"\b([A-Z]) LPT No\.?\s*{num}\b", legend)
    return m[0] if len(m) == 1 and len(re.findall(rf"\b{m[0]} LPT No", legend)) == 1 else ""


def card_lpt(d, r):
    """The virtual experiment card of a load-penetration test: {group: [entry, ...]}, each entry a dict with `kind` (a key
    of KIND_TAG), `input` (the name of the input, the first column of the group's table), `entry` (what the report gives,
    or for the group "choices" what the report says about the input) and `where` (the citations). Entries of the group
    "choices" also carry `item`, the input as Simulate a test lists it in its step 5 (page_simulate lists the card's
    inputs left to the user in the card's order and counts them, so the list cannot drift from the card), and some carry
    `key`, by which page_simulate finds an entry ("relative-density"). Since the fresh page text of 2026-11-28 (Dan chose
    it, written from a checked fact sheet), each group is its own table with columns Input, Entry, Mark and Source; until
    then each entry was one sentence "<name>: <details>". Built from the index row, the soil table, the figures index,
    the record's points, the page transcriptions and the report's sections on the apparatus and the procedure (facts that
    hold for the LPT bin and its beds in general are said to be general, and cited there)."""
    m = d["mat_by_no"].get(r["soil_no"])
    figs = [t for t in fig_ids(r) if t in d["fig_by_id"]]
    where = "; ".join(fig_cite_short(d, f) for f in figs)
    code = r["soil_family"]
    std_bin = (r["bin_printed_in"] or "").strip() == "18 by 36"
    obs = d["observations"].get(r["experiment_id"])
    num = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
    lpt = f"LPT {num}"
    c = {g: [] for g, _ in CARD_GROUPS}

    def add(group, kind, inp, entry, src, item=None, key=None):
        c[group].append({"kind": kind, "input": inp, "entry": entry, "where": src, "item": item, "key": key})

    # the tool under its own name on every row (cylinder, footpad), so that one thing has one name on the page; the
    # hydraulic cylinder that drives it is "the hydraulic ram" (cold read T-S8)
    tool = r["penetrator_printed"].split()[-1] if r["penetrator_printed"] else "tool"
    cap = lambda s: s[0].upper() + s[1:]
    # soil
    state = state_of_row(d, r)[1].split(" (")[0]
    add("terrain", "test", "Soil", f"{cap(SOIL_NAMES.get(code, code))} ({term(code)}), {state}; printed as "
                                   f"\"{esc(r['state_printed'])}\".", where)
    gamma = None
    if r["unit_weight_printed_pcf"]:
        kg = to_si(float(r["unit_weight_printed_pcf"]), "pcf", "kg_m3")
        gamma = to_si(float(r["unit_weight_printed_pcf"]), "pcf", "N_m3")
        # cold read 5, finding 12: the reason the conversion uses standard gravity is said here; the Environment row
        # says which g a simulation uses
        add("terrain", "test", "Bulk density of the bed",
            f"{kg:.0f} kg/m³. Calculated by this data set: the printed unit weight of the bed, {gamma:,.0f} N/m³ "
            f"({r['unit_weight_printed_pcf']} pcf), divided by standard gravity, {G_STANDARD} m/s², the g that defines the "
            "pound-force.", printed_in(d, r, figs, re.escape(r["unit_weight_printed_pcf"]) + r"\s*pcf"))
    if r["dr_printed"]:
        add("terrain", "test", f"{cap(define('Dr'))} of the bed", esc(r["dr_printed"]) + ".", where)
    if r["gp_printed_g"]:
        add("terrain", "test", f"Dynamic penetrometer reading of the bed, {term('Gp')}",
            f"{r['gp_printed_g']} times standard gravity (printed {r['gp_printed_g']} g). Gp is the peak deceleration of the "
            "dynamic penetrometer, the report's index of the density and uniformity of a bed.",
            printed_in(d, r, figs, r"\(" + re.escape(r["gp_printed_g"]) + r"\)|Gp\s*=\s*" + re.escape(r["gp_printed_g"])))
    t23 = text_page("2-16", 41, "Table 2-3, ")
    if m:
        no = f"soil No. {m['soil_no']}"
        match = (f"The report prints no soil number with {lpt}; this data set matched {lpt} to {no} by the soil and its "
                 "state of packing." if r["soil_no_status"] == "inferred" else f"The report prints this soil number with {lpt}.")
        add("terrain", "ref", "Soil in the report's soil table",
            f"[{cap(no)}](../materials/index.qmd), {esc(m['bendix_designation'])}. {match}", t23)
        # "nominal state" is explained where it first appears (cold read T-G10)
        add("terrain", "ref", f"Nominal state and grain sizes of {no}",
            f"The nominal state is the state listed for {no} in the report's soil table, not the state of the {lpt} bed. "
            f"Nominal state: relative density {m['relative_density']}; bulk density {m['bulk_density_kg_m3']} kg/m³; median "
            f"grain size {term('D50')} {m['mean_grain_size_mm']} mm; uniformity coefficient {term('Cu')} = "
            f"{term('D60')}/{term('D10')} = {m['uniformity_coeff']}; {term('D95')} {m['d95_mm']} mm; fines (grains finer "
            f"than 0.075 mm) {m['percent_passing_200'].replace('<', 'under ').replace('%', ' percent')}.", t23)
        add("terrain", "ref", f"Friction angle of {no}",
            f"{m['friction_angle_deg']} degrees in the nominal state, from direct shear tests.", t23)
        add("terrain", "ref", f"Elastic modulus of {no}",
            f"{float(m['elastic_modulus_Pa']) / 1e6:.1f} MPa in the nominal state, measured with sound waves at a confining "
            "pressure of 27.6 kPa (4 psi). The report warns that static moduli and sound-wave moduli can differ by an order "
            "of magnitude.", f"{t23}; {page_link(104, 'Vol. II, App. B, p. 1 (PDF 104)', vol=2)}")
    add("terrain", "ref", "Water content", "All test soils of the report were air dried: water content 0.2 to 0.3 percent "
                                           "by weight, occasionally 0.6 percent.", text_page("2-103", 128))
    # bed: the bin of this test, and the standard bin it is (cold read T-G12: which bin, and what the glass front covers)
    width = None
    if r["bin_printed_in"]:
        wl = nums(r["bin_printed_in"])
        width = wl[0] * 0.0254
        plan = " by ".join(f"{x * 0.0254:.3f} m" for x in wl)
        pat = r"\s*(?:inch|in\.?|\")?\s*by\s*".join(f"{x:g}" for x in wl)
        add("domain", "test", "Soil bin",
            f"{plan} in plan (printed {r['bin_printed_in']} in)"
            # AM-68-1 Vol. I, printed 2-56, PDF 81: "B. Glass Front - 1\" thick plate glass, 18\" deep"; the report's
            # "deep" is a height here, as for the box (cold read 5, finding 24)
            + (", the standard bin of the report's load-penetration tests. The bin is a plywood box with walls 25 mm thick, "
               "0.914 m deep, standing on load cells that weigh the soil. One wall, the \"glass front\", has a plate of "
               "glass 25 mm thick and 0.457 m (18 in) high. The report does not say which wall is the glass front or where "
               "on the 0.914 m height of the bin the glass sits." if std_bin else "."),
            printed_in(d, r, figs, pat) + (f"; {text_page('2-56', 81, 'Sec. 2.6.1, ')}" if std_bin else ""))
    # tool
    dia, dia_in = inches_mm(r["penetrator_printed"])
    if dia:
        add("body", "test", "Tool", f"A {tool} {dia:.1f} mm ({dia_in}) in diameter, pushed down into the bed by a hydraulic "
                                    "ram (the report's \"hydraulic cylinder\").",
            f"{where}; {text_page('2-56', 81, 'Sec. 2.6.1, ')}")
        if std_bin:
            # AM-68-1 Vol. I, printed 2-59, PDF 84: 9 in from the nearest wall for the 4 in cylinder, 4.5 radii
            add("body", "test", f"Position of the {tool} across the bin",
                f"In the report's standard setup, the axis of a {dia:.1f} mm {tool} is 229 mm (9 in, or 4.5 {tool} radii) from "
                f"the nearest wall, so the {tool} sits midway across the {width:.3f} m width of the bin. The position along "
                f"the length of the bin is not printed (see {dict(CARD_GROUPS)['choices']}).", text_page("2-59", 84))
    # motion: a start depth of 0 is this data set's assumption, not a printed value (Codex's fact check of 2026-11-28);
    # it is said under "choices", with the zero of penetration
    if r["start_depth_printed_in"] and r["start_depth_printed_in"] != "0":
        add("motion", "test", "Start depth", f"The {tool} starts {float(r['start_depth_printed_in']) * 25.4:.1f} mm "
                                             f"({r['start_depth_printed_in']} in) below the soil surface.", where)
    elif r["experiment_id"] in SURFACE_START:   # the report shows the surface start (SURFACE_START)
        add("motion", "test", "Start depth", f"The {tool} starts at the soil surface: {SURFACE_START[r['experiment_id']][2]}.",
            SURFACE_START[r["experiment_id"]][1])
    v = rate_mm_s(r)
    if v:
        rate_pat = re.escape(r["rate_printed"].split()[0]) + r"\s*(?:\"|in\.?)\s*/\s*min"   # 1"/min. or 1 in./min
        add("motion", "test", "Penetration rate", f"Constant, {v:.3f} mm/s (printed {r['rate_printed']}).",
            f"{printed_in(d, r, figs, rate_pat)}; {text_page('2-57', 82)}; {text_page('2-59', 84)}")
    if std_bin:
        add("motion", "test", "Stroke", f"The report's procedure pushes the {tool} 203 mm (8 in) into the bed, or until the "
                                        f"hydraulic supply reaches its capacity. The report does not print how far the {tool} "
                                        f"went in {lpt}.", text_page("2-59", 84))
    # environment: the tests ran in a laboratory on Earth, and the report's glossary gives g for Earth, 32.2 ft/s^2 (printed
    # 2-2, PDF 27; Codex's second review, 2026-11-20); which g does what is said as GRAVITY_SENTENCE says it, in the
    # wording of the fresh text
    add("environment", "test", "Acceleration of gravity",
        f"{G_REPORT:.5f} m/s², the exact conversion of the report's 32.2 ft/s². {lpt} was run in a laboratory on Earth."
        + (f" This data set converts unit weights to bulk densities with standard gravity, {G_STANDARD} m/s²; a simulation "
           f"of {lpt} uses the report's {G_REPORT:.5f} m/s². For a fixed bed mass, the report's gravity gives a bed weight "
           f"{(G_REPORT / G_STANDARD - 1) * 100:.3f} percent higher than standard gravity does."
           if r["unit_weight_printed_pcf"] else ""),
        text_page("2-2", 27, "the report's glossary, "))
    # measured (cold read T-G15: the "stroke wire" is the report's name for a resistance wire)
    add("measured", "test", "Load and penetration",
        f"The load on the {tool} was measured by the report's \"test load cell\" (not the load cells under the bin that weigh "
        "the soil). The penetration was measured by a resistance wire (the report's \"stroke wire\"). An x-y plotter drew "
        "the load against the penetration.", text_page("2-56", 81, "Sec. 2.6.1, "))
    if obs:
        pts = sorted(obs["rows"], key=lambda x: float(x["x_si"]))
        lo, hi = float(pts[0]["x_si"]) * 1000, float(pts[-1]["x_si"]) * 1000
        add("measured", "test", "Range of the points read",
            f"The points read off the curve run from {lo:.1f} mm to {hi:.1f} mm of penetration."
            + (f" At {hi:.1f} mm the curve meets the frame of the plot." if "frame" in pts[-1]["note"] else ""),
            fig_cite_short(d, obs["meta"].get("figure_id", "")))
    # left to the user: each input the report does not give for this test, with what it says around it
    if std_bin:
        # the report prints the full box as 13.78 cubic feet (printed 2-57, PDF 82), though its printed inside dimensions,
        # 18 by 36 by 36 inches, give 13.5 cubic feet (cold read T-G13, SG7); what to assume comes from the procedure
        # (printed 2-57, PDF 82): the soil is weighed at volume marks up to the "full box", whose weight gives the bed's
        # average unit weight (cold read of round 3: "fill depth: what to assume")
        add("choices", "choice", "Fill depth (depth of soil in the bin)",
            "Not printed. The procedure weighs the soil at six volume marks up to the full box and takes the average unit "
            "weight of the bed from the full box, which, in the reading of this data set, suggests a bed filled to the top, "
            "0.914 m deep. The report gives the volume of the full box as 0.390 m³ (13.78 cubic feet), whereas the printed "
            "dimensions of the box give 0.382 m³ (13.5 cubic feet).",
            text_page("2-57", 82, "Sec. 2.6.2, "), item="Fill depth, the depth of soil in the bin")
    if std_bin and state == "dense":
        add("choices", "choice", "Placement and compaction of the bed",
            f"Not printed for {lpt}. The report says that the dense beds of its load-penetration tests were generally made "
            "with a vibratory plate compactor, three passes per layer, layers about 76 mm (3 in) thick, giving relative "
            "densities of 0.85 to 0.95.", text_page("2-113", 138), item="How the bed was placed and compacted")
    if obs and float(pts[0]["x_si"]) > 0:
        x0 = f"{float(pts[0]['x_si']) * 1000:.1f} mm"
        add("choices", "choice", "Start depth and zero of penetration",
            (f"This data set assumes that the {tool} starts at the soil surface (start depth 0), but the report does not "
             f"establish where the {tool} first touched the soil. "
             if r["start_depth_printed_in"] == "0" and r["experiment_id"] not in SURFACE_START else "")
            + f"The plotted load leaves zero at {x0} of penetration; the report does not say whether the {tool} touched the "
            f"surface at {x0} or at 0 mm.", fig_cite_short(d, obs["meta"].get("figure_id", "")),
            item=f"Start depth and zero of penetration: where the {tool} first touched the soil (Step 6)", key="zero")
    if not r["dr_printed"]:
        # Round 4 (cold read of round 3, item T-F2): the candidate values with their sources and a bottom line; how the
        # limit curves of the chart were read is told on Simulate a test, step 5, not here.
        cites, est = [], []
        avg_fig = next((f for f in figs if re.search(r"Dr approx (\d\.\d+)", d["fig_by_id"][f]["states"])), None)
        avg = re.search(r"Dr approx (\d\.\d+)", d["fig_by_id"][avg_fig]["states"]).group(1) if avg_fig else None
        rec, dr = density_chart_dr(d, code, gamma) if gamma else (None, {})
        lims = sorted(dr[k] for k in ("lower", "upper") if dr.get(k) is not None)
        if dr.get("mean") is not None:
            est.append(f"{dr['mean']:.2f}, on the mean curve of the report's chart of unit weight against relative density "
                       "for this soil, read at the unit weight of this bed")
            if lims:
                est.append(f"{' and '.join(f'{x:.2f}' for x in lims)}, on "
                           + ("one of the two 95 percent confidence limits of the same chart (the other limit gives no "
                              "clear value)" if len(lims) == 1 else "the two 95 percent confidence limits of the same chart"))
            cites.append(fig_cite_short(d, d["observations"][rec]["meta"]["figure_id"]))
        if avg_fig:
            txts = [t for t in r["evidence"].split(";") if t.strip().startswith("text")
                    and avg in page_text(re.search(r"PDF (\d+)", t).group(1))]
            est.append(f"about {avg}, the report's average relative density for the tests of {fig_label(avg_fig)}, which "
                       f"include {lpt}")
            cites += [fig_cite_short(d, avg_fig)] + [text_page(*re.match(r"\s*text (\S+) \(PDF (\d+)\)", t).groups()) for t in txts]
        n_est = {1: "one estimate", 2: "two estimates", 3: "three estimates", 4: "four estimates"}.get(len(est), f"{len(est)} estimates")
        txt = "Not printed."
        if est:
            txt += f" {cap(n_est)}: " + "; ".join(f"({'abcd'[k]}) {e}" for k, e in enumerate(est)) + "."
        if m:
            txt += (f" The relative density of {m['relative_density']} in the soil table belongs to the nominal state of "
                    f"soil No. {m['soil_no']}, not to this bed.")
            cites.append(t23)
        if dr.get("mean") is not None and avg:
            lo_end = min(lims[0], dr["mean"]) if lims else dr["mean"]
            txt += (f" The card's baseline for a simulation: {dr['mean']:.2f}, bracketed from {lo_end:.2f} to "
                    f"{float(avg):.2f}. Step 5 of the [Simulate a test](../simulate/index.qmd#step-5) page explains the "
                    f"{n_est}.")
        add("choices", "choice", "Relative density of this bed", txt, "; ".join(cites),
            item="Relative density of the bed", key="relative-density")
    if m:
        add("choices", "choice", "Strength of the soil at the density of this bed",
            "Not given for this bed. The report plots friction angle against relative density.", fig_cite_short(d, "F2-23"),
            item="Strength of the soil at the density of the bed")
    # worded from the report's text and footnote (printed 2-47, PDF 72; COHESION_FINDING, which the other record pages
    # use), for the soils it concerns; "size effects" is glossed from printed 2-60, PDF 85
    if code in COHESION_SOILS:
        add("choices", "choice", "Cohesion",
            "Not a measured input. The report found that a cohesion of about 0.7 kPa (0.1 psi) is needed to explain some "
            "\"size effects\" in its load-penetration tests on the scoria and pumice soils; a size effect is a change of "
            "bearing strength with cylinder diameter. The apparent cohesion from the report's direct shear tests is about 50 "
            "times larger, and, put into Terzaghi's bearing capacity equation, that apparent cohesion predicts more bearing "
            "strength than the load-penetration tests showed.", text_page("2-47", 72), item="Cohesion of the soil")
    add("choices", "choice", f"Shape and surface of the {tool}",
        f"The end shape, length, material and surface finish of the {tool}, and the position of the {tool} along the length "
        "of the bin, are not printed.", "", item=f"Shape and surface of the {tool}")
    fr = (f"Friction between the soil and the {tool}, and between the soil and the bin walls"
          + (" (plywood, glass)" if std_bin else ""))
    add("choices", "choice", fr, "Not reported.", "", item=fr)
    # the row "other model parameters" (any parameter the report does not measure) is gone since round 4: it held nothing
    # specific to this test (cold read of round 3)
    return c


def card_tables(card):
    """The card as one table per group, under a level-3 heading named for the group (CARD_GROUPS), as the fresh page
    text of 2026-11-28 lays it out. The table of the group "choices" has no Mark column (its heading gives the mark) and
    names its count. An empty group is shown with a row *not given*, never dropped. A row without a citation says "no
    source", so an empty cell cannot read as a citation lost."""
    out = []
    for g, label in CARD_GROUPS:
        items = card[g]
        if g == "choices":
            n = len(items)
            out += [f"### {label} ({n} {agree(n, 'input', 'inputs')})", "",
                    f"The report does not give the following {n} {agree(n, 'input', 'inputs')}. Each row says what the "
                    "report does say about the input.", ""]
            rows = [[e["input"], e["entry"], e["where"] or "no source"] for e in items] or [["*not given*", "", ""]]
            out += [table(["Input", "What the report says", "Source"], rows, widths=(22, 52, 26)), ""]
        else:
            out += [f"### {label}", ""]
            rows = ([[e["input"], e["entry"], KIND_TAG[e["kind"]], e["where"] or "no source"] for e in items]
                    or [["*not given*", "", "", ""]])
            out += [table(["Input", "Entry", "Mark", "Source"], rows, widths=(18, 46, 10, 26)), ""]
    return out


def lpt_title(d, r):
    dia, dia_in = inches_mm(r["penetrator_printed"])
    tool = r["penetrator_printed"].split()[-1] if r["penetrator_printed"] else "tool"
    state = state_of_row(d, r)[1].split(" (")[0]
    num = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
    soil = f"{state} {SOIL_SHORT.get(r['soil_family'], 'soil')} ({r['soil_family']})"
    return f"Load-penetration test (LPT) {num}: {dia_in.replace(' in', '-inch')} ({dia:.0f} mm) {tool} pushed into {soil}"


def record_link(s):
    if s["test_label_printed"].startswith("LPT"):
        return f"[{term('LPT')} {re.sub(r'^LPT No. ?', '', s['test_label_printed'])}]({s['experiment_id']}.qmd)"
    return f"[{s['experiment_id']}]({s['experiment_id']}.qmd)"


def repeat_records(d, r):
    """The records that are the nearest the report comes to a repeat of record `r` (the rule of nearest_repeats, which
    explains it): the LPT 23 page's paragraph, the LPT 24 page's table and Simulate a test's table of the pair all come
    from this one rule, so the three cannot name different tests."""
    same = ("test_type", "state_printed", "penetrator_printed", "rate_printed")
    return [s for s in d["experiments"]
            if s["experiment_id"] != r["experiment_id"] and s["kind"] == r["kind"] == "single" and r["test_type"] == "lpt"
            and all(r.get(k) and s.get(k) == r.get(k) for k in same)]


def nearest_repeats(d, r, num):
    """The paragraphs that name the nearest the report comes to a repeat of test `num`: another `single` record of the
    same test type with the same printed soil state, tool and penetration rate (data/experiments/index.csv). Found from
    the index's printed values, not typed. Until 2026-11-28 the LPT 24 page said "none is a repeat of test 24": LPT 23
    was run in the same printed state, with the same tool and at the same rate, and D-056 builds the paper on that pair
    as repeated tests (cold read 5, finding 2; checked by Claude against the index). The LPT 24 page (the card) and the
    LPT 23 page (page_experiment) use this one rule, so the pair is named on both pages (cold read 5, reciprocal of
    finding 2). The rule is used for load-penetration tests only: the footpad impact runs b68-imp-4, -15 and -16 share
    the four printed fields but differ in the moving mass (M1 = 31, 41 and 51 lb, column `loading`), so they are not
    repeats of one another."""
    out = []
    for s in repeat_records(d, r):
        def uw(x):
            return (f"{x['unit_weight_printed_pcf']} pcf "
                    f"({to_si(float(x['unit_weight_printed_pcf']), 'pcf', 'N_m3'):.0f} N/m³)"
                    if x["unit_weight_printed_pcf"] else "not printed")
        # which test the report prints a bin size for (the cold reader of the revision could not tell "does not print
        # for both tests" from "prints for neither")
        # one sentence per case, so that no wording implies a shared bin (Codex's closing check)
        rb, sb = esc(r["bin_printed_in"]), esc(s["bin_printed_in"])
        bins = (f"Both bins are {rb} in." if rb and rb == sb else
                f"The report gives the bin of test {num} as {rb} in and does not give the bin size of the other test."
                if rb and not sb else
                f"The report gives the bin of the other test as {sb} in and does not give the bin size of test {num}."
                if sb and not rb else
                "The report gives the bin size of neither test." if not rb else
                f"The bins differ: {rb} in for test {num}, {sb} in for the other test.")
        out.append(grp(f"{record_link(s)} was run in the same printed soil state ({esc(r['state_printed'])}), "
                       f"with the same tool ({esc(r['penetrator_printed'])}) and at the same penetration rate "
                       f"({esc(r['rate_printed'])}) as test {num}. {bins} The unit weight of its bed is "
                       f"{uw(s)}, against {uw(r)} for test {num}. It is the nearest the report comes to a "
                       f"repeat of test {num}: the difference between the two curves shows how much two tests "
                       "under the same nominal conditions can differ."))
    return out


def related_records(d, r):
    """(dependencies that must stay together, neighbors that are useful comparisons, the figures of the record)."""
    i = r["experiment_id"]
    figs = [t for t in fig_ids(r) if t in d["fig_by_id"] or t in d["fig2_by_id"]]
    by_id = {s["experiment_id"]: s for s in d["experiments"]}
    deps = []
    if len(figs) > 1:
        times = {2: "twice", 3: "three times"}.get(len(figs), f"{len(figs)} times")
        deps.append(f"The report shows this test {times}, in {' and in '.join(fig_label(f) for f in figs)}: the same physical "
                    "test, held in this data set as one record.")
    for t in (r.get("relation_target") or "").split(";"):
        if t.strip() in by_id:
            deps.append(f"This record is {r['relation'].replace('-', ' ')} {record_link(by_id[t.strip()])}.")
    for s in d["experiments"]:
        if i in (s.get("relation_target") or "").split(";"):
            deps.append(f"{record_link(s)} is {s['relation'].replace('-', ' ')} this record.")
    neighbors = []
    for f in figs:
        others = [s for s in d["experiments"] if s["experiment_id"] != i and f in fig_ids(s)]
        if others:
            # the figure's title is given once, under Source pages (cold read of round 3)
            neighbors.append(f"In {fig_label(f)}: {', '.join(record_link(s) for s in others)}.")
    return deps, neighbors, figs


def lpt_name(s):
    """'LPT 23' for a load-penetration record ('LPT No. 23' as printed), else the record id."""
    return (f"LPT {re.sub(r'^LPT No. ?', '', s['test_label_printed'])}" if s["test_label_printed"].startswith("LPT")
            else s["experiment_id"])


def page_experiment_card(d, r):
    """The record page of the pilot, built around the virtual experiment card (plan v3, A3). Since 2026-11-28 the page
    carries the fresh text Dan chose (written by a fresh writer from a checked fact sheet), sentence for sentence; every number and citation is still computed
    from data/ and the corpus, as before. Only LPT 24 (PILOT_RECORD) uses this generator, so some sentences describe
    that test's curve (one first peak, one disputed trough) and are written for it, with guards where a number could
    be missing."""
    i = r["experiment_id"]
    obs = d["observations"].get(i)
    card = card_lpt(d, r)
    b = []
    dia, dia_in = inches_mm(r["penetrator_printed"])
    v = rate_mm_s(r)
    state = state_of_row(d, r)[1].split(" (")[0]
    tool = r["penetrator_printed"].split()[-1] if r["penetrator_printed"] else "tool"   # as lpt_title and card_lpt name it
    num = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
    lpt = f"LPT {num}"
    code = r["soil_family"]
    soil = SOIL_SHORT.get(code, code)
    # the fresh text defines red scoria as "crushed red volcanic scoria"; SOIL_NAMES words the same soil for the tables
    soil_def = {"RS": "crushed red volcanic scoria, narrowly graded"}.get(code, SOIL_NAMES.get(code, code))
    src_fig = obs["meta"].get("figure_id", "") if obs else ""
    sf = d["fig_by_id"].get(src_fig)
    src_cite = f"p. {sf['printed_page']} (PDF {sf['pdf_page']})" if sf else ""
    deps, neighbors, figs = related_records(d, r)
    b.append(f"In load-penetration test {num}, a {tool} {dia:.1f} mm ({dia_in}) in diameter was pushed"
             + (f" at a constant {v:.3f} mm/s (printed as {r['rate_printed']})" if v else "")
             + f" into a bed of {state} {soil}, and the load on the {tool} was recorded against the penetration of the "
             f"{tool} into the bed. {soil[0].upper() + soil[1:]} (abbreviated {term(code)} in the report) is {soil_def}.")
    b.append("")
    b.append("The test comes from the report \"Lunar Module (LM) Soil Mechanics Study\", NASA report AM-68-1, Volumes I and "
             "II, written by the Bendix Corporation in 1968 for the Apollo Lunar Module. The record id of "
             f"{lpt} in the data set behind this website is `{i}`.")
    b.append("")
    b.append(f"A virtual experiment is a simulation of a physical test. {lpt} is the worked example of this website: the "
             f"test chosen to show how the data are meant to be used with a simulator. The web page of {lpt} is the only "
             "test page with a virtual experiment card, a table of the inputs of a simulation of the test on which the report "
             "gives or says something. The "
             f"[Simulate a test](../simulate/index.qmd) page explains, step by step, how to set up a simulation of {lpt} "
             "and how to compare the simulation with the measured curve.")
    b.append("")
    route = []
    if obs:
        route.append(btn("Download the data points (CSV)", f"../files/data/experiments/{i}/observations.csv", primary=True))
        route.append(btn("Download series.json", f"../files/data/experiments/{i}/series.json"))
    route.append(btn("Virtual experiment card", "#virtual-experiment-card"))
    route.append(btn("Simulate a test", "../simulate/index.qmd"))
    b.append(" ".join(route))
    b.append("")
    # the note on trust and completeness keeps the callout it had (docs/MAINTAINING.md, website rule 7); its counts are
    # in the table under "The data points"
    b.append('::: {.callout-note appearance="simple"}')
    if obs:
        rows = obs["rows"]
        # rows, not points: two rows can be the two AI readings of one point (Codex's review of the 1.0.1 candidate)
        b.append(f"The file `observations.csv` holds {len(rows)} rows of {lpt}, one point read off the curve per row "
                 "([The data points](#the-data-points) counts the distinct points). The file `series.json` gives the "
                 "units, the conversion factors and the reading method of those rows. The data points were read off "
                 "the report's figure by two AI systems, Claude and Codex, each working without seeing the other's result; "
                 "human reviewers checked a sample of the points on the scanned figure ([The data points](#the-data-points) "
                 "gives the counts).")
    else:
        b.append("**Data available:** none yet. The data points of this test have not yet been read off the report's figure.")
    b.append(":::")
    b.append("")
    b.append("Citations to the report on this web page give the printed page number, then the page number in the PDF file "
             f"of the report, as in \"{src_cite or 'p. 2-77 (PDF 102)'}\". A citation refers to Volume I of the report "
             "unless \"Vol. II\" is named. Each citation is a link that opens an image of the cited page of the report.")
    b.append("")
    if obs:
        rows = obs["rows"]
        n = len(rows)
        meta = obs["meta"]
        pts = sorted(rows, key=lambda x: float(x["x_si"]))
        lo, hi = float(pts[0]["x_si"]) * 1000, float(pts[-1]["x_si"]) * 1000
        frame = "frame" in pts[-1]["note"]
        trough = [x for _, x in disputed_trough(rows)]   # one rule with the provenance page (cold read 5, finding 3)
        near = f"{statistics.mean(float(x['x_si']) for x in trough) * 1000:.0f} mm" if trough else ""
        tw = {2: "two", 3: "three"}.get(len(trough), str(len(trough)))
        by_id = {s["experiment_id"]: s for s in d["experiments"]}
        gray = sorted((lpt_name(by_id[k]) for k in plot_companions(d, i) if k in by_id),
                      key=lambda s: [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", s)])
        b.append("## The measured curve {#measured-data}")
        b.append("")
        # The fresh text's paragraph on the plot is the plot's caption (the generator keeps a caption on every plot, and
        # the draft placed this paragraph right under the plot); its numbered legend and the click sentence follow it.
        n_gray = {1: "test", 2: "two tests", 3: "three tests", 4: "four tests"}.get(len(gray), f"{len(gray)} tests")
        cap = (f"The plot shows the load on the {tool} against the penetration of the {tool}, in SI units. The red curve is "
               f"{lpt}."
               + (f" The gray curves are the other {n_gray} plotted in the same report figure, {fig_label(src_fig)}: "
                  f"{', '.join(gray[:-1])} and {gray[-1]}." if len(gray) > 1 else
                  f" The gray curve is the other test plotted in the same report figure, {fig_label(src_fig)}: {gray[0]}."
                  if gray else ""))
        b.append(f'![{cap}](../{IMG_PLOTS}/{i}.png){{.lightbox fig-alt="Plot of load against penetration for load-penetration '
                 f'test {num} and the other tests of {fig_label(src_fig)}"}}')
        b.append("")
        # how tools/figures/plot_observations.py draws the rows (marker_legend says the same for the other record pages):
        # error bars from x_bound_si and y_bound_si, a line through `trace` rows, dots for `feature` rows, filled when the
        # status is `agreed`, `audited` or `confirmed`
        legend = [f"**Error bars on the red curve** show the reading bound of each point: how precisely the point could be "
                  "read off the printed figure (defined under [The data points](#the-data-points)).",
                  "**Lines** join the points read along each drawn curve.",
                  "**Dots** mark the first point, the peaks, the troughs and the last point of each curve. A dot is filled "
                  "where the two AI readings of the point agreed or where two human reviewers confirmed the point on the "
                  "scanned figure. A dot is hollow otherwise."]
        if len(trough) > 1:
            legend.append(f"**The {tw} hollow dots near {near} penetration** on the red curve are {tw} readings of one "
                          f"trough of the {lpt} curve. The two AI readings put this trough at different positions, and which "
                          "position to keep is not settled.")
        b += [f"{k + 1}. {x}" for k, x in enumerate(legend)]
        b.append("")
        b.append("Clicking the plot enlarges it.")
        b.append("")
        # the size of the result in words (cold read of round 3, item T-F3): the first peak (a `feature` row whose note
        # starts "peak") and the last point read
        peak = next((x for x in rows if x["point_kind"] == "feature" and x["note"].startswith("peak")), None)
        last = pts[-1]
        b.append(f"On the {lpt} curve, the plotted load leaves zero at a penetration of {lo:.1f} mm, where the points read "
                 f"begin. The load on the {tool} "
                 + (f"rises to a first peak of {float(peak['y_si']):,.0f} N at a penetration of {float(peak['x_si']) * 1000:.1f} mm, "
                    if peak else "")
                 + (f"passes the trough near {near}, " if trough else "")
                 + f"and reaches {float(last['y_si']):,.0f} N at {hi:.1f} mm, the last point read."
                 + (f" At {hi:.1f} mm the plotted curve meets the frame of the plot, so the test went further than the figure "
                    "shows." if frame else ""))
        b.append("")
        b.append("## The data points {#the-data-points}")
        b.append("")
        letter = curve_letter(d, src_fig, r)
        b.append(f"For {lpt}, each row of the data file `observations.csv` is one point read off the plotted curve of {lpt} "
                 f"in {fig_label(src_fig)} of the report, {page_link(sf['pdf_page'], src_cite)}."
                 + (f" In the legend of {fig_label(src_fig)}, the curve of test {num} is labeled \"{letter}\"." if letter else "")
                 + f" The file has {n} rows.")
        b.append("")
        b.append(f"Two AI systems, Claude and Codex, read the points off {fig_label(src_fig)}, each without seeing the other's "
                 "result. Human reviewers then checked a sample of the rows on the scanned figure. The table below counts the "
                 "rows of `observations.csv` at each stage.")
        b.append("")
        ag = reading_statuses(rows)["agreed"]
        n_aud, n_samp = audit_counts(rows)
        b.append(table(["Stage", "Rows of `observations.csv`"], [
            ["Rows in the file", str(n)],
            ["Rows on which the two AI readings matched", f"{ag} of the {n} rows"],
            ["Rows checked by human reviewers on the scanned figure", f"{n_samp} of the {n} rows"],
            ["Rows confirmed by two human reviewers", f"{n_aud} of those {n_samp} rows"]]))
        b.append("")
        b.append(f"Each row has a status that records these checks. The [Glossary page](../glossary/index.qmd#status-words) "
                 f"defines the status words, and the [provenance page](../review/{i}.qmd) of record `{i}`, a separate page on "
                 f"how the record was made, counts the rows of {lpt} by status. The "
                 f"[Figures page](../figures/index.qmd#check-{re.sub(r'[^a-z0-9]+', '-', src_fig.lower())}) draws both AI "
                 f"readings over the scanned {fig_label(src_fig)}.")
        b.append("")
        if len(trough) > 1:
            b.append(f"{tw.capitalize()} of the {n} rows, near {near} penetration, stand for one point: the trough of the "
                     f"curve whose position the two AI readings disagree on. {'Both' if len(trough) == 2 else 'All'} rows are "
                     f"in the file, so the {n} rows describe {n - len(trough) + 1} distinct points of the curve. Which of the "
                     f"{tw} rows to keep is not settled.")
            b.append("")
        b.append("### Main columns of observations.csv")
        b.append("")
        b.append("The table below lists the main columns of `observations.csv`; the "
                 "[Download page](../downloads/index.qmd#files-of-each-record) describes the other columns, including the "
                 "status of each row.")
        b.append("")
        pm = meta.get("panels", {}).get("1", {})
        short_unit = {"inch": "in"}   # the plot's units as the column Unit writes them
        xu, yu = (short_unit.get(pm.get(k, ""), pm.get(k, "")) for k in ("x_unit_native", "y_unit_native"))
        b.append(table(["Column", "Content", "Unit"], [
            ["`x_si`", f"penetration of the {tool} into the bed", "m"],
            ["`y_si`", f"load on the {tool}", "N"],
            ["`x_native`", f"penetration of the {tool}, in the units of the plot", xu],
            ["`y_native`", f"load on the {tool}, in the units of the plot", yu],
            ["`x_bound_si`", "reading bound of the penetration", "m"],
            ["`y_bound_si`", "reading bound of the load", "N"],
            ["`point_kind`", "`trace` or `feature` (see below)", "none"]]))
        b.append("")
        bx = statistics.median(float(x["x_bound_si"]) for x in rows)
        by = statistics.median(float(x["y_bound_si"]) for x in rows)
        b.append("A reading bound is a plus-or-minus half-width that says how precisely the point could be read off the "
                 f"printed figure. A reading bound is not the scatter of the test. For the points of {lpt}, the median "
                 f"reading bound is {bx * 1000:.2f} mm in penetration and {by:.0f} N in load.")
        b.append("")
        b.append("The column `point_kind` says what kind of point a row is:")
        b.append("")
        kinds = Counter(x["point_kind"] for x in rows)
        kind_words = OrderedDict([("trace", "a sample taken along the drawn curve"),
                                  ("feature", "a marked point of the curve, namely the first point, a peak, a trough or the "
                                              "last point")])
        items = [f"`{k}` ({kinds[k]} of the {n} rows): {w}." for k, w in kind_words.items() if kinds[k]]
        items += [f"`{k}` ({c} of the {n} rows)." for k, c in sorted(kinds.items()) if k not in kind_words]
        b += [f"{k + 1}. {x}" for k, x in enumerate(items)]
        b.append("")
        b.append("A second file, `series.json`, gives the units, the conversion factors and the reading method.")
        b.append("")
    b.append("## Virtual experiment card {#virtual-experiment-card}")
    b.append("")
    # not "every input": a static stiffness is one more choice, which Simulate a test, step 3, names (Codex's recheck)
    b.append(f"The virtual experiment card lists the inputs of a simulation of {lpt} on which the report gives or says "
             "something, one input per row, with the source of each entry in the report; [Simulate a test]"
             "(../simulate/index.qmd#step-3) names one more input to choose, a static stiffness of the soil. Each row "
             "carries one of three marks:")
    b.append("")
    b.append(f"1. {KIND_TAG['test']}: the report gives the entry for this test, for its apparatus, or for the procedure of "
             "all its load-penetration tests.")
    b.append(f"2. {KIND_TAG['ref']}: the entry is a property of the soil in general, from the report's soil table or text, "
             "not a property of this particular bed.")
    b.append(f"3. {KIND_TAG['choice']}: the report does not give the input. The row says what the report does say about the "
             "input.")
    b.append("")
    b.append(f"An entry marked reported may have been converted to SI by this data set, or read off the report's figure of "
             f"{lpt}; the row says so where that is the case.")
    b.append("")
    b += card_tables(card)
    b.append("## Source pages")
    b.append("")
    vfigs = [f for f in figs if f in d["fig_by_id"]]
    b.append(f"The report shows {lpt} in {({1: 'one figure', 2: 'two figures', 3: 'three figures'}).get(len(vfigs), f'{len(vfigs)} figures')}:")
    b.append("")
    for k, f in enumerate(vfigs):
        fr = d["fig_by_id"][f]
        b.append(f"{k + 1}. {fig_label(f)}, \"{esc(fr['title_as_printed'])}\", Vol. I, printed page {fr['printed_page']}, PDF "
                 f"page {fr['pdf_page']}." + (f" The data points of {lpt} were read off {fig_label(f)}." if f == src_fig else ""))
    b.append("")
    b.append(f"The images below show {'both report pages' if len(vfigs) == 2 else 'the report pages'}. Clicking an image "
             "enlarges it.")
    b.append("")
    b.append("::: {layout-ncol=2}")
    for f in vfigs:
        b.append(thumb(d, d["fig_by_id"][f]["pdf_page"]))
        b.append("")
    b.append(":::")
    b.append("")
    others = OrderedDict((f, [s for s in d["experiments"] if s["experiment_id"] != i and f in fig_ids(s)]) for f in figs)
    others = OrderedDict((f, v) for f, v in others.items() if v)
    reps = repeat_records(d, r)
    if deps or others:
        b.append("## Related tests")
        b.append("")
        b.append("When some tests are used to tune a model and others to check the model, no test may be counted in both "
                 f"groups. The notes below say which tests in the report are the same physical test as {lpt} and which are "
                 "not.")
        b.append("")
        if len(figs) > 1:
            # the report's two figures of one test, held as one record (related_records says the same for its list)
            b.append(f"{' and '.join(fig_label(f) for f in figs)} {'both' if len(figs) == 2 else 'all'} show the same "
                     f"physical test {num}. This data set holds {lpt} as one record.")
            b.append("")
        rel = [x for x in deps if not x.startswith("The report shows this test")]   # the relations of index.csv, if any
        if rel:
            b += [" ".join(rel), ""]
        if others:
            n_other = len({s["experiment_id"] for v in others.values() for s in v})
            b.append(f"The same {'two figures plot' if len(others) == 2 else 'figures plot'} other tests. Each of those "
                     f"tests was run on its own soil bed, and none of them is test {num} printed again.")
            b.append("")
            b.append(table(["Figure", "Other tests plotted in the figure"],
                           [[fig_label(f), ", ".join(record_link(s) for s in v)] for f, v in others.items()]))
            b.append("")
            # Until 2026-11-28 this said "none is a repeat of test N", true only in the sense "none is test N printed
            # again": LPT 23 was run in the same printed state, with the same tool and at the same rate as LPT 24, and
            # D-056 builds the paper on that pair as repeated tests (cold read 5, finding 2). The pair comes from
            # repeat_records, found from the index's printed values, not typed.
            b.append(f"Most of these {n_other} tests differ from {lpt} in penetration rate, bed density or bin size.")
            b.append("")
        for s in reps:
            o = lpt_name(s)
            b.append(f"{record_link(s)} is the nearest the report comes to a "
                     f"repeat of {lpt}. The table below compares the two tests.")
            b.append("")
            b.append(table(["Condition", lpt, o], pair_rows(d, r, s, printed_as="")))
            b.append("")
            b.append(f"The difference between the curve of {o} and the curve of {lpt} shows how much two tests run in the same "
                     "printed soil state, with the same tool and at the same penetration rate, can differ.")
            b.append("")
    b.append("## How to cite")
    b.append("")
    b.append(f"A citation of {lpt} names three things:")
    b.append("")
    b.append("1. the version of the data set ([How to cite](../about/index.qmd#how-to-cite) on the About page gives the "
             "reference);")
    b.append(f"2. the record id, `{i}`;")
    if sf:
        letter = curve_letter(d, src_fig, r)
        b.append(f"3. the source in the report: AM-68-1 Vol. I, {fig_label(src_fig)}"
                 + (f", curve {letter}" if letter else "")
                 + f", printed page {sf['printed_page']}, PDF page {sf['pdf_page']}.")
    else:
        b.append("3. the source in the report: " + "; ".join(fig_cite(d, f) for f in figs) + ".")
    yaml = OrderedDict([("subtitle", f"Called {r['test_label_printed']} in the 1968 report; record id {i} in this data set"),
                        ("record", i), ("kind", r["kind"]),
                        ("test-type", TYPE_NAME.get(r["test_type"], r["test_type"])), ("family", r["soil_family"]),
                        ("state", state_of_row(d, r)[1]), ("printed-label", r["test_label_printed"]), ("evidence", r["evidence"]),
                        ("setup", SETUP_WORDS.get(r["setup_status"], r["setup_status"])),
                        ("record-status", r["status"]), ("priority", r["priority"]), ("mcc", r["mcc_relevant"])])
    return page(lpt_title(d, r), "\n".join(b), ["data/experiments/index.csv", "data/materials/materials.csv", "corpus/1968/figures.csv",
                                                "corpus/1968/pages/", "data/experiments/<id>/observations.csv"], extra_yaml=yaml, reader=True)


def pair_rows(d, r, s, printed_as):
    """The rows of the table that compares a test `r` with its nearest repeat `s` (repeat_records), in the column order
    (r, s): printed soil state, tool, penetration rate, bin in plan, unit weight of the bed, from the index's printed
    values. `printed_as` is "" for the wording of the LPT 24 page ("(1 in/min)") and "printed as " for the wording of
    Simulate a test ("(printed as 1 in/min)"); the two fresh texts word the same facts differently."""
    def tool_of(x):
        dia, dia_in = inches_mm(x["penetrator_printed"])
        t = x["penetrator_printed"].split()[-1] if x["penetrator_printed"] else "tool"
        return f"{t} {dia:.1f} mm ({dia_in}) in diameter" if dia else esc(x["penetrator_printed"])

    def rate_of(x):
        v = rate_mm_s(x)
        return f"{v:.3f} mm/s ({printed_as}{x['rate_printed']})" if v else esc(x["rate_printed"]) or "not given in the report"

    def uw_of(x):
        if not x["unit_weight_printed_pcf"]:
            return "not given in the report"
        g = to_si(float(x["unit_weight_printed_pcf"]), "pcf", "N_m3")
        return (f"{g / 1000:.2f} kN/m³ (printed as {x['unit_weight_printed_pcf']} pcf)" if printed_as else
                f"{g:,.0f} N/m³ ({x['unit_weight_printed_pcf']} pcf)")

    def bin_of(x):
        if not x["bin_printed_in"]:
            # which figure gives the other test's bin: Fig. 2-44 is the report's figure of bin sizes (AM-68-1 Vol. I,
            # printed 2-79, PDF 104); the LPT 24 page says that the test without a printed bin is not in it
            bin_figs = [f for f in fig_ids(r) if f in d["fig_by_id"] and re.search(r"[Bb]ins? of", d["fig_by_id"][f]["title_as_printed"])]
            return ("not given in the report"
                    + (f"; {lpt_name(x)} is not plotted in {fig_label(bin_figs[0])}" if not printed_as and bin_figs
                       and bin_figs[0] not in fig_ids(x) else ""))
        wl = nums(x["bin_printed_in"])
        plan = " by ".join(f"{w * 0.0254:.3f} m" for w in wl)
        if printed_as:
            return f"{plan} in plan (printed as {x['bin_printed_in']} inches)"
        figs = [t for t in fig_ids(x) if t in d["fig_by_id"]]
        pat = r"\s*(?:inch|in\.?|\")?\s*by\s*".join(f"{w:g}" for w in wl)
        # the figures that print the bin, by the card's rule (printed_in), named without their page citations
        given = re.findall(r"Fig\. [\w-]+", re.sub(r"\]\([^)]*\)", "]", printed_in(d, x, figs, pat)))
        return f"{plan} ({x['bin_printed_in']} in)" + (f", given in {' and '.join(given)}" if given else "")

    return [["Soil state, as printed", esc(r["state_printed"]), esc(s["state_printed"])],
            ["Tool", tool_of(r), tool_of(s)],
            ["Penetration rate", rate_of(r), rate_of(s)],
            *([] if printed_as else [["Soil bin, in plan", bin_of(r), bin_of(s)]]),
            ["Unit weight of the bed", uw_of(r), uw_of(s)],
            *([["Bin", bin_of(r), bin_of(s)]] if printed_as else [])]


def page_simulate(d):
    """Simulate a test. Since 2026-11-28 the page carries the fresh text Dan chose (written by a fresh writer from a
    checked fact sheet), sentence for sentence, with every number and
    citation computed as before. Wording rules kept from the earlier rounds: "bulk density" is mass per volume (kg/m³) and
    "unit weight" weight per volume (kN/m³, pcf), the bare word "density" is used for neither; "load" is the force on the
    cylinder along the push; "web page" is a page of this website and a page of the 1968 report is "printed page N" or
    "PDF page N"; "data set" is the whole collection, "record" one entry of it, "test" only a physical test that was run.
    The step headings carry the ids step-1 to step-6, which the card on the LPT 24 page links to (step 5)."""
    r = next(x for x in d["experiments"] if x["experiment_id"] == PILOT_RECORD)
    m = d["mat_by_no"].get(r["soil_no"])
    card = card_lpt(d, r)
    obs = d["observations"].get(PILOT_RECORD)
    dia, dia_in = inches_mm(r["penetrator_printed"])
    v = rate_mm_s(r)
    kg = to_si(float(r["unit_weight_printed_pcf"]), "pcf", "kg_m3")
    gamma = to_si(float(r["unit_weight_printed_pcf"]), "pcf", "N_m3")
    label = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
    lpt = f"LPT {label}"
    rec = f"../experiments/{PILOT_RECORD}.qmd"
    csv_href = f"../files/data/experiments/{PILOT_RECORD}/observations.csv"   # the path the record page's button uses
    figs = [t for t in fig_ids(r) if t in d["fig_by_id"]]
    soil = SOIL_SHORT.get(r["soil_family"], r["soil_family"])   # the plain name, for uses after the code is defined
    src = obs["meta"].get("figure_id", "") if obs else ""   # the figure the data points were read off
    letter = curve_letter(d, src, r)   # the letter of the test's curve in that figure's legend ("C" in Fig. 2-42)
    curve = f"curve {letter} of {fig_label(src)}" if letter else fig_label(src)
    words = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten"}
    chart_rec = DENSITY_CHART.get(r["soil_family"])

    def cite(fid):
        """A figure or table cited in the page's form, linked to the page image ("AM-68-1 Vol. I, Table 2-3, printed page
        2-16, PDF page 41")."""
        f, vol = (d["fig_by_id"].get(fid), 1) if fid in d["fig_by_id"] else (d["fig2_by_id"].get(fid), 2)
        return page_link(f["pdf_page"], f"AM-68-1 Vol. {'I' * vol}, {fig_label(fid)}, printed page {f['printed_page']}, PDF "
                                        f"page {f['pdf_page']}", vol=vol, nowrap=False) if f else fid

    def text_cite(printed, pdf, what=""):
        """A Volume I text page cited in the page's form, linked to the page image."""
        return page_link(pdf, f"AM-68-1 Vol. I, {what}printed page {printed}, PDF page {pdf}", nowrap=False)

    b = ["This page shows how to set up a virtual experiment of a test in this data set, and how to compare the virtual "
         "experiment with the measurement. A virtual experiment is a simulation of a physical test. The steps on this page "
         "do not depend on which simulator is used.", "",
         f"The steps are worked through on one test: load-penetration test {label} ({term('LPT')} {label}). In a "
         "load-penetration test, a tool is pushed into a soil bed, and the load on the tool is recorded against the depth "
         f"of the tool's lower end. {lpt} comes from the report \"Lunar Module (LM) Soil Mechanics Study\", NASA report "
         "AM-68-1, Volumes I and II, written by the Bendix Corporation in 1968 for the Apollo Lunar Module.", "",
         # Only the pilot record has a card: generate() calls page_experiment_card() for PILOT_RECORD and page_experiment()
         # (with its "Reproduce this test" table) for every other record. Revise this paragraph when the card is rolled
         # out to the other records.
         f"{lpt} is the only test whose web page carries a virtual experiment card. The virtual experiment card is a table "
         "of the inputs of a simulation of the test on which the report gives or says something (step 3 names one more, a "
         "static stiffness). For any other test, the table \"Reproduce this test\" on the "
         "test's web page takes the place of the virtual experiment card, and the other steps on this page apply in the "
         "same way.", "",
         " ".join([btn(f"Web page of test {label}", rec, primary=True),
                   btn(f"Measured points of test {label} (CSV)", csv_href)]), "",
         "A citation of the report on this page, such as \"AM-68-1 Vol. I, printed page 2-74, PDF page 99\", gives three "
         "things: the volume of the report, the page number printed on the report's page, and the number of that page in "
         "the PDF file of the volume. Each citation links to an image of the cited page.", "",
         "On this page, \"load\" always means the axial force that the soil exerts on the cylinder, which resists the "
         "push; it is plotted as a positive number.", ""]
    b.append("## Step 1: Choose a test {#step-1}")
    b.append("[]{#choose-a-test}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    b.append("The [Find a test](../experiments/index.qmd) page lists every record of the data set. A record is one entry of "
             f"the data set, with its own web page and its own record id. The record id of {lpt} is `{PILOT_RECORD}`. Not "
             f"every record is a single test: record `{chart_rec}`, used in Step 5, holds points read off a chart.")
    b.append("")
    b.append(f"In {lpt}, a {r['penetrator_printed'].split()[-1]} {dia:.1f} mm ({dia_in}) in diameter was pushed at {v:.3f} mm/s "
             f"(printed as {r['rate_printed']}) into a prepared bed of {soil} in a dense state. "
             # correction to the fresh text (port brief, 2026-11-28): the fact sheet says only "crushed volcanic scoria",
             # so the rock is not called porous
             f"{soil[0].upper() + soil[1:]} ({term(r['soil_family'])}) is crushed red volcanic scoria, a crushed volcanic "
             "rock, narrowly graded. The load was recorded against the penetration, that is, the depth of the cylinder's "
             "lower end below the original soil surface.")
    b.append("")
    pct = (G_REPORT / G_STANDARD - 1) * 100   # GRAVITY_SENTENCE's number, in the wording of the fresh text
    b.append(f"The bed of {lpt} had a unit weight (weight per volume) of {gamma / 1000:.2f} kN/m³ (printed as "
             f"{r['unit_weight_printed_pcf']} pcf, pounds-force per cubic foot). The data set converts unit weights to bulk "
             f"densities (mass per volume) with standard gravity, {G_STANDARD} m/s², which gives the bed of {lpt} a bulk "
             f"density of {kg:.0f} kg/m³. A simulation of {lpt} uses that bulk density, {kg:.0f} kg/m³, together with the "
             f"report's gravitational acceleration, {G_REPORT:.5f} m/s² (printed as 32.2 ft/s²; "
             f"{text_cite('2-2', 27, 'glossary, ')}). With the report's gravitational acceleration, a bed of fixed mass "
             f"weighs {pct:.3f} percent more than with standard gravity.")
    b.append("")
    if len(figs) > 1 and src in figs:
        other = " and ".join(fig_label(f) for f in figs if f != src)
        b.append(f"The report plots {lpt} {({2: 'twice'}).get(len(figs), words.get(len(figs), len(figs)) + ' times')}: "
                 f"as {curve}, a figure that compares penetration rates, and in {other}, a figure that compares bin sizes.")
        b.append("")
    b.append("## Step 2: Read the virtual experiment card {#step-2}")
    b.append("[]{#read-its-virtual-experiment-card}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    b.append(f"The [web page of {lpt}]({rec}) carries the virtual experiment card, the table of what a simulation of {lpt} "
             "needs. Each entry of the card has one of three marks.")
    b.append("")
    b.append(table(["Mark on a card entry", "What the mark means"], [
        [KIND_TAG["test"], f"The report gives the entry for {lpt}, for its apparatus or for its procedure."],
        [KIND_TAG["ref"], f"The entry is a property of the soil in general, not of the bed of {lpt}."],
        [KIND_TAG["choice"], "The report gives no usable value for the entry; the card says what the report does state. The "
                             "person who sets up the simulation chooses a value and brackets it between a plausible low "
                             "value and a plausible high value (Step 5)."]]))
    b.append("")
    b.append("## Step 3: Set the soil properties {#step-3}")
    b.append("[]{#gather-the-soil-properties}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    if m:
        no = m["soil_no"]
        b.append(f"The [Soils](../materials/index.qmd) page gives the report's soil table ({cite('T2-3')}). Each row of the "
                 "soil table describes one soil at one nominal state. The nominal state is set by a relative density and a "
                 f"bulk density. Relative density ({term('Dr')}) is 0 at the soil's loosest reference state and 1 at the "
                 "soil's densest reference state; a bed packed past the densest reference state has a relative density "
                 "above 1.")
        b.append("")
        b.append(f"The report prints no soil-table row number with {lpt}. The data set assigns {lpt} to row No. {no}, "
                 f"{esc(m['bendix_designation'])}, because the report describes the bed of {lpt} as {esc(r['state_printed'])}."
                 if r["soil_no_status"] == "inferred" else
                 f"The report prints soil-table row No. {no}, {esc(m['bendix_designation'])}, with {lpt}.")
        b.append("")
        phi = float(m["friction_angle_deg"])
        b.append(table([f"Entry in row No. {no} ({esc(m['bendix_designation'])}) of the report's soil table", "Value"], [
            [f"Median grain size, {term('D50')}", f"{m['mean_grain_size_mm']} mm"],
            ["Friction angle", f"{m['friction_angle_deg']} degrees ({math.radians(phi):.3f} rad)"],
            ["Elastic modulus, measured with sound waves", f"{float(m['elastic_modulus_Pa']) / 1e6:.1f} MPa"],
            ["Relative density of the nominal state", m["relative_density"]],
            ["Bulk density of the nominal state", f"{m['bulk_density_kg_m3']} kg/m³"]]))
        b.append("")
        b.append(f"The bed of {lpt} was denser than the nominal state of row No. {no}: {kg:.0f} kg/m³ against "
                 f"{m['bulk_density_kg_m3']} kg/m³. Two cautions follow.")
        b.append("")
        b.append("**Caution 1, properties that depend on packing.** A property that depends on packing, such as the friction "
                 f"angle, is best taken at the relative density of the bed of {lpt}, not at the relative density "
                 f"{m['relative_density']} of row No. {no}. The report plots friction angle against relative density in "
                 f"{cite('F2-23')}. The relative density of the bed of {lpt} is estimated in Step 5.")
        b.append("")
        mod = f"{float(m['elastic_modulus_Pa']) / 1e6:.1f} MPa"
        b.append(f"**Caution 2, the elastic modulus.** The elastic modulus of row No. {no} was measured with sound waves. The "
                 "report warns that a static modulus and a modulus measured with sound waves can differ by an order of "
                 "magnitude ("
                 + page_link(104, "AM-68-1 Vol. II, Appendix B, printed page 1 of the appendix, PDF page 104", vol=2, nowrap=False)
                 + f"). The {mod} of row No. {no} is therefore a reference value, not a static stiffness. A static stiffness "
                 "for the model is one more input to choose and bracket, in the same way as the inputs left to the user in "
                 "Step 5.")
        b.append("")
    b.append("## Step 4: Set the geometry {#step-4}")
    b.append("[]{#build-the-geometry}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    wl = nums(r["bin_printed_in"])
    w_m, l_m = (x * 0.0254 for x in wl)
    # the bin depth, 0.914 m (36 in), and the two larger bins of Fig. 2-44 (36 by 36 and 54 by 36 in) are printed in the
    # report (AM-68-1 Vol. I, printed 2-56 and 2-74, PDF 81 and 99), not in the index; converted here
    plan = lambda a, c: f"{a * 0.0254:.3f} m by {c * 0.0254:.3f} m (printed as {a:g} by {c:g} inches)"
    b.append(f"{lpt} ran in the smallest of the three bins compared in {fig_label('F2-44')}. That bin was a plywood box "
             f"with a glass front, {w_m:.3f} m wide, {l_m:.3f} m long and {36 * 0.0254:.3f} m deep (printed as "
             f"{r['bin_printed_in']} inches in plan).")
    b.append("")
    b.append(f"The axis of the {dia:.1f} mm cylinder was 229 mm from the nearest side wall, so the cylinder stood midway "
             f"across the {w_m:.3f} m width of the bin. The report does not print where along the {l_m:.3f} m length of the "
             "bin the cylinder stood.")
    b.append("")
    b.append(f"The bin can change the measured load. In {fig_label('F2-44')}, the tests in the two larger bins tended to "
             f"reach higher peak loads than the tests in the bin of {lpt} ({text_cite('2-74', 99)}). In plan, the two larger "
             f"bins measured {plan(36, 36)} and {plan(54, 36)}. In one test in dense silica sand, a failure plane in the "
             f"sand reached the glass front of a bin of the same size as the bin of {lpt} ({text_cite('2-59', 84)}).")
    b.append("")
    b.append(f"A simulation that uses a bin smaller than the bin of {lpt}, to save computing time, has to show that the "
             "smaller bin does not change the computed load, for example by comparing runs in the smaller bin and in a bin "
             f"of the size of the bin of {lpt}.")
    b.append("")
    b.append("## Step 5: Choose values for the missing inputs and bracket them {#step-5}")
    b.append("[]{#choose-the-missing-inputs-and-bracket-them}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    choices = card["choices"]   # the card's inputs left to the user, in the card's order (card_lpt, `item`)
    nw = words.get(len(choices), str(len(choices)))
    b.append("A simulation needs a value for every input that the virtual experiment card marks \"left to the user\". To "
             "bracket such an input, run the virtual experiment at a plausible low value of the input and at a plausible "
             "high value, changing one input at a time. Then report the difference between the loads computed at the low "
             "value and at the high value, next to the load computed at the chosen value.")
    b.append("")
    b.append(f"The virtual experiment card of {lpt} marks {nw} inputs \"left to the user\". For each of the {nw} inputs, the "
             "card says what the report does state about the input.")
    b.append("")
    b += [f"{k + 1}. {e['item'] or e['input']}." for k, e in enumerate(choices)]
    b.append("")
    b.append(f"Two more choices are bracketed in the same way, although they are not among the {nw} inputs on the card: the "
             "static stiffness of the soil (Step 3, Caution 2) and the simulated penetration rate (end of Step 5).")
    b.append("")
    rec_dr, dr = density_chart_dr(d, r["soil_family"], gamma)
    avg_fig = next((f for f in figs if re.search(r"Dr approx (\d\.\d+)", d["fig_by_id"][f]["states"])), None)
    if dr.get("mean") is not None and avg_fig:
        avg = re.search(r"Dr approx (\d\.\d+)", d["fig_by_id"][avg_fig]["states"]).group(1)
        lim = sorted(x for k, x in dr.items() if k != "mean" and x is not None)
        chart = d["observations"][rec_dr]["meta"]["figure_id"]
        to_kn = to_si(1.0, "pcf", "N_m3") / 1000
        g_kn = f"{gamma / 1000:.2f} kN/m³"
        b.append(f"### Worked example: the relative density of the bed of {lpt}")
        b.append("")
        b.append(f"The report offers two estimates of the relative density of the bed of {lpt}.")
        b.append("")
        b.append(f"The first estimate is an average. The tests of {fig_label(avg_fig)}, {lpt} among them, were run in beds "
                 f"with an average relative density of about {avg} ({text_cite('2-74', 99)}). The relative density {avg} is "
                 f"an average over those beds, not a measurement on the bed of {lpt}.")
        b.append("")
        b.append(f"The second estimate comes from a chart. The report's chart of unit weight against relative density for "
                 f"{soil} ({cite(chart)}) has a mean curve and two curves at the 95 percent confidence limits. At each "
                 "relative density, one confidence-limit curve gives a larger unit weight than the mean curve and the other "
                 "gives a smaller unit weight. Two AI systems, Claude and Codex, read the points of the chart's curves; the "
                 f"read points are in record [`{rec_dr}`](../experiments/{rec_dr}.qmd). Linear interpolation between the read "
                 f"points, at the unit weight of the bed of {lpt} ({g_kn}), gives "
                 f"{words.get(1 + len(lim), 1 + len(lim))} relative densities:")
        b.append("")
        # the limit curves named by meaning (cold read of round 3, S30): the series `lower` holds the larger unit weights
        # and so gives the lower relative density (DENSITY_SERIES)
        meaning = {"lower": ("the confidence-limit curve of larger unit weights", "lower", "lower"),
                   "upper": ("the confidence-limit curve of smaller unit weights", "upper", "higher")}
        b.append(f"- {dr['mean']:.2f} on the mean curve;")
        for k in ("lower", "upper"):
            if dr.get(k) is not None:
                b.append(f"- {dr[k]:.2f} on {meaning[k][0]}. That curve reaches a given unit weight at a {meaning[k][2]} "
                         f"relative density than the mean curve, so {dr[k]:.2f} is the {meaning[k][1]} estimate.")
        b.append("")
        unresolved = False
        for short in [k for k in ("lower", "upper") if dr.get(k) is None]:
            # A limit curve that, as read, does not reach the bed's unit weight. Its printed end label (series.json
            # `printed_labels`, the values printed at the ends of the chart's curves) can say otherwise: on Fig. A-3 the
            # curve as read ends at 51.41 pcf while its end is labeled 51.8 (Codex's fact check, 2026-11-28), so the page
            # calls the upper estimate unresolved instead of "above 1".
            end = max(float(x["y_native"]) for x in d["observations"][rec_dr]["rows"] if x["series_id"] == short)
            labels = [float(x) for x in d["observations"][rec_dr]["meta"].get("printed_labels", [])]
            printed = min(labels, key=lambda x: abs(x - end)) if labels else None
            name, est = meaning[short][0], meaning[short][1]
            if printed is not None and printed * to_kn * 1000 > gamma:
                unresolved = True
                b.append(f"{name[0].upper() + name[1:]} would give the {est} estimate, but the {est} estimate is "
                         f"unresolved. As read, that curve ends at {end * to_kn:.2f} kN/m³ at relative density 1, just below "
                         f"the unit weight of the bed of {lpt} ({g_kn}); read that way, the curve would reach the bed's unit "
                         "weight only above relative density 1, past the end of the curve. The chart, however, labels the end "
                         f"of that curve {printed * to_kn:.2f} kN/m³, above the unit weight of the bed; read that way, the "
                         "curve would reach the bed's unit weight below relative density 1.")
            else:
                b.append(f"{name[0].upper() + name[1:]} would give the {est} estimate, but as read it ends at "
                         f"{end * to_kn:.2f} kN/m³ at relative density 1, below the unit weight of the bed of {lpt} ({g_kn}), "
                         "so that curve gives no estimate.")
            b.append("")
        lo_end = min(lim[0], dr["mean"]) if lim else dr["mean"]
        b.append(f"One defensible choice is a baseline relative density of {dr['mean']:.2f}, from the mean curve, and a "
                 f"bracket from {lo_end:.2f}, the lower estimate from the chart, to {float(avg):.2f}, the report's average."
                 + (f" The unresolved confidence-limit curve could put the upper end of the bracket higher than "
                    f"{float(avg):.2f}." if unresolved else "")
                 + " Relative density and soil strength are bracketed together, as one input: the simulation at each end "
                 "of the bracket uses the soil strength at that end's relative density, for example a friction angle taken "
                 "from the report's plot of friction angle against relative density (Step 3, Caution 1).")
        b.append("")
    b.append("### Penetration rate")
    b.append("")
    b.append(f"The penetration rate of {lpt} is reported: {v:.3f} mm/s. Simulating a faster push is a modeling choice, made "
             "to save computing time, and is checked like a bracketed input. The simulation has to show that the faster push "
             "does not change the computed load, for example by comparing runs at two rates.")
    b.append("")
    b.append("## Step 6: Compare the simulation with the measurement {#step-6}")
    b.append("[]{#compare-with-the-measurement}")   # the anchor of this step in v1.0.0, kept for old links
    b.append("")
    b.append("Plot, on one graph, the load against the penetration of the cylinder's lower end below the original soil "
             "surface, for the simulation and for the measurement.")
    b.append("")
    if obs:
        pts = sorted(obs["rows"], key=lambda x: float(x["x_si"]))
        lo, hi = float(pts[0]["x_si"]) * 1000, float(pts[-1]["x_si"]) * 1000
        frame = "frame" in pts[-1]["note"]
        peak = next((x for x in obs["rows"] if x["point_kind"] == "feature" and x["note"].startswith("peak")), None)
        b.append("### The measured points")
        b.append("")
        b.append(f"Each row of the data file `observations.csv` of {lpt} is one point read off {curve}. Two AI systems, "
                 "Claude and Codex, read the figure separately. The table below lists the columns that a comparison uses.")
        b.append("")
        b.append(table(["Column of `observations.csv`", "Content"], [
            ["`x_si`", "Penetration, m"], ["`y_si`", "Load, N"],
            ["`x_bound_si`", "Reading bound of the penetration, m"], ["`y_bound_si`", "Reading bound of the load, N"],
            ["`status`", "How the point was checked; the [status words](../glossary/index.qmd#status-words) are defined "
                         "in the Glossary"]]))
        b.append("")
        b.append("A reading bound is a plus-or-minus half-width. The reading bound says how precisely the value could be "
                 "read off the printed figure; the reading bound is not the uncertainty of the experiment.")
        b.append("")
        b.append(f"The measured curve ends at a penetration of {hi:.1f} mm"
                 + (f", where the curve meets the frame of the plot. {lpt} went deeper than the figure shows." if frame else "."))
        b.append("")
        # The comparison procedure (moved here from the web page of test 24, cold-read item T-S10, 2026-11-28): where the
        # zeros go, and the weight of the cylinder. The report does not say how the load cell was zeroed or whether its
        # reading included the cylinder's weight (AM-68-1 Vol. I, Sec. 2.6.1 and 2.6.2, PDF 81 and 82).
        b.append("### Zero of penetration")
        b.append("")
        b.append("The data set assumes that the cylinder starts at the soil surface (start depth 0), but the report does not "
                 "establish where the cylinder first touched the soil. Place the zero of the simulated penetration where the "
                 "simulated cylinder first touches the simulated soil.")
        b.append("")
        b.append(f"The measured load leaves zero at a penetration of {lo:.1f} mm. The report does not say whether the cylinder "
                 f"touched the soil at {lo:.1f} mm or at 0 mm. A comparison states which zero it assumes. Comparing the "
                 "simulation with the measured curve twice, once as plotted and once shifted so that the measured load leaves "
                 "zero at 0 mm, shows how much the choice of zero matters.")
        b.append("")
        # Codex's fact check of round 2: a plotted load that starts at zero does not show how the load cell was zeroed,
        # so the soil reaction is an assumption of the comparison, not an inference from the plot
        b.append("### Weight of the cylinder")
        b.append("")
        b.append("The report does not document how the load cell was zeroed, so the report does not settle whether the "
                 "plotted load includes the weight of the cylinder. For this comparison, assume that the plotted load is the "
                 "soil reaction, that is, the axial force of the soil on the cylinder, which resists the push, and plot the "
                 "simulated soil reaction the same way, as a positive load.")
        b.append("")
        if peak:
            px, py = f"{float(peak['x_si']) * 1000:.1f} mm", f"{float(peak['y_si']):,.0f} N"
            bxp, byp = f"{float(peak['x_bound_si']) * 1000:.2f} mm", f"{float(peak['y_bound_si']):.0f} N"
            b.append("### Worked example: the first peak")
            b.append("")
            b.append(f"The first peak of the measured curve is at a penetration of {px} and a load of {py}. The reading bounds "
                     f"of that point are ±{bxp} in penetration and ±{byp} in load. If the simulated load at {px} differs from "
                     f"{py} by less than {byp}, the difference cannot be told apart from an error in reading the figure. This "
                     "simple test works at a peak because the curve is nearly flat there, so the "
                     f"±{bxp} penetration bound changes the measured load little; on a steep part of the curve, the "
                     "penetration bound matters as well.")
            b.append("")
    # round 4 (decided with Codex): what a comparison reports, since the data set gives no tolerance (cold read S28)
    b.append("### Reporting the agreement")
    b.append("")
    b.append("The data set gives no acceptance tolerance. A comparison reports three things at a stated penetration:")
    b.append("")
    b.append("1. the difference between the simulated load and the measured load;")
    b.append("2. the reading bounds of the measured point, in penetration and in load;")
    b.append("3. the range of simulated loads at that penetration from the bracketing runs, that is, the runs at the two "
             "ends of each bracketed input.")
    b.append("")
    b.append("### Scatter between repeated tests")
    b.append("")
    reps = repeat_records(d, r)   # the rule that names LPT 23 on the LPT 24 and LPT 23 pages (nearest_repeats)
    if reps:
        s = reps[0]
        o = lpt_name(s)
        also = [f for f in fig_ids(s) if f in figs]
        b.append(f"The report has no exact repeat of {lpt}. The nearest test is {o}"
                 + (f", also plotted in {' and '.join(fig_label(f) for f in also)}" if also else "")
                 + f". {o} was run on its own bed, not on the bed of {lpt}.")
        b.append("")
        b.append(table(["Condition", o, lpt], pair_rows(d, s, r, printed_as="printed as ")))
        b.append("")
        b.append(f"{o} and {lpt} share the same nominal conditions: the same printed soil state, the same tool and the same "
                 f"penetration rate. The difference between the curve of {o} and the curve of {lpt} shows how much two tests "
                 "under the same nominal conditions can differ.")
        b.append("")
    else:
        b.append(f"The report has no repeat of {lpt}.")
        b.append("")
    b.append(f"Most of the other tests in {' and '.join(fig_label(f) for f in figs)} differ from {lpt} in penetration rate, "
             "bed density or bin size; the report does not give every one of those values for every test. The differences "
             f"between those other tests and {lpt} therefore do not measure the scatter between repeated tests.")
    b.append("")
    b.append("## Keep related records in the same group {#keep-related-records-together}")
    b.append("")
    b.append("When some records are used to tune a model and other records are used to check the model, the check is fair "
             "only if no measurement is in both groups. Three relations put two records in the same group:")
    b.append("")
    # item 1 as corrected in the port brief (2026-11-28): LPT 24 is one record, so it illustrates the rule without being an
    # instance of two records
    b.append("1. One test printed in two places, in two figures or in both volumes of the report: when the data set holds "
             f"such a test as two records, the two records go in the same group. {lpt}, printed in "
             f"{' and in '.join(fig_label(f) for f in figs)}, is held as one record.")
    b.append("2. A result derived from tests, such as a failure envelope, and the shear tests from which the failure "
             "envelope was drawn.")
    b.append("3. Tests run on one shared bed of soil, where the report says that the bed was shared.")
    b.append("")
    b.append("Tests that share only a figure, a soil or a bin size may go into different groups.")
    b.append("")
    # Only the pilot record's page has the "Related tests" section (page_experiment_card() alone has it), and index.csv
    # fills `relation` from the Volume II batches on (docs/DATA-ORGANIZATION.md), so the text below does not say that every
    # record's page lists its relations.
    b.append(f"The [web page of {lpt}]({rec}#related-tests) lists the records related to {lpt} under \"Related tests\". Only a few "
             "other record pages have such a section (the pages of the model drops of the Lunar Module model, for "
             "example), so most record pages do not list their related records. The index file `data/experiments/index.csv`, described on the "
             "[Download page](../downloads/index.qmd), has a column `relation`, but that column is filled mainly for records "
             "from Volume II of the report. An empty entry in the column `relation` therefore does not show that a record is "
             "independent of other records. No column of the index file records a shared bed.")
    b.append("")
    b.append("## Share a virtual experiment script {#share-it}")
    b.append("")
    b.append("Virtual experiment scripts, that is, scripts that run a virtual experiment of a test of this data set, are "
             "welcome. The [Contribute](../contribute/index.qmd) page lists what a submitted script has to state.")
    return page("Simulate a test", "\n".join(b), ["data/experiments/index.csv", "data/materials/materials.csv", "corpus/1968/figures.csv",
                                                  f"data/experiments/{PILOT_RECORD}/observations.csv",
                                                  f"data/experiments/{DENSITY_CHART['RS']}/observations.csv"], reader=True)


# Whether each decision still applies, for the Decisions page only: docs/decision-status.csv (id, status, detail), one row
# per decision, written by hand when a decision is taken or changed. It is a website input, kept apart from the decision
# log because docs/decisions.csv is a download whose text changes only with a new version of the data set, and
# tools/make_public_release.py refuses any column of docs/decisions-public.csv beyond its five (decided with Codex,
# 2026-11-28; cold read 4, reader F, item 5). `detail` names the later decision and the part it changes ("by D-058 (...)").
# A checkout without the file (a build from an older public tree) shows the page without the column.
DECISION_STATUS_FILE = "docs/decision-status.csv"
DECISION_STATUS = OrderedDict([
    # a qualification after the status names a part that no longer describes the data set or the plans (D-016, D-037,
    # D-045; Codex's final fact check of phase 2, 2026-11-28)
    ("in force", "the decision applies as written, except where a qualification follows the status"),
    ("amended", "a later decision changes the part named in parentheses; the rest applies"),
    ("superseded", "a later decision replaces it"),
    ("historical", "the work it ordered is done; it is kept as a record"),
    ("moved out", "a decision about the simulation work, which D-046 moved to the separate repositories crm-validation "
                  "and dem-validation"),
    ("open", "not yet taken")])
# what the full-text table holds; the other statuses are listed with their question only (cold read 4, cuts d to f)
DECISION_FULL = ("in force", "amended", "open")


def decision_status(d):
    """{id: (status, detail)} from DECISION_STATUS_FILE, or None when the file is absent. Every decision of the log must
    have exactly one row with a known status word, so that a new or changed decision cannot reach the page unmarked."""
    path = ROOT / DECISION_STATUS_FILE
    if not path.exists():
        return None
    rows = read_csv(DECISION_STATUS_FILE)
    st = {r["id"]: (r["status"].strip(), r["detail"].strip()) for r in rows}
    ids = [r["id"] for r in d["decisions"]]
    bad = sorted(set(ids) ^ set(st)) + sorted(i for i, (s, _) in st.items() if s not in DECISION_STATUS)
    if bad or len(st) != len(rows):
        sys.exit(f"{DECISION_STATUS_FILE}: one row per decision of docs/decisions.csv, with a status word of "
                 f"{', '.join(DECISION_STATUS)}; check {', '.join(bad) or 'doubled ids'}")
    return st


def decision_cell(s):
    """A decision's text as a table cell: a command-line flag in code font, so that Markdown does not turn its "--" into
    a dash (D-027's --x-transform, D-032's --no-ink-checks), and "<" escaped, so that a placeholder such as
    qa/<batch>/rederived/ is not swallowed as an HTML tag (it showed as "qa//rederived/" until cold read 4, item 22)."""
    s = re.sub(r"(?<![\w`-])(--[a-z][\w-]*)", r"`\1`", s or "")
    return s.replace("<", "&lt;")


def page_decisions(d):
    # the public release's log has no who and note columns (the curated log of D-052, written by make_public_release.py)
    cols = [c for c in ("id", "date", "question", "options", "decision", "who", "note") if c in (d["decisions"][0] if d["decisions"] else {})]
    st = decision_status(d)
    status_of = lambda r: ((st[r["id"]][0] + ((" " if st[r["id"]][1].startswith("by ") else ": ") + st[r["id"]][1]
                                                if st[r["id"]][1] else "")) if st else "")
    cell = lambda r, c: decision_cell((r[c] if r[c].strip() else "*open*") if c == "decision" else r[c])
    full = [r for r in d["decisions"] if not st or st[r["id"]][0] in DECISION_FULL]
    rest = [r for r in d["decisions"] if st and st[r["id"]][0] not in DECISION_FULL]
    head = cols[:2] + (["status"] if st else []) + cols[2:]
    rows = [[r["id"], r["date"]] + ([status_of(r)] if st else []) + [cell(r, c) for c in cols[2:]] for r in full]
    # Until 2026-11-28 the public intro said that the logistics of the student review were left out, though several
    # published decisions are mostly logistics (cold read 4, item 9); the edited rows leave out people's names and some
    # private details (make_public_release.py, rule 1). Cold read 4, item 23 asked who decides; the curated public log
    # leaves out the who column on purpose (D-052), so the public page says only that the log does not record it and
    # names no one (Codex's final fact check of phase 2, 2026-11-28: an attribution here disclosed that column).
    b = ["This page lists the project's decisions, oldest first, each under the id (D-001, D-002, ...) by which the data "
         "files and the documents cite it. A decision gives the question, the options considered and the decision taken"
         + (", who took it and a note." if "who" in cols else ". The published log does not record who proposed or "
            "took each decision.")
         + ("" if "note" in cols else " Some decisions are published in an edited form that leaves out people's names "
            "and some private details.")
         + f" To question a decision, or to answer an open one, open an issue on the project's [GitHub repository]({GITHUB}) "
         "and cite the decision's id.", ""]
    if st:
        b += ["The column status says whether a decision still applies:", ""]
        b += [f"{n}. `{k}`: {v}." for n, (k, v) in enumerate(DECISION_STATUS.items(), 1)]
        b.append("")
    # Terms of the decisions' own text, which is the download's and changes only with a new version (cold read 4, item 8)
    b += ["Terms used in the decisions:", "",
          "1. CRM and DEM: the two soil models of the simulation work; CRM is the continuum representation model of "
          "Project Chrono (soil as a continuum, solved with smoothed-particle hydrodynamics) and DEM the discrete element "
          "method (soil as grains). MCC is the Modified Cam-Clay model, a soil model whose response depends on the loading "
          "history.",
          "2. AI reading, canonical reading, one-sided: an AI reading is the set of values that one AI system read off a "
          "figure without seeing the other's; where the two readings agree within their reading bounds, the data keep "
          "the values of one of them, the canonical reading; a one-sided point is one that only one AI reading holds. "
          "Adjudication is the blind review of a disputed point by a new session of each AI system.",
          "3. knot: a printed grid line, checked against the ink of the scan, whose printed value fixes the conversion "
          "from pixel positions to values; between two knots the conversion is linear. Off-ink: a point of a traced "
          "curve that is not on the printed line.",
          "4. human review, packet, chunk, wave, attention check: human reviewers, who are people, check a sample of "
          "the AI readings against the scan. Each reviewer receives a packet of pictures and a checklist; a chunk is a "
          "set of about 60 checklist rows, one point per row; a wave is the set of chunks sent out in one week; an "
          "attention check is a planted question whose answer is known.",
          "5. in_scope, transcribe, mcc_relevant: columns of the figures index (`corpus/1968/figures.csv`): whether the "
          "figure's numbers are to be extracted, whether its page is to be transcribed, and whether it shows the loading "
          "history mattering (what MCC would need).", "",
          "Some decisions cite working material that is not published: the items of the project's working plan (such as "
          "roadmap 7d and 8b), the items a to j of the release plan of D-052, and checks of the simulation work "
          "(the stage A screening, the 11-08 diagnostics, the 4 mm phase control), which moved out under D-046.", ""]
    if rest:
        b += ["## Decisions in force, amended or open", ""]
    b.append(table(head, rows))
    if rest:
        b += ["", "## Decisions superseded, completed or moved out", "",
              f"{len(rest)} decisions no longer apply as written. They are listed here with their question only; the full "
              "text of every decision is in the file `docs/decisions.csv` "
              "([download](files/docs/decisions.csv), on the [Download](downloads/index.qmd) page).", "",
              table(["id", "date", "status", "question"], [[r["id"], r["date"], status_of(r), cell(r, "question")] for r in rest])]
    return page("Decisions", "\n".join(b), ["docs/decisions.csv", DECISION_STATUS_FILE])


# The kinds of record in the order of the Glossary's table (anchor #kinds), with what one record of the kind is. A kind
# missing here is listed under its code with no description, so a new kind cannot vanish from Find a test.
KIND_WORDS = OrderedDict([
    ("single", "one physical test on one soil bed"),
    ("averaged-series", "a curve the source says is averaged from several tests"),
    ("derived-series", "a result the authors drew from identified tests, such as a failure envelope"),
    ("correlation", "a fitted curve drawn without the points behind it"),
    ("summary", "a number that exists only in the source's text"),
    ("sample", "a sample from a soil bin, analyzed for grain size and density"),
    # a WES wheel table prints a line per pass, and average lines (D-057; merge into the release, 2026-11-28)
    ("run-table", "a printed table of separate runs: in the 1968 report one physical test per row, in a WES wheel table "
                  "one line per pass of a test, with printed average lines")])


# The opening sentence of the data-set pages of unit P3-2 (Find a test, Soils, Figures, Sources, Project records,
# Contribute): a reader who arrives from a search learns which report the data set comes from before anything else
# (cold read 4, reader E, item 3; the structure agreed by Claude and Codex on 2026-11-27, "Before December 3").
# Sources (Dan, 2026-11-28): the data set grows by sources (reports, papers, contributed data sets), so no page says
# which or how many sources it holds in fixed words. Every mention of a record's source comes from the website columns
# of sources/register.csv (docs/DATA-ORGANIZATION.md, "Source register"): a new source needs a register row, not code.
DATASET_INTRO = ("Terramechanics Reference Data is a data set of measured soil tests, each taken from a published source "
                 "and linked to the page of the source from which it was read.")


# How the numbers of a source were obtained (register column `method`; docs/DATA-ORGANIZATION.md, "Source register").
METHOD_TEXT = {
    # extraction only: whether people checked the numbers is reported from the recorded audits, record by record
    # (Codex's review, 2026-11-28: a source can enter with none of its values checked by people yet)
    "two-ai-readings": "Its numbers were read off the scanned pages twice, by two AI systems (Claude and Codex) "
                       "working separately, and the two readings were compared. Each record's web page says how many of "
                       "its values people have checked.",
    "transcribed": "Its numbers were transcribed from the published tables and figures by a maintainer. Each record's "
                   "web page says how many of its values a second person has checked.",
    "supplied": "Its numbers were supplied by the contributor named in the register, in the data set's format.",
}


def report_defined(d, work_id):
    """The sentence that names one source work for the pages built from it (the Figures and Soils pages are built from
    the 1968 report's figures and soil table), after which the page may say "the report"."""
    rows = [x for x in d["register"] if x["work_id"] == work_id]
    if not rows:
        sys.exit(f"sources/register.csv: no row with work_id {work_id}")
    return f'On this web page, "the report" means {rows[0]["work_citation"]}.'


def source_sentence(d, r, noun="record"):
    """The sentence on a record's web page that names the record's source, from its register row."""
    s = SOURCES[r["source_id"]]
    vol = f"{s['volume_label']} of " if s["volume_label"] else ""
    return (f"The {noun} comes from {vol}{s['kind']} {s['work_label']}; the [Sources page](../sources/index.qmd) gives "
            f"the full reference, and \"the report\" below means this {s['kind']}.")


REPO_NAME =f"[uwsbel/terramechanics-reference-data]({GITHUB})"   # the repository named in words (cold read 4, F20, F24)


def state_items(d, kinds=None):
    """What the words of the `state` column mean (state_of_row), one list entry each, with the number of records that
    carry each word (records of the given kinds, or all). Used by Find a test and Project records. Until 2026-11-28
    `state not printed` was not defined, and `conflicting evidence` was said to mean "two figures": 2 of the 6 records
    rest on the report's text (b68-dens-p2-110-soil-10, b68-ds-fc-10a)."""
    c = Counter(state_of_row(d, r)[1] for r in d["experiments"]
                if (kinds is None or r["kind"] in kinds) and r["source_id"] not in WES)
    # the WES records show the soil condition the report prints (page_wes_record), counted apart (D-057)
    wes = [r for r in d["experiments"] if (kinds is None or r["kind"] in kinds) and r["source_id"] in WES]
    wes_labeled = sum(1 for r in wes if r["soil_no"])
    n_printed = sum(v for k, v in c.items() if k.endswith("(printed; not a numbered soil)"))
    n_numbered = sum(v for k, v in c.items() if k in ("loose", "intermediate", "dense"))
    dr4 = d["mat_by_no"].get("4", {}).get("relative_density", "")
    # Cold read 5, finding 5: "each one material at a set relative density" read as the density of the record's bed, and
    # "because the bed's density differs" was not the rule applied: some tied records print a relative density far from
    # their soil's nominal one (b68-lpt-f2-37-s01: 0.93, tied to soil 4 at 0.80). The count is computed here.
    def far(r):
        m = d["mat_by_no"].get(r["soil_no"])
        try:
            # rounded before the comparison: two records differ by exactly 0.1, which float arithmetic counted as more
            # (Codex's closing check: 54, not 56)
            return bool(m) and any(round(abs(x - float(m["relative_density"])), 6) > 0.1 for x in nums(r["dr_printed"]))
        except (TypeError, ValueError):
            return False
    n_far = sum(1 for r in d["experiments"] if (kinds is None or r["kind"] in kinds) and far(r))
    return [f"\"loose\", \"intermediate\" or \"dense\" ({n_numbered} records): the state of the numbered soil to which the "
            "record is tied, one of the twelve soils of the report's soil table (Table 2-3 of Volume I, web page "
            "[Soils](../materials/index.qmd)). The soil table describes each soil at one nominal relative density (soil 4, "
            f"dense red scoria: {dr4}). The tie names the soil and its state, not the density of the record's bed: {n_far} "
            "of these records print a relative density more than 0.1 from their soil's nominal value, and the record's web "
            "page gives what the report says about the bed.",
            f"\"loose (printed; not a numbered soil)\" and the like ({n_printed} records): a state printed beside the test, "
            "for a record not tied to a numbered soil, because the report names none or because the AI readings that built "
            "the index withheld the tie (for example load-penetration tests 64a, 69 and 73 to 76, on dense red scoria at a "
            "relative density of 0.94 to 0.97).",
            *([f"\"{ALL_DENSITIES}\" ({c[ALL_DENSITIES]} records): a chart of a numbered soil whose axis is the "
               "relative density, so the chart covers every state of the soil."] if c.get(ALL_DENSITIES) else []),
            f"\"state not printed\" ({c.get('state not printed', 0)} records): no state word from the report and no "
            "numbered soil; a relative density that the report prints for the test is on the record's web page.",
            f"\"conflicting evidence\" ({c.get('conflicting evidence', 0)} records): two places in the report give the test "
            "different soil numbers or states (web page [Review](../review/index.qmd)).",
            *([f"a soil condition of the WES wheel tests, such as `LSS5` ({wes_labeled} records): the label that the WES "
               "report prints for the soil bed (`LSS1` to `LSS5` are conditions of a crushed-basalt lunar soil simulant, "
               "`YUMA` is Yuma sand), whose measured properties are on the web page "
               "[Soils](../materials/index.qmd#wes-soil-conditions); empty for the other "
               f"{len(wes) - wes_labeled} WES records, which are tables of static wheel measurements or a table that "
               "covers several conditions."] if wes else [])]


def page_experiments_index(d):
    """Find a test. The page title matches the navigation label (site/_quarto.yml) since 2026-11-28; it was "Experiments".
    Until then the page named six kinds of record and left out `run-table`, and defined none of the listing's columns.
    Cold read 4 (reader E, 2026-11-28): the page now names the report, says which records have a data file, counts the
    runs of the run tables, defines every state word and explains the codes RSM, RSM-a and RSM-b."""
    ex = d["experiments"]
    by_kind = Counter(r["kind"] for r in ex)
    kinds = [k for k in KIND_WORDS if k in by_kind] + sorted(k for k in by_kind if k not in KIND_WORDS)
    with_obs = Counter(r["kind"] for r in ex if r["experiment_id"] in d["observations"])
    with_runs = Counter(r["kind"] for r in ex if r["experiment_id"] in d["runs"] and r["experiment_id"] not in d["observations"])
    # the WES wheel tables print lines, not runs (row_kind, D-057): their lines are counted apart
    n_runs = sum(len(v["rows"]) for k, v in d["runs"].items() if not k.startswith("wes"))
    n_runs_tables = sum(1 for k in d["runs"] if not k.startswith("wes"))
    n_wes_lines = sum(len(v["rows"]) for k, v in d["runs"].items() if k.startswith("wes"))
    n_tables = by_kind.get("run-table", 0)
    # what the WES rows are, from runs.csv's row_kind, and the tests they hold (Codex's review of the 1.1.0 candidate:
    # the page listed passes, averages and portions only, and gave no count of tests)
    rk = Counter(x.get("row_kind", "") for k, v in d["runs"].items() if k.startswith("wes") for x in v["rows"])
    rk_words = [("pass", "passes of a wheel over the soil"), ("portion", "parts of passes"),
                ("pooled-pass", "pooled passes (averages of passes of earlier tests)"),
                ("average", "averages that the report prints"), ("heading", "headings that name the wheel of the rows "
                 "below them"), ("load-case", "load cases of a wheel, in the tables of wheel data")]
    parts = [f"{rk[k]} {w}" for k, w in rk_words if rk[k]] + [f"{n} of kind `{k}`" for k, n in sorted(rk.items())
                                                             if k not in dict(rk_words)]
    wes_rows = ", ".join(parts[:-1]) + (", and " if len(parts) > 2 else " and ") + parts[-1] if len(parts) > 1 else "".join(parts)
    singles_ids = {r["experiment_id"] for r in ex if r["kind"] == "single"}
    n_wes_tests = sum(table_tests(d, r, singles_ids)[0] for r in ex if r["experiment_id"].startswith("wes"))
    rsm = [r["experiment_id"] for r in ex if r["soil_family"] == "RSM"]
    rsm_5 = [r["experiment_id"] for r in ex if r["soil_family"] == "RSM" and r["soil_no"] == "5"]
    statuses = Counter(r["status"] for r in ex)
    # the statuses of tools/build_experiments.py: `resolved` covers cell statuses rule, convention, resolved,
    # one-sided-cell and merged (evidence lists that differ, joined); only the words present are defined
    status_words = OrderedDict([
        ("agreed", "every compared cell matched"),
        ("resolved", "a cell needed a written rule, a convention, a recorded decision, a value that only one reading gave, "
                     "or the joining of the two readings' lists of the places in the report that show the test"),
        ("one-sided", "only one AI reading listed the record, and a recorded decision kept it (a status of the index "
                      "row; the statuses of data points, such as `one-sided-verified`, are in the "
                      "[Glossary](../glossary/index.qmd#status-words))"),
        ("pending-review", "a cell is still to be settled")])
    # run rows that name a `single` record as the same physical test (runs.csv, same_test_as): the two counts below
    # overlap by these, so the page must not invite adding them (Codex's final fact check of phase 2, 2026-11-28)
    n_same = sum(1 for v in d["runs"].values() for x in v["rows"] if (x.get("same_test_as") or "").strip())
    b = [DATASET_INTRO + f" This web page lists its {len(ex)} records, one per row; a record is one entry of the data set, "
         "with its own web page, which its title links. Any column can be sorted, and the filter box matches any field, "
         "including the labels the sources print, such as `LPT 27` (load-penetration test 27) or `SSD 4-18` (a soil "
         "sample labeled with subscale drag test 4-18).", "",
         table(["kind", "records", "with data points", "with runs", "index only", "what one record is"],
               [[k, str(by_kind[k]), str(with_obs.get(k, 0)), str(with_runs.get(k, 0)),
                 str(by_kind[k] - with_obs.get(k, 0) - with_runs.get(k, 0)), KIND_WORDS.get(k, "")] for k in kinds],
               num_cols=["records", "with data points", "with runs", "index only"]), "",
         "With data points: the record has a file `observations.csv` of points read off a figure of its source. With runs: "
         "a file `runs.csv`, the runs of a printed table, typed out. The record's web page links the file. Index only: no "
         "data file; the web page gives what the source prints about the record (the setup and, for a summary, the number "
         "in the text) and where.", "",
         f"Physical tests appear as records of their own and in printed tables: the {by_kind.get('single', 0)} records of kind `single`, each one test, "
         f"and the rows of the run tables of the 1968 report, each one run: {n_runs} rows in the {n_runs_tables} run tables "
         f"with a `runs.csv` file (the runs of the other {n_tables - len(d['runs'])} run tables are not typed out)."
         + (f" The {len(d['runs']) - n_runs_tables} WES tables hold {n_wes_lines} printed rows: " + wes_rows
            + " (the column `row_kind` of `runs.csv` says which row is which). One wheel test is made of one or more passes; "
            f"counted by test number, the WES tables hold {n_wes_tests} tests, and the tables of wheel data hold none."
            if len(d["runs"]) > n_runs_tables else "")
         + f" The {by_kind.get('single', 0)} records and the {n_runs} rows of the 1968 report are counts of records and of rows, not of distinct tests"
         + (f", and they overlap: {n_same} rows name, in the column `same_test_as` of `runs.csv`, a record of kind `single` that is the "
            "same test" if n_same else "") + ". The [Glossary](../glossary/index.qmd#kinds) says more about each kind of "
         "record.", "",
         "The columns of the list below:", "",
         "1. id and title: the record id, such as `b68-lpt-024` (`b68` for the 1968 Bendix report, `lpt-024` for its "
         "load-penetration test No. 24) or `wes2-wheel-t8` (`wes2` for Report 2 of the WES wheel tests, `wheel-t8` for "
         "its Table 8 of single-wheel tests), and what the record holds.",
         "2. kind and type: the kind of record (table above) and the type of test; \"LM model drop\" is a drop of a "
         "1/6-scale model of the Lunar Module.",
         f"3. family: the code of the soil material ([Glossary](../glossary/index.qmd#soils)), such as {define('RS')}, or "
         "`all` for a record about all soils; for the WES wheel tests, `LSS` (a crushed-basalt lunar soil simulant) or "
         f"`YUMA` (Yuma sand). {term('RSM-a')} and {term('RSM-b')} are the two mixes of red scoria and "
         f"crushed marble, soils 5 and 12 of the report's soil table; {term('RSM')} ({len(rsm)} records"
         + (f", {', '.join(f'`{x}`' for x in rsm_5)} among them" if rsm_5 else "") + ") is the family "
         "code of a record whose mix the report does not name"
         # cold read 5, finding 10: b68-drag-f4-10 has family RSM and soil No. 5 (reported), while the 13 other records of
         # soil No. 5 have family RSM-a; the family code is an error of the index, listed for version 1.1.0
         + (f", except {', '.join(f'`{x}`' for x in rsm_5)}: the report prints soil No. 5, RSM-a, for "
            + ("that record" if len(rsm_5) == 1 else "those records")
            + (", and its family code" if len(rsm_5) == 1 else ", and their family code")
            + " should be RSM-a (an error of the index, to be corrected in a later version)" if rsm_5 else "")
         + ".",
         "4. state: the state of the soil bed:"]
    b += ["    - " + s for s in state_items(d)]
    b += ["5. printed label: the test's name or the table's title as the source prints it.",
          "6. setup: `complete` when the report prints the bed state, the tool's geometry, the bin (the container of the "
          "soil bed, with its size) and the loading rate; `incomplete` when some of these are missing (the record's web "
          "page names them); `tests not identified` for a series whose underlying tests the report does not identify. "
          "A `complete` setup still leaves inputs to the user, such as the fill depth or the friction between the soil "
          "and the tool; the record's web page lists them.",
          "7. row status: how the record's row of the experiment index "
          "([`data/experiments/index.csv`](../files/data/experiments/index.csv), the list of all records) was reconciled "
          "between two independent AI readings of the report's tests, one by Claude (made by Anthropic) and one by Codex "
          "(made by OpenAI); Claude settled the differences in the written review of each batch, a group of pages read "
          "together: "
          + "; ".join(f"`{k}` when {w}" for k, w in status_words.items() if statuses.get(k)) + ".",
          # cold read 5, finding 20: "working order" alone did not match D-008 (priority 1: needed for the first
          # calibration and prediction protocols) or D-028 (no calibration or validation labels); DATA-ORGANIZATION.md,
          # `mcc_relevant`, `priority`, gives the meaning used here
          "8. priority: 1, 2 or 3, judged by both AI systems when they listed the records (decision D-008 on the "
          "[Decisions](../decisions.qmd) page): 1 for a record that matters most for the first comparisons of a simulator "
          "with the tests, 2 for setup and interpretation, 3 for context only. It set the order of the extraction (1 "
          "first); it is not a grade of the data, and it does not label a record for calibration or for validation "
          "(D-028).", "",
          "::: {#experiments-listing}", ":::"]
    title = "Find a test"
    text = page(title, "\n".join(b), ["data/experiments/index.csv", "data/experiments/index.json"], extra_yaml=None)
    # listing YAML needs nesting beyond the simple front-matter helper; write it directly
    listing = (
        "listing:\n  id: experiments-listing\n  contents:\n    - \"b68-*.qmd\"\n    - \"wes*.qmd\"\n  type: table\n  sort: record\n"
        "  sort-ui: true\n  filter-ui: true\n  page-size: 60\n  fields: [record, title, kind, test-type, family, state, printed-label, setup, record-status, priority]\n"
        "  field-display-names:\n    record: id\n    title: title\n    test-type: type\n    printed-label: printed label\n    record-status: row status\n    priority: priority\n")
    head = f"title: {json.dumps(title)}\n"
    return text.replace(head + "---", head + listing + "---", 1)


# ----------------------------------------------------------------------------- record pages
# The record page is written for a user of the data (what was tested, the numbers, how to reproduce
# the test, where it is printed). Everything written for the maintainers (reconciliation record,
# status counts, calibration residuals, the two agents' notes) is on the record's provenance page
# under review/. Decided with Dan 2026-10-08 (D-019): keep separate things separate.

DYNAMIC = ("imp", "mdrop")   # test types with an impact or touchdown velocity and a moving mass (D-050)
TYPE_NAME = {"ds": "Direct shear", "lpt": "Load penetration", "dpt": "Dynamic penetration (DPT)", "dens": "Density measurement",
             "gs": "Grain size analysis", "gs;dens": "Grain size and density", "sonic": "Sonic modulus", "tx": "Triaxial compression",
             "imp": "Footpad impact", "mdrop": "LM model drop (1/6 scale)", "drag": "Footpad drag",
             "wheel": "Single wheel (LRV wheel)", "wstat": "Static wheel data"}


def mm_text(s):
    """Lengths under one meter written in millimeters (0.0635 m becomes 63.5 mm)."""
    return re.sub(r"(?<![\d.])0\.(\d+)\s*m(?![a-z])", lambda m: f"{float('0.' + m.group(1)) * 1000:g} mm", s or "")


def psf_of(text):
    m = re.search(r"(\d+(?:\.\d+)?)\s*psf", text or "")
    return float(m.group(1)) if m else None


def finite_or_none(s):
    """A number from a data cell, or None when the cell is blank or not finite (a page then says 'not available')."""
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def median_or_none(cells):
    vals = [v for v in map(finite_or_none, cells) if v is not None]
    return statistics.median(vals) if vals else None


SI_WORDS = {"m_s2": "m/s²", "N_m3": "N/m³", "kg_m3": "kg/m³", "m_s": "m/s"}   # the SI unit codes of data/ in prose


def agree(n, singular, plural):
    """The verb (or noun) that agrees with a count: '1 is', '2 are' (2026-11-21, Dan: '1 are still under review')."""
    return singular if n == 1 else plural


def si_quantity(v, unit, quantity="", bound=False):
    """A value in SI base units written with a sensible prefix, for prose. A dimensionless value (unit code `none`,
    the SI unit one) is the bare number, or a percent when the quantity is one (percent finer is stored as a fraction):
    until 2026-11-20 the code itself was printed, as in '1.012 none relative density'. A bound on a percent is in
    percentage points, an absolute difference, not a percent of the value (Codex's review, 2026-11-20)."""
    if v is None or not math.isfinite(v):   # never 'nan percent' on a page
        return "not available"
    if unit == "none":
        if "percent" in quantity.lower():
            return f"{v * 100:.3g} percentage points" if bound else f"{v * 100:.3g} percent"
        # a bound of a dimensionless quantity to two digits: 0.0036, not 0.003554 (cold read of 2026-11-28, item B-G12)
        return f"{v:.2g}" if bound else f"{v:.4g}"
    if unit == "m":
        return f"{v * 1e6:.0f} micrometers" if abs(v) < 1e-3 else f"{v * 1e3:.2f} mm"
    if unit == "Pa":   # MPa from 1 MPa up, as the plots draw a modulus (until 2026-11-21: '90279.2 kPa')
        if abs(v) >= 1e6:
            return f"{v / 1e6:.2f} MPa"
        return grp(f"{v / 1e3:.1f} kPa") if abs(v) >= 1e3 else f"{v:.0f} Pa"
    if unit == "s" and abs(v) < 1:   # the time histories: milliseconds read better than 0.01318 s
        return f"{v * 1e3:.3g} ms"
    # four significant digits, never in exponent form: until 2026-11-28 a unit weight above 9,999 N/m³ read
    # '1.184e+04 N/m^3' on five density charts
    return grp(f"{v:.0f}" if abs(v) >= 1e4 else f"{v:.4g}") + " " + SI_WORDS.get(unit, unit)


def unit_phrase(unit, quantity):
    """How the download text names a column's SI unit: a dimensionless column has none to name, and a percent is
    stored as a fraction (until 2026-11-20 the text read 'relative density in none')."""
    if unit == "none":
        return " (a fraction of 1)" if "percent" in quantity.lower() else " (dimensionless)"
    return f" in {SI_WORDS.get(unit, unit)}"


def soil_phrase(code, span=True):
    """A soil family in plain words with its code, as in 'silica sand (SS)'. In body text the code carries its hover
    definition (`span`); a page title is plain text. A code without a plain name stays as it was ('all soil')."""
    if code in SOIL_SHORT:
        return f"{SOIL_SHORT[code]} ({term(code) if span else code})"
    return f"{code} soil"


def record_title(d, r):
    fam, state = state_of_row(d, r)
    tt, label = r["test_type"], r["test_label_printed"]
    soil = soil_phrase(r["soil_family"], span=False) if r["soil_family"] else "unnamed soil"
    if r["soil_family"] == "all":   # the family `all`, in the plural (cold read 4, E21: "all soil" in five density titles)
        soil = "all soils"
    if tt == "ds":
        psf = psf_of(r["loading"]) or psf_of(label)
        if psf:
            return f"Direct shear of {soil} at {psf * 47.880258980336 / 1000:.1f} kPa normal stress"
        return f"Direct shear of {soil}" + (f", {label}" if label else "")
    name = TYPE_NAME.get(tt, tt)
    if r["kind"] == "run-table" and label.isupper():   # a table caption printed in capitals (Table 5-T3): the figures
        # index's title of the table, whose case keeps acronyms (Codex's review: .capitalize() would write 'Lm')
        fig = d["runs"].get(r["experiment_id"], {}).get("meta", {}).get("figure_id", "")
        label = d["fig_by_id"].get(fig, {}).get("title_as_printed") or label
    bits = [soil]
    # the state, unless the printed label already names it ('RS soil, loose, Loose, Dr = 0.30' until 2026-11-21)
    if state and not state.startswith("state not") and state not in ("conflicting evidence", ALL_DENSITIES) and \
            state.split(" (")[0].lower() not in (label or "").lower():
        bits.append(state.split(" (")[0])
    if label and label.lower() not in (name.lower(),):
        bits.append(label)
    return f"{name}: " + ", ".join(bits)


def fig_ids(r):
    return tuple(t.strip() for t in r["evidence"].split(";") if t.strip() and t.strip()[0] in "FTW")


def family_of(d, r):
    """Single tests of the same type drawn from the same figures (the record's family)."""
    me = fig_ids(r)
    if not me or r["kind"] != "single":
        return [r]
    return [s for s in d["experiments"] if s["kind"] == "single" and s["test_type"] == r["test_type"] and fig_ids(s) == me]


def table_runs_of(d, r):
    """The rows of a printed table of drops (Table 5-T3) that concern a record, as [(run-table record id, run row)]: a
    run-table record's own runs, or the run whose `same_test_as` names a single record (tools/build_run_table.py)."""
    i = r["experiment_id"]
    if i in d["runs"]:
        return [(i, x) for x in d["runs"][i]["rows"]]
    return [(k, x) for k, v in sorted(d["runs"].items()) for x in v["rows"] if x.get("same_test_as") == i]


def num_text(s, spec, printed=None, unit=""):
    """A number of a run table formatted by `spec` (with its unit), or, when the cell is not a number, the site's word
    for it: *unreadable* where the printed value holds a `?` the readings could not read, *not yet extracted* where
    the readings agreed on no value; never a blank, and a pending cell never stops the build (Codex's review,
    2026-11-20)."""
    try:
        return format(float(s), spec) + (f" {unit}" if unit else "")
    except (TypeError, ValueError):
        return MISSING["unr"] if "?" in (s or "") + (printed or "") else MISSING["nye"]


def mdrop_phi(add, t53, r, aside):
    """The friction angle Table 5-T3 prints for a drop's bed: the value of a single drop, or the range over a table's drops
    (each drop's own value is in the record's data block)."""
    where = "Table 5-T3, printed 5-45, PDF 325"
    table_rec = r["kind"] == "run-table"
    q = ("friction angle of each bed" if table_rec
         else "friction angle printed for this bed" + (f" ({aside})" if aside else ""))
    vals = sorted({float(x["phi_deg"]) for _, x in t53 if re.fullmatch(r"\d+(?:\.\d+)?", x.get("phi_deg") or "")})
    if not vals:
        add("soil strength", q, "", "", where, "not yet extracted")
    elif table_rec:
        add("soil strength", q, (f"{vals[0]:g} degrees" if len(vals) == 1 else f"{vals[0]:g} to {vals[-1]:g} degrees")
            + " (each drop's value is in the table above)", "", where)
    else:
        k, x = t53[0]
        add("soil strength", q, f"{x['phi_deg']} degrees", f"{x['phi_deg']} Deg.",
            f"{where} (NASA Test No. {x['run_number']} of [{k}]({k}.qmd))")


# Test types in which a tool or a model loads a soil bed: their setup has a tool, a bin, a fill depth, a kind of loading
# and a rate. The other types (density measurement, grain size analysis, sonic modulus, triaxial compression) show only
# the apparatus rows that the index fills, since a fill depth or a start depth does not apply to them (cold read C6).
PENETRATION = ("lpt", "dpt", "imp", "mdrop", "drag")
# How a unit weight becomes a bulk density on the test pages: both are converted from the printed pounds per cubic foot
# (tools/to_si.py), so the bulk density is the unit weight divided by standard gravity, 9.80665 m/s², the g that defines
# the pound-force, and not by the report's g for Earth, 9.81456 m/s² (cold read A-S7: 16,180 N/m³ / 9.81456 is not
# 1,649.9 kg/m³; the two differ by 0.08 percent).
BULK_FROM_UNIT_WEIGHT = "the unit weight divided by standard gravity, 9.80665 m/s²"
# Which g does what, said once on every page that shows both values (round 4 of the site text, decided with Codex): the
# bulk density uses standard gravity, as for every unit weight of the data set; a simulation of the test uses the report's
# g for Earth, 32.2 ft/s² exactly (AM-68-1 Vol. I, glossary, printed 2-2, PDF 27). `{sim}` names what is simulated and
# `{g}` adds the value where the sentence does not follow it.
G_STANDARD, G_REPORT = 9.80665, 32.2 * 0.3048
GRAVITY_SENTENCE = ("Unit weights in this data set are converted to bulk density with standard gravity, 9.80665 m/s²; {sim} "
                    "uses the report's g{g}, and at a fixed {bed} mass the report's g gives a {bed} weight "
                    f"{(G_REPORT / G_STANDARD - 1) * 100:.3f} percent higher.")
G_REPORT_CITED = ", 9.81456 m/s² (32.2 ft/s², AM-68-1 Vol. I, glossary, printed 2-2, PDF 27)"


def whom_of(r):
    """What a simulation of a record reproduces: the test, or the tests of or behind the record."""
    return ("this test" if r["kind"] == "single" else "the tests of this record" if r["kind"] == "run-table" else
            "the tests behind this record")


# The soils whose apparent cohesion the report discusses (AM-68-1 Vol. I, printed 2-47, PDF 72: "the cinder soils"),
# The report lists RS, PS, RC2 and the scoria-marble mix RSM among the cinder soils (printed 2-47 and 2-66, PDF 72 and 91;
# Codex, 2026-11-28); LSM, scoria mixed with air-floated clay (Table 2-3, printed 2-16, PDF 41), is left out. The finding is worded from the passage and
# its footnote; "size effects" is glossed from printed 2-60, PDF 85 ("the size effect implied in the bearing capacity
# equation", the dependence of bearing strength on the diameter of the cylinder).
COHESION_SOILS = ("RS", "PS", "RC2", "RSM", "RSM-a", "RSM-b")
COHESION_FINDING = ("The report found that a cohesion of about 0.7 kPa (0.1 psi) is needed to explain some of the \"size "
                    "effects\" (how bearing strength changes with the diameter of the cylinder) seen in its load-penetration "
                    "tests on the scoria and pumice soils, while the apparent cohesion of its direct shear tests, about 50 "
                    "times larger, put into Terzaghi's bearing capacity equation, predicts more bearing strength than those "
                    "tests showed")


def plot_axes(d, r):
    """The quantities on the axes of the record's figure, lowercased, as (x, y) pairs: from series.json `panels`, else
    from the index's description of what the report gives ('unit weight vs relative density')."""
    obs = d["observations"].get(r["experiment_id"])
    if obs:
        return [(v["x_quantity"].lower(), v["y_quantity"].lower()) for _, v in sorted(obs["meta"].get("panels", {}).items())]
    out = []
    for part in (r["measured_channels"] or "").split(";"):
        if " vs " in part:
            y, x = part.split(" vs ", 1)
            out.append((x.strip().lower(), y.strip().lower()))
    return out


def axis_of(axes, pattern):
    """'horizontal' or 'vertical' when a quantity matching `pattern` is on an axis of the record's figure, else ''."""
    for x, y in axes:
        if re.search(pattern, x):
            return "horizontal"
        if re.search(pattern, y):
            return "vertical"
    return ""


def records_of(d, code, pred):
    """The records with data points (observations.csv) of the soil family `code` for which pred(row) holds, by id."""
    return sorted(s["experiment_id"] for s in d["experiments"]
                  if s["soil_family"] == code and s["experiment_id"] in d["observations"] and pred(s))


def mean_curve_ends_printed(meta, uw):
    """True when the two values of `uw` ('41.3 to 52.9', the index's unit weight of a density chart) are the values the
    chart prints at the ends of its mean curve: the middle one of the three labels at each end (the mean curve lies
    between its two limits), or the one label the page prints for converging lines (series.json `printed_labels`).
    False where the labels cannot tell (two labels at one end, as on Fig. A-27)."""
    labs = [s for s in (meta.get("printed_labels") or []) if re.match(r"\d", s)]
    vals = [float(re.match(r"\d+(?:\.\d+)?", s).group(0)) for s in labs]
    ends = nums(uw)
    if len(ends) != 2 or not vals:
        return False
    if all(("left" in s or "right" in s) for s in labs):
        left = sorted(v for s, v in zip(labs, vals) if "left" in s)
        right = sorted(v for s, v in zip(labs, vals) if "right" in s)
    else:
        left, right = sorted(vals)[:len(vals) // 2], sorted(vals)[len(vals) // 2:]
    mid = lambda side, v: bool(side) and ((len(side) == 3 and side[1] == v) or (len(set(side)) == 1 and side[0] == v))
    return mid(left, ends[0]) and mid(right, ends[1])


# The load-penetration tests whose start at the soil surface the report shows, though the index can only write the start
# depth 0 (column `start_depth_printed_in`), the same 0 it writes as an assumption for the other tests. Codex's fact check
# of round 2 (2026-11-28) found that the assumption wording was too broad; the transcriptions corpus/1968/pages/p0088.md
# to p0092.md and the scan of p0088 confirm: in AM-68-1 Vol. I, Figs. 2-35, 2-33 and 2-34 (printed 2-67, 2-64, 2-65;
# PDF 92, 89, 90) label curve A, LPT 73, 74 and 87, "Started at Soil Surface"; Fig. 2-32 (printed 2-63, PDF 88) has no
# such label, but plots LPT 93 from zero penetration beside LPT 52 and 53, started 1 and 2 inches below the surface, and
# the text (printed 2-61, PDF 86) says these tests were run "starting at the surface and one or two positions below the
# surface". The index has no column that could carry this, and data/ is not edited by hand, so the list lives here:
# record id -> (the value as printed, or "" when no label prints it; where the report shows it; how, for the page).
SURFACE_START = {
    "b68-lpt-073": ('curve A, "Started at Soil Surface"', "Vol. I Fig. 2-35, printed 2-67, PDF 92",
                    "Fig. 2-35 of the report labels this test's curve (curve A) \"Started at Soil Surface\""),
    "b68-lpt-074": ('curve A, "Started at Soil Surface"', "Vol. I Fig. 2-33, printed 2-64, PDF 89",
                    "Fig. 2-33 of the report labels this test's curve (curve A) \"Started at Soil Surface\""),
    "b68-lpt-087": ('curve A, "LPT Started at Soil Surface"', "Vol. I Fig. 2-34, printed 2-65, PDF 90",
                    "Fig. 2-34 of the report labels this test's curve (curve A) \"LPT Started at Soil Surface\""),
    "b68-lpt-093": ("", "Vol. I Fig. 2-32, printed 2-63, PDF 88; Vol. I text, printed 2-61, PDF 86",
                    "Fig. 2-32 of the report plots this test's curve from zero penetration, beside the curves of LPT 52 "
                    "and LPT 53, which start 25.4 mm and 50.8 mm (1 and 2 in) below the surface, and the report's text "
                    "says that these tests were run \"starting at the surface and one or two positions below the "
                    "surface\""),
}


def principal_ids(d, r):
    """The figure or table that a record is made from, when the evidence holds it: the table of a run-table record
    (runs.json `figure_id`), else an evidence id that the record id ends with ('b68-drag-f4-6b' -> F4-6b, 'b68-mdrop-t5-3-rs'
    -> T5-3). Empty when neither applies; a record with data points names the figure they were read off instead."""
    ids = fig_ids(r)
    own = (d["runs"].get(r["experiment_id"]) or {}).get("meta", {}).get("figure_id")
    if own in ids:
        return [own]
    return [t for t in ids if re.search(r"-" + re.escape(t.lower()) + r"(?:-|$)", r["experiment_id"])][:1]


# A setup row cites the pages that support it where the data say so (cold read 4, reader F, cut b; decided with Codex,
# 2026-11-28): the locators written inside the value ('(text 5-22)', '(Figs. 5-12, 5-13)', '(table)' for the record's
# own table), or the record's own table for a quantity that is a column of it. Until then every row of a record cited the
# record's whole evidence list, 37 entries in each of 10 rows on b68-mdrop-t5-3-rs. A record whose evidence holds more
# than SOURCE_LIST_MAX figures and tables points to its one Source pages section instead; a shorter list stays in the row.
SOURCE_LIST_MAX = 3
WORD_NUMBERS = {w: n for n, w in enumerate("one two three four five six seven eight nine ten".split(), 1)}
SOURCE_POINTER = "the pages listed under [Source pages](#source-pages)"
INLINE_LOCATOR = re.compile(r"\btext \d+-\d+|\bFigs?\. [A-Z]?\d+-\d+[a-z]?(?:(?:,| and| to) [A-Z]?\d+-\d+[a-z]?)*"
                            r"|\bTables? \d+-T?\d+|\(table\)")


def inline_where(d, r, value, own):
    """The locators written inside a setup value, as the row's citation ('Vol. I Figs. 5-12, 5-13; text, printed 5-22,
    PDF 302'), with '(table)' read as the record's own table `own`; '' when the value names none. A text page gets its PDF
    page from the record's evidence ('text 5-22 (PDF 302)')."""
    pdf = dict(re.findall(r"text (\S+) \(PDF (\d+)\)", r["evidence"] or ""))
    out = []
    for m in INLINE_LOCATOR.finditer(value or ""):
        t = m.group(0)
        t = (own or "") if t == "(table)" else (f"text, printed {t[5:]}, PDF {pdf[t[5:]]}" if t.startswith("text ")
                                                 and t[5:] in pdf else t)
        if t and t not in out:
            out.append(t)
    return ("Vol. I " + "; ".join(out)) if out else ""


# The loading of a record in SI for the value column; the printed text goes to the column "as printed" (cold read 4,
# reader F, item 12: '1/2 to 4 inch', '68.4 Lbs.' and '10 ft/s' stood in the value column). Covers every form of
# data/experiments/index.csv `loading` with a number, as of 2026-11-28: a drag depth range in inches with fractions, a
# moving mass M1 or a total model weight in pounds (a mass, printed as a weight), and the nominal drop velocities in ft/s.
# The note on Table 5-T3's velocities is said in words: the text of printed 5-44 has "teen" for ten, and Fig. 6-10
# (printed 6-15, PDF 373) lists the same nominal velocities, drop by drop, in fps.
LOADING_WORDS = {"(text 5-44, printed teen for ten; Fig. 6-10 gives fps)":
                 "(text 5-44, which misprints ten as \"teen\"; Fig. 6-10 lists the same nominal velocities, drop by drop, in fps)"}


def loading_si(s):
    """(the loading in SI, the printed fragments that were converted, joined by '; ')."""
    frac = lambda x: float(sum(Fraction(p) for p in x.split()))
    t, done = s or "", []
    def keep(m, out):
        done.append(m.group(0))
        return out
    for a, b in LOADING_WORDS.items():
        t = t.replace(a, b)
    t = re.sub(r"(\d+(?: \d+/\d+|/\d+)?) to (\d+(?: \d+/\d+|/\d+)?) inch\b",
               lambda m: keep(m, f"{frac(m.group(1)) * 25.4:g} to {frac(m.group(2)) * 25.4:g} mm"), t)
    t = re.sub(r"\b(M1 = |[Tt]otal [Mm]odel [Ww]eight )(\d+(?:\.\d+)?) [Ll]bs\.?",
               lambda m: keep(m, ("moving mass M1 = " if m.group(1).startswith("M1") else "total model mass ")
                              + f"{float(m.group(2)) * 0.45359237:.4g} kg"), t)
    t = re.sub(r"((?:V_v\s+)?)(\d+(?:\.\d+)?)(\s+and\s+(?:V_h\s+)?)(\d+(?:\.\d+)?)\s*ft/s",
               lambda m: keep(m, f"{m.group(1)}{float(m.group(2)) * 0.3048:.4g}{m.group(3)}{float(m.group(4)) * 0.3048:.4g} m/s"), t)
    return t, "; ".join(done)


def setup_rows(d, r):
    """The reproduce-this-test block: rows (group, quantity, value, as printed, where) and the list of the quantities
    shown as not reported. A row is shown only when its quantity applies to the record, by the record's kind as well as
    its test type (a single direct shear test and a failure envelope need different rows); a quantity that applies and
    is missing stays visible; a quantity that is an axis of the record's figure (relative density on a density chart,
    normal stress on a failure envelope) says so. The summary sentence of missing values counts exactly the rows shown as
    not reported (decided with Codex, 2026-11-28; cold read C6, A-F1, B-F1, B-F3)."""
    m = d["mat_by_no"].get(r["soil_no"])
    ev_fig = list(fig_ids(r))
    kind, tt, code = r["kind"], r["test_type"], r["soil_family"]
    single = kind == "single"
    def where_of(ids):
        """Figures and tables by volume and printed number: 'Vol. I Fig. 2-42, Fig. 2-44' (the bare ids 'F2-42, F2-44'
        until 2026-11-27); an id of neither volume's index is kept as it is."""
        v1 = [fig_label(t) for t in ids if t in d["fig_by_id"]]
        v2 = [fig_label(t) for t in ids if t in d["fig2_by_id"]]
        return "; ".join((["Vol. I " + ", ".join(v1)] if v1 else []) + (["Vol. II " + ", ".join(v2)] if v2 else [])
                         + [t for t in ids if t not in d["fig_by_id"] and t not in d["fig2_by_id"]])
    fig_cite = (where_of(ev_fig) if len(ev_fig) <= SOURCE_LIST_MAX else SOURCE_POINTER) if ev_fig else "the report's text"
    own_ids = principal_ids(d, r)
    own = where_of(own_ids)[len("Vol. I "):] if own_ids and own_ids[0] in d["fig_by_id"] else ""   # 'Fig. 4-6a'
    own_cite = ("Vol. I " + own) if own else fig_cite   # a quantity that is a column of the record's own table
    at = lambda v: inline_where(d, r, v, own) or fig_cite   # a row's citation: the locators in its value, else fig_cite
    obs = d["observations"].get(r["experiment_id"])
    dig_fig = (where_of([obs["meta"]["figure_id"]]) if obs and obs["meta"].get("figure_id") else "") or fig_cite
    axes = plot_axes(d, r)
    on_axis = lambda side, what: f"on the {side} axis of the report's figure: each data point has its own {what}"
    links = lambda ids: ", ".join(f"[{s}]({s}.qmd)" for s in ids)
    rows = []
    def add(group, q, value, printed, where, status="reported", essential=False):
        # `essential` is kept for the callers; every quantity shown as not reported counts in the summary sentence.
        # Where a value is missing, the last column names the place the report was searched, and says so (cold read C7).
        # the codes LPT and DPT of the index's descriptions get their hover definition ('LPT fixture', 'standard LPT
        # container'); the lookarounds keep a code already in a definition span from being wrapped twice
        coded = lambda s: re.sub(r"(?<![\w\[-])(LPT|DPT)(?![\w\]-])", lambda mm: term(mm.group(1)), s or "")
        printed = "" if (printed or "") == (value or "") else printed   # the same text: not a conversion
        value, where = coded(value), coded(where)
        if value:
            shown = value
        elif status == "not yet extracted":
            shown = MISSING["nye"]
        else:
            shown, where = MISSING["nr"], (f"not given in {where}" if where else "")
        rows.append([group, q, shown, printed or "", where])
    grain = tt in ("gs", "gs;dens")   # a grain size analysis: the state of a bed and the strength of the soil do not apply
    own_minmax = bool(re.search(r"gamma_min and gamma_max|minimum and maximum unit weight", r["measured_channels"] or ""))
    dr_axis = axis_of(axes, r"relative density|\bdr\b")
    uw_axis = axis_of(axes, r"unit weight|(?<!relative )\bdensity\b")
    chart = tt == "dens" and dr_axis and uw_axis   # a chart of unit weight against relative density
    # material
    if m:
        no = f"soil No. {m['soil_no']}"
        # the soil number is this data set's match unless the report prints it with the record (as the card says it)
        match = ("this data set's match by soil and state; the report prints no soil number with this record"
                 if r["soil_no_status"] == "inferred" else
                 "the report prints this soil number with the record" if r["soil_no_status"] == "reported" else "")
        desig = m["bendix_designation"] + (" (Inter.: the report's intermediate state of packing)" if "Inter." in m["bendix_designation"] else "")
        add("material", "soil", f"{no} of the report's soil table (Table 2-3): {desig}, {m['description_verbatim']}"
            + (f" ({match})" if match else ""), code, "Vol. I Table 2-3, printed 2-16, PDF 41")
        add("material", f"{define('D50')} of {no}", f"{m['mean_grain_size_mm']} mm", f"{m['mean_grain_size_mm']} mm", "Table 2-3")
        add("material", f"{define('Cu')} of {no}", m["uniformity_coeff"], m["uniformity_coeff"], "Table 2-3")
        add("material", f"{define('D95')} of {no}", f"{m['d95_mm']} mm", f"{m['d95_mm']} mm", "Table 2-3")
        add("material", f"fines of {no} (finer than 0.075 mm, the No. 200 sieve)",
            m["percent_passing_200"].replace("<", "under ").replace("%", " percent"), m["percent_passing_200"], "Table 2-3")
    else:
        add("material", "soil", f"{SOIL_NAMES[code]} ({term(code)})" if code in SOIL_NAMES else code, code,
            own_cite if r["kind"] == "run-table" else dig_fig,
            "reported" if code else "unknown")
    if not grain:
        # the soil family's grain size curve where this data set holds it (until 2026-11-28 the row said "not yet
        # extracted" also for the soils whose Volume II curve is a record of the data set)
        gs = records_of(d, code, lambda s: s["test_type"] == "gs")
        add("material", "grain size curve of the soil family", f"in record {links(gs)}" if gs else "",
            "", "Vol. II Appendix A; Vol. I Fig. 2-14 (family averages)",
            "reported" if gs else "not yet extracted")
    # state
    if not grain and not own_minmax:
        if dr_axis:
            add("state", define("Dr"), on_axis(dr_axis, "relative density"), "", dig_fig)
        else:
            # the printed D_r with the comparison against the printed unit weights where they disagree (cold read 5,
            # finding 1: the row gave 0 to 0.3 bare while the Data section computed 0.54 to 1.01)
            off = dr_off_printed(d, r) if r["dr_printed"] else None
            dr_val = r["dr_printed"]
            if off:
                lo_, hi_, n_ = off
                dr_val = (f"{r['dr_printed']} as printed. By the report's definition of relative density (Eq. 2-1, printed "
                          f"2-29, PDF 54), the printed unit {agree(n_, 'weight of the bed', 'weights of the beds')} (the "
                          "unit weight row) and the soil family's minimum and maximum unit weights of Fig. 2-17 give "
                          f"{dr_off_text(lo_, hi_)}. "
                          + ("The report found D_r from dynamic penetrometer readings taken on each bed after the drop "
                             "(printed 5-44, PDF 324) and does not explain the difference" if tt == "mdrop" else
                             "The report does not explain the difference")
                          + "; a simulation has to choose which of the two to match")
            add("state", define("Dr"), dr_val, r["dr_printed"], own_cite if r["kind"] == "run-table" else fig_cite,
                "reported" if r["dr_printed"] else "unknown")
    uw = r["unit_weight_printed_pcf"]
    said = []   # how a bulk density follows from a unit weight is said at the first row that shows both, once a page
    def uw_si(s):
        why = "" if said else f", {BULK_FROM_UNIT_WEIGHT}"
        said.append(1)
        return conv_text(s, "pcf", "N_m3", 0, "N/m³") + f" (bulk density {conv_text(s, 'pcf', 'kg_m3', 1, 'kg/m³')}{why})"
    if chart and uw:
        # Codex's fact check of 2026-11-28: the range of the index is the printed ends of the mean curve, said so
        lo, hi = [conv_text(f"{x:g}", "pcf", "N_m3", 0, "N/m³") for x in nums(uw)[:2]]
        ends = ("the ends of the mean curve" if obs and mean_curve_ends_printed(obs["meta"], uw) else "the ends of its curves")
        add("state", "unit weight", f"{on_axis(uw_axis, 'unit weight')}. At {ends} the chart prints {lo} at {term('Dr')} 0 "
            f"(the minimum unit weight) and {hi} at {term('Dr')} 1 (the maximum)", f"{uw} pcf", dig_fig)
    elif own_minmax and uw:
        add("state", "minimum and maximum unit weight (at relative density 0 and 1)", uw_si(uw), f"{uw} pcf", fig_cite)
    elif uw:
        add("state", "unit weight", uw_si(uw), f"{uw} pcf", own_cite if r["kind"] == "run-table" else fig_cite)
    elif uw_axis:
        add("state", "unit weight", on_axis(uw_axis, "unit weight"), "", dig_fig)
    elif m and not grain:
        add("state", "unit weight of the nominal soil state", grp(f"{m['unit_weight_N_m3']} N/m³ ({m['bulk_density_kg_m3']} "
            f"kg/m³ at relative density {m['relative_density']})"), "", "Table 2-3; the bed's own relative density may differ")
    elif not grain:
        add("state", "unit weight", "", "", fig_cite, "unknown")
    if not grain and not own_minmax and not chart:
        # the soil family's minimum and maximum unit weight: the average line of Fig. 2-17, a record of this data set
        mm_ = next((s for s in d["experiments"] if s["soil_family"] == code and s["test_type"] == "dens"
                    and (s["measured_channels"] or "").startswith("gamma_min and gamma_max")
                    and "F2-17" in fig_ids(s) and s["unit_weight_printed_pcf"]), None)
        add("state", "minimum and maximum unit weight of the soil family (relative density 0 and 1)",
            uw_si(mm_["unit_weight_printed_pcf"]) + f"; record [{mm_['experiment_id']}]({mm_['experiment_id']}.qmd)" if mm_ else "",
            f"{mm_['unit_weight_printed_pcf']} pcf" if mm_ else "",
            "Vol. I Fig. 2-17" if mm_ else "Vol. I Fig. 2-17; Vol. II Appendix A; for soil degraded by use, Vol. I Figs. 2-56 to 2-58",
            "reported" if mm_ else "not yet extracted")
    if tt == "mdrop" and kind == "run-table" and r["experiment_id"] in d["runs"]:
        # The soil table's values for the states of the drops' beds beside the beds' own (cold read 5, finding 7: the
        # difference was said only on the provenance page, in Claude's notes). 'RS Intermediate' is 'RS Inter.' in the
        # soil table (data/materials/materials.csv `bendix_designation`).
        seen, parts, denser = [], [], []
        for x in d["runs"][r["experiment_id"]]["rows"]:
            sp = (x.get("soil_printed") or "").replace("Intermediate", "Inter.")
            mt = next((v for v in d["mat_by_no"].values() if v["bendix_designation"] == sp), None)
            if not mt or sp in seen:
                continue
            seen.append(sp)
            mine = [y for y in d["runs"][r["experiment_id"]]["rows"] if y.get("soil_printed") == x.get("soil_printed")]
            g = sorted({y["gamma_pcf"] for y in mine}, key=float)
            ph = sorted({y["phi_deg"] for y in mine}, key=float)
            rng_ = lambda v: v[0] if len(v) == 1 else f"{v[0]} to {v[-1]}"
            g_si = [grp(f"{to_si(float(v), 'pcf', 'N_m3'):.0f}") for v in g]
            denser.append(float(g[0]) > float(mt["unit_weight_native"]))
            parts.append(f"soil No. {mt['soil_no']}, {mt['bendix_designation']}: relative density {mt['relative_density']}, "
                         f"unit weight {float(mt['unit_weight_N_m3']):,.0f} N/m³ ({mt['unit_weight_native']} pcf), friction angle "
                         f"{mt['friction_angle_deg']} degrees; the {len(mine)} {agree(len(mine), 'bed', 'beds')} printed as "
                         f"{esc(x['soil_printed'])} in Table 5-T3: unit weight {rng_(g_si)} N/m³ ({rng_(g)} pcf), friction angle "
                         f"{rng_(ph)} degrees")
        if parts:
            add("state", "the soil table's values for the soil states of these beds",
                "; ".join(parts) + "."
                + (" The beds of the drops are denser than the soil table's description of the same soil and state."
                   if all(denser) else ""), "", "Vol. I Table 2-3, printed 2-16, PDF 41; Table 5-T3")
    if tt in ("lpt", "dpt"):
        gp_axis = axis_of(axes, r"\bgp\b|peak deceleration")
        decel = tt == "dpt" and single and axis_of(axes, r"deceleration")
        if gp_axis:
            add("state", define("Gp"), on_axis(gp_axis, "reading"), "", dig_fig)
        elif decel and not r["gp_printed_g"]:
            # a dynamic penetrometer record: its reading is the peak of the plotted deceleration (the Data section)
            add("state", f"{define('Gp')} of the bed", "the peak of the plotted deceleration (see the Data section)"
                , "", dig_fig)
        else:
            add("state", f"{define('Gp')} of the bed", (r["gp_printed_g"] + " g") if r["gp_printed_g"] else "",
                (r["gp_printed_g"] + " g") if r["gp_printed_g"] else "", fig_cite + "; density read through the Fig. 2-55 correlation",
                "reported" if r["gp_printed_g"] else "not reported")
    add("state", "water content", "air dried: 0.2 to 0.3 percent water by weight, occasionally 0.6",
        "0.2 to 0.3%", "Vol. I text, printed 2-103, PDF 128 (all test soils)")
    # apparatus and loading, per test type and kind
    if tt == "ds":
        dia = inch_text(r["apparatus"]) if re.search(r"\d", r["apparatus"] or "") else r["apparatus"]
        dia = mm_text(dia)
        # Fig. C-5A credits three of its envelopes to an earlier Bendix report (cold read A-G3: the bare report number
        # read as a description of the apparatus)
        if "Bendix Report No. MM-65-2" in (dia or ""):   # the credit once in the cell (cold read of round 3)
            dia = (dia.replace(" (Bendix Report No. MM-65-2)", "") + "; Fig. C-5A credits these envelopes to Bendix Report "
                   "No. MM-65-2, an interim report of a lunar landing dynamics study")
        add("apparatus", "direct shear apparatus", dia, r["apparatus"], "Vol. I text, printed 2-40, PDF 65; Vol. I Fig. 2-20",
            "reported" if r["apparatus"] else "unknown")
        add("apparatus", "height of the soil specimen" if single else "height of the soil specimens", "", "", "", "not reported")
        psf = psf_of(r["loading"])
        sig_axis = axis_of(axes, r"normal stress|normal load")
        if single:
            add("loading", "normal stress (held constant during the test)", f"{psf * 47.880258980336 / 1000:.2f} kPa" if psf else "",
                f"{psf:.0f} psf" if psf else "", "legend of " + dig_fig, "reported" if psf else "unknown")
        elif sig_axis:
            # Codex's fact check of 2026-11-28: "Fig. C-5A plots the normal stresses; individual test setups are
            # unavailable", where no record of the individual tests exists (no `derived-from` relation)
            tests = [t.strip() for t in (r.get("relation_target") or "").split(";")
                     if t.strip() and r["relation"] == "derived-from"]
            add("loading", "normal stress of each test", f"on the {sig_axis} axis of the report's figure, one plotted symbol "
                "for each test" + ("; the individual tests are records of their own" if tests else
                                   "; this data set holds no record of the individual tests"), "", dig_fig)
        add("loading", "rate of shear displacement", r["rate_printed"] and re.sub(
            r"(\d+\.?\d*) in/min", lambda mm: f"{to_si(float(mm.group(1)), 'in_min', 'm_s') * 1000:.3f} mm/s", r["rate_printed"]),
            r["rate_printed"], "Vol. I text, printed 2-40, PDF 65", "reported" if r["rate_printed"] else "unknown")
    elif tt in PENETRATION:
        if r["apparatus"]:
            add("apparatus", "apparatus", r["apparatus"], "", at(r["apparatus"]))
        add("geometry", "tool that loads the soil", mm_text(inch_text(r["penetrator_printed"])), r["penetrator_printed"],
            at(r["penetrator_printed"]), "reported" if r["penetrator_printed"] else "unknown")
        bin_ = r["bin_printed_in"]
        # the standard LPT container (text 2-56: 18 in wide, 36 in long, 36 in deep, a glass front 18 in deep), only where
        # the test used it, or as the report's standard where an LPT test's bin is not stated; never for the larger
        # bins (54 by 36, 108 by 36 in), a 2 ft box, a mold or the calibration bins (Codex's review, 2026-11-19)
        std = "the standard LPT container is 18 by 36 in (0.457 by 0.914 m) and 36 in (0.914 m) deep (text 2-56, PDF 81)"
        b_norm = re.sub(r"\s+", " ", (bin_ or "").strip().lower())
        lpt_bin = ("; " + std if b_norm in ("18 by 36", "36 by 18", "lpt bin") else
                   "; " + std.replace("the standard", "the report's standard") + "; this test's bin is not stated"
                   if tt == "lpt" and not b_norm else "")
        # the drag bins are described once, in Section III (AM-68-1 Vol. I, printed 3-5, PDF 146)
        drag_bin = tt == "drag" and "false bottom" in (bin_ or "")
        # a size in words ('three feet by eight feet by two feet deep', the impact bed) in SI too (cold read 4, item 12)
        bin_n = re.sub(r"\b(one|two|three|four|five|six|seven|eight|nine|ten) feet\b",
                       lambda mm: f"{WORD_NUMBERS[mm.group(1)]} ft", bin_ or "")
        add("geometry", "soil bin or mold", mm_text(inch_text(bin_n)) if re.search(r"\d", bin_n) else bin_, bin_,
            ("Vol. I text, printed 3-5, PDF 146" if drag_bin else at(bin_)) + lpt_bin, "reported" if bin_ else "unknown")
        # a fill depth printed for some beds of the record ('RS intermediate beds 18 in thick', Table 5-T3's drops): that
        # value, and the other beds named as missing (Codex's review, 2026-11-20); otherwise not reported
        fd = re.search(r"([A-Za-z][A-Za-z ]*?) beds (\d+(?:\.\d+)?) in thick(?: \(([^)]*)\))?", bin_ or "")
        if fd:
            rest = re.search(r"depth of the ([A-Za-z ]+?) beds not printed", bin_ or "")
            add("geometry", "fill depth", f"{float(fd.group(2)) * 25.4:g} mm for the {fd.group(1)} beds"
                + (f"; *not reported* for the {rest.group(1)} beds" if rest else ""), f"{fd.group(2)} in", inline_where(d, r, fd.group(3) or "", own) or fig_cite)
        elif tt == "drag" and re.search(r"soil depth (\d+) to (\d+) in \(false bottom\)", bin_ or ""):
            # the drag bins' false bottom gives the depth range, not each bed's depth (AM-68-1 Vol. I, printed 3-5, PDF 146;
            # cold read 4, reader F, item 2: the row said "not reported" beside the range in the row above)
            lo, hi = re.search(r"soil depth (\d+) to (\d+) in", bin_).groups()
            add("geometry", "fill depth (the depth of soil in the bin)",
                f"{float(lo) * 25.4:g} to {float(hi) * 25.4:g} mm, the soil depths that the bin's false bottom provides; the "
                "depth of each run's bed is not printed", f"soil depths of {lo} to {hi} inches",
                "Vol. I text, printed 3-5, PDF 146")
        else:
            add("geometry", "fill depth (the depth of soil in the bin)", "", "", "", "not reported")
        lsi, lprinted = loading_si(r["loading"])
        add("loading", "kind of loading", lsi, lprinted,
            at(r["loading"]) + ("; Vol. I text, printed 3-5, PDF 146 (the carriage)" if drag_bin else ""),
            "reported" if r["loading"] else "unknown")
        if tt in DYNAMIC:   # the moving mass of an impact or a drop, printed as a weight in pounds
            mw = re.search(r"(?:M1|Weight)\s*=?\s*(\d+(?:\.\d+)?)\s*lbs?\b", r["loading"] or "", re.I)
            add("loading", "moving mass" if tt == "imp" else "model mass",
                f"{float(mw.group(1)) * 0.45359237:.4g} kg" if mw else "", f"{mw.group(1)} lb" if mw else "",
                (inline_where(d, r, r["loading"][mw.end():mw.end() + 14], own) if mw else "") or fig_cite,
                "reported" if mw else "not reported")
        if tt == "mdrop":
            # What a simulation of a drop needs beyond the bed and the touchdown state, and where the report has it or
            # that it does not (cold read 5, finding 4). Sources: corpus/1968/figures.csv rows F5-9, F5-10 and T-p302
            # (resolved); the footpad: qa/experiments-s3s5-b1/review.md, item 6, and the index rows of b68-imp-4 and
            # b68-imp-fs16. The 6.17 in footpad is the impact tests'; the report does not tie it to the model.
            add("apparatus", "mass properties and geometry of the model", MISSING["nye"] + ": the moments of inertia of the "
                "model and of its struts, the initial height of the center of gravity, the weight and center of gravity of "
                "the primary strut assembly, and the radius from the footpads to the model's centerline", "", "Vol. I unnumbered table, printed 5-22, PDF 302; Fig. 5-9, printed 5-15, PDF 295")
            add("apparatus", "load against stroke of the model's shock struts", MISSING["nye"] + ": the design load-stroke "
                "lines of the primary and secondary struts (Fig. 5-10); the text gives the tolerance of the struts' crush "
                "loads and the loads measured in drops", "",
                "Vol. I Fig. 5-10, printed 5-16, PDF 296; text, printed 5-17 and 5-18, PDF 297 and 298")
            # Codex's closing check: the text calls the model's pads round (printed 5-33, PDF 313); only size and mass
            # are missing
            rows.append(["geometry", "diameter and mass of the model's footpads (the pads are round: Vol. I text, printed "
                         "5-33, PDF 313)", MISSING["nr"] + " in Section V of "
                         "the report, which describes the model. The report's footpad impact tests used a 1/6-scale LM "
                         "footpad 156.7 mm (6.17 in) in diameter (record [b68-imp-4](b68-imp-4.qmd)), one sixth of the 0.940 m "
                         "(37 in) full-size footpad (record [b68-imp-fs16](b68-imp-fs16.qmd)); the report does not say that the "
                         "model's footpads are the same", "", "Vol. I text, printed 5-4, PDF 283"])
        if tt == "drag":
            # Cold read 5, finding 13: the bed placement and the footpad were missing from the drag setup. Sources:
            # corpus/1968/figures.csv rows F2-61 (the hopper, loose-bed placement), F3-10 (no pad dimensions; the pad can
            # be locked) and F4-4 (the symbols); Claude's notes of batch inventory-s3s5-b1 (setup-and-counts.md, "Not
            # found") for the pad's mass and profile and whether it was free to pitch: one AI reading, said so on the page.
            rows.append(["state", "how the bed was placed", MISSING["nr"] + " for the runs of this table. Fig. 2-61 shows the "
                         "hopper, with its gate, of the report's subscale drag tests", "",
                         "Vol. I Fig. 2-61, printed 2-105, PDF 130"])
            rows.append(["geometry", "mass and profile of the footpad, and whether it was free to pitch", MISSING["nr"] + " as "
                         "numbers. Fig. 3-10 draws the steel footpad on its strut, with ball-end push rods and an antiyaw "
                         "torque link, without dimensions, and the text on that page says that the pad can be locked; one AI "
                         "reading of Sections III and IV found no statement of whether the pad was locked or free to pitch "
                         "in the tabulated runs. Fig. 4-4 defines the pitch angle alpha and the other symbols of the table",
                         "", "Vol. I Fig. 3-10, printed 3-15, PDF 156; Fig. 4-4, printed 4-6, PDF 191"])
        sd = r["start_depth_printed_in"]
        if tt == "lpt":   # a drop, an impact and a drag run do not start from a depth (a drag run's depth d is in its table)
            # a start depth of 0 is this data set's assumption, not a printed value (Codex's fact check of 2026-11-28),
            # except for the tests of SURFACE_START, whose surface start the report shows (Codex's fact check of round 2);
            # the non-zero depths are the plotted embedment of the curve (LPT 52, 53, 75, 76, 88)
            if sd and sd != "0":
                add("loading", "depth below the soil surface at which the tool starts", fmt(float(sd) * 0.0254, 4) + " m",
                    sd + " in", fig_cite)
            elif sd == "0" and r["experiment_id"] in SURFACE_START:
                printed, where, how = SURFACE_START[r["experiment_id"]]
                add("loading", "depth below the soil surface at which the tool starts",
                    f"0 m, at the soil surface: {how}", printed, where)
            else:
                rows.append(["loading", "depth below the soil surface at which the tool starts", MISSING["nr"] + (
                    "; this data set assumes 0 m (the tool starting at the soil surface), but the report does not establish "
                    "where the tool first touched the soil" if sd == "0" else ""), "", ""])
    else:
        # a density measurement, a grain size analysis, a sonic modulus or a triaxial test: the apparatus rows the index
        # fills, and no missing row for a quantity of a loaded bed
        for q, v in (("apparatus or method", r["apparatus"]), ("tool", r["penetrator_printed"]),
                     ("mold or container", r["bin_printed_in"]), ("procedure or loading", r["loading"])):
            if v:
                add("apparatus", q, mm_text(inch_text(v)) if q == "tool" and re.search(r"\d", v) else v, "", fig_cite)
    rate = r["rate_printed"]
    if tt in DYNAMIC or tt == "drag":   # impact, touchdown and drag velocities, printed in ft/s ("fps") or in./sec.
        f = {"fps": 0.3048, "in./sec.": 0.0254, "in/s": 0.0254}
        # a range ('V_H 2.76 to 15.05 fps', the drag tables) has both ends converted, then a single value
        rate_si = re.sub(r"(-?\d+(?:\.\d+)?)(\s+to\s+)(-?\d+(?:\.\d+)?)\s*(fps|in\./sec\.|in/s)",
                         lambda m: f"{float(m.group(1)) * f[m.group(4)]:.4g}{m.group(2)}{float(m.group(3)) * f[m.group(4)]:.4g} m/s", rate or "")
        rate_si = re.sub(r"(-?\d+(?:\.\d+)?)\s*(fps|in\./sec\.|in/s)",
                         lambda m: f"{float(m.group(1)) * f[m.group(2)]:.4g} m/s", rate_si)
    elif re.search(r"\d", rate or "") and "in/min" in rate:
        rate_si = " ".join(fmt(to_si(float(x), "in_min", "m_s") * 1000.0, 3) if re.fullmatch(r"\d+\.?\d*", x) else x
                           for x in rate.replace(" in/min", "").split()) + " mm/s"
    else:
        rate_si = rate
    if tt in PENETRATION and tt != "dpt":   # a dynamic penetrometer falls freely from a printed height (apparatus row)
        add("loading", "rate of loading or motion", rate_si, rate, own_cite if r["kind"] == "run-table" else fig_cite,
            "reported" if rate else "unknown")
    t53 = table_runs_of(d, r) if tt == "mdrop" else []
    if tt == "mdrop" and r["kind"] != "run-table":   # the row above is the strut-load figure's inset; the table prints the
        # same velocities to one decimal less, and for NASA Test No. 2 a different Vh (Codex's review, 2026-11-19). A
        # run-table record shows each drop's velocities in its data block, and their range in the row above.
        q = ("touchdown velocities and time from release to touchdown, printed in the table of the detail correlation drops "
             "(the line above is the strut-load figure's inset)")
        if t53:
            k, x = t53[0]
            add("loading", q, f"{term('V_v')} {num_text(x['VV_m_s'], '.4g', x['VV_in_s'], 'm/s')}, "
                f"{term('V_h')} {num_text(x['Vh_m_s'], '.4g', x['Vh_in_s'], 'm/s')}; {term('tau')} {num_text(x['tau_s'], 'g', unit='s')}",
                f"V_v {x['VV_in_s']} In./Sec., V_h {x['Vh_in_s']} In./Sec., tau {x['tau_s']} Sec.",
                f"Table 5-T3, printed 5-45, PDF 325 (NASA Test No. {x['run_number']} of [{k}]({k}.qmd))")
        else:
            add("loading", q, "", "", "Table 5-T3, printed 5-45, PDF 325", "not yet extracted")
    if not grain:
        # round 4 (decided with Codex): where a bulk density is on the page, one sentence says which g does what
        # A drop of the 1/6-scale model stands for a landing on the Moon, so its page says that the report does not state
        # the gravity of the drops and what the scale factors imply (cold read 5, finding 6: the row read as reported while
        # the provenance page said "test gravity not stated"; Table 5-T1 in corpus/1968/figures.csv: full scale to model,
        # length 6, linear velocity 1.0, linear acceleration 1/6).
        moon = (". The report does not say under which gravity the drops were made. They were made in a laboratory on "
                "Earth, and the model's scale factors (Table 5-T1, each the ratio of full size to model: length 6, linear "
                "velocity 1, linear acceleration 1/6) fit a 1/6-scale model dropped at Earth's gravity that stands for a "
                "full-size landing at the Moon's gravity, about one sixth of Earth's" if tt == "mdrop" else "")
        add("loading", "acceleration of gravity", ("9.81456 m/s²: the report's value of Earth's gravity, 32.2 ft/s² (glossary), "
            "converted exactly" if moon else "9.81456 m/s²: the report's 32.2 ft/s² for Earth, where the tests were run, "
            "converted exactly") + moon
            + (f". {GRAVITY_SENTENCE.format(sim=f'a simulation of {whom_of(r)}', g='', bed='bed' if tt in PENETRATION else 'soil')}" if said else ""),
            "earth = 32.2 fps²", "Vol. I glossary, printed 2-2, PDF 27" + ("; Table 5-T1, printed 5-2, PDF 281" if moon else ""))
    # measured
    if not obs:   # a record with data points names its quantities in the plot caption and the data file (once a page)
        if tt == "drag" and own:
            # the drag tables' columns in words, with how the report read them (AM-68-1 Vol. I, printed 4-7, PDF 192; cold
            # read 4, reader F, item 18: "g_p" and "one midpoint reading per run" were not defined); the index's wording of
            # the same list is kept in data/experiments/index.csv `measured_channels`
            add("measured", "quantities that the report gives",
                f"per run ({own}): the horizontal velocity V_H, the drag load F_D, the vertical load F_V and the footpad "
                f"pitch angle alpha; the bed's dynamic penetrometer reading ({term('Gp')}, printed with a bar over the "
                "symbol), from which the report determined the bed's relative density D_r and unit weight gamma; and four "
                "columns derived from these. The report generally read the loads and the angle off each run's oscillograph "
                "recording at three positions of the footpad, over 1.016 m (40 in) of horizontal travel, and used the "
                "middle reading.",
                "", f"Vol. I {own}; text, printed 4-7, PDF 192")
        else:
            add("measured", "quantities that the report gives", r["measured_channels"], "", at(r["measured_channels"]),
                "reported" if r["measured_channels"] else "unknown")
    if tt == "ds" and single:   # the dilation gauge of one test; a failure envelope has none
        p2 = in_order([x for x in obs["rows"] if x["panel"] == "2"]) if obs else []
        if p2:
            y0, b0 = float(p2[0]["y_si"]), float(p2[0]["y_bound_si"])
            off = (f"An observation by the authors of this data set, not by the report: the first dilation value among the data "
                   f"points of this test is {si_quantity(y0, 'm')}, {'above' if y0 > 0 else 'below'} zero by more than the "
                   "reading bound of that point, so the gauge zero may have been set before the normal load was applied"
                   if abs(y0) > b0 else
                   "The first dilation value among the data points of this test is zero within the reading bound of that point")
            rows.append(["measured", "zero of the dilation gauge", f"{MISSING['nr']}. {off}", "", "lower panel of " + dig_fig])
        else:
            # no dilation points in this record (a test whose lower panel was not read): no panel is cited, since the
            # figure the points came from may have none (until 2026-11-27: 'FC-5A, lower panel')
            add("measured", "zero of the dilation gauge", "", "", "", "not reported")
    # strength of the soil, for context; not on a density chart or another density measurement, whose tests have no
    # strength input (cold read of round 3)
    if not grain and tt != "dens":
        # the soil family's friction angle against relative density where this data set holds it (Vol. I Fig. 2-23 first)
        phi = records_of(d, code, lambda s: s["test_type"] == "ds" and "friction angle" in (s["measured_channels"] or "")
                         and "relative density" in (s["measured_channels"] or ""))
        # the Vol. I Fig. 2-23 curve of the family is cited as that figure; another curve (Vol. II) by its record only
        phi23 = [s for s in phi if s.startswith("b68-ds-f2-23")][:1]
        phi = phi23 or phi[:1]
        phi_where = ("Vol. I Fig. 2-23 plots the friction angle against relative density" + (f" (record {links(phi23)})" if phi23 else "")
                     if phi23 or not phi else f"record {links(phi)} gives the friction angle against relative density")
        if m:
            # the soil table's values belong to the numbered soil in its nominal state, which is this record's own state only
            # where the report prints the soil number with the record (until 2026-11-27: 'friction angle at this density')
            nominal = f"soil No. {m['soil_no']} at its nominal relative density, {m['relative_density']}"
            add("soil strength", f"friction angle of {nominal} (the report's direct shear average)",
                f"{m['friction_angle_deg']} degrees", f"{m['friction_angle_deg']} deg", "Table 2-3; " + phi_where)
            if tt == "mdrop":   # the detail correlation drops print their bed's own angle (Codex's review, 2026-11-19)
                mdrop_phi(add, t53, r, "the line above is the soil's average at this density")
            est = ESTIMATED_MODULUS.get(m["soil_no"])
            add("soil strength", f"elastic modulus of {nominal}, "
                + ("at 27.6 kPa (4 psi) confining pressure: an estimate, since the report determined no modulus for this soil"
                   if est else "measured with sound waves at 27.6 kPa (4 psi) confining pressure"),
                f"{float(m['elastic_modulus_Pa']) / 1e6:.1f} MPa", f"{m['elastic_modulus_native']} {m['elastic_modulus_unit']}",
                f"Table 2-3 prints the value; Vol. II, printed {est[0]}, PDF {est[1]}, calls it an estimate" if est else
                "Table 2-3 (the measurements are in Vol. II Appendix B)")
        elif tt == "mdrop":   # a table of drops on beds of several states: the angles its rows print
            mdrop_phi(add, t53, r, "")
        elif not (tt == "ds" and "friction angle" in (r["measured_channels"] or "")):
            add("soil strength", "friction angle against relative density", f"in record {links(phi)}" if phi else "", "",
                "Vol. I Fig. 2-23" if phi23 or not phi else "Vol. II Appendix A", "reported" if phi else "not yet extracted")
        # worded from the report's own text and footnote (AM-68-1 Vol. I, printed 2-47, PDF 72): "some of the size
        # effects", not all of them; and the apparent cohesion of the direct shear tests "about 50 times greater" than
        # 0.1 psi (cold read T-G14: "about 50 times smaller" named no reference value). Round 4: the row keeps its
        # conclusion and is shown only for the soils the passage concerns (COHESION_SOILS).
        if code in COHESION_SOILS:
            rows.append(["soil strength", "apparent cohesion", f"{MISSING['nr']} as a soil property. {COHESION_FINDING}",
                         "", "Vol. I text, printed 2-47, PDF 72"])
    gaps = [q for _, q, v, _, _ in rows if v.startswith(MISSING["nr"])]
    return rows, gaps


def partial_gaps(rows):
    """The setup quantities the report gives only in part: a value shown with a missing piece ('457.2 mm for the RS
    intermediate beds; *not reported* for the loose beds', '... (diameter not printed in Section V)'). The note at the top
    of a record page names them beside the missing ones (cold read 4, reader F, item 4: the note counted 1 of 17 missing
    while two rows said "not printed"). The bin's depth and the loading's moving weight are rows of their own (fill depth,
    moving or model mass) and are counted there."""
    return [short_q(q) for _, q, v, _, _ in rows if not v.startswith(MISSING["nr"])
            and q not in ("soil bin or mold", "kind of loading")
            and (MISSING["nr"] in v or re.search(r"\bnot printed\b", v))]


def in_order(rows):
    """A panel's points in the order of the measurement: the drawn line's samples in drawing order (the file's order;
    `sequence` is each reading's own numbering), or, for a panel of plotted symbols only, by x, since the other
    reading's extra symbols are appended at the end of the file (Codex's review, 2026-11-19: a dilation "at the end"
    read from an appended symbol near zero shear)."""
    tr = [x for x in rows if x["point_kind"] in ("trace", "gridline")]
    return tr if tr else sorted([x for x in rows if x["point_kind"] == "marker"], key=lambda x: float(x["x_si"]))


def note_fragments(notes):
    """The fragments of several panel notes in panel order, each given once. A panel note may hold several sentences,
    one per line (`qa/<batch>/panel-map.csv`, from curves-s5-b1), so that panels sharing a sentence (the strut panels'
    sign convention, a time axis extrapolated past its last line) state it once; a note without line breaks is one
    fragment. No sentence is ever split by guessing (Codex's reviews, 2026-11-19: an abbreviation such as "Mt." or an
    initial would cut a sentence in two and lose a piece)."""
    return list(dict.fromkeys(f.strip() for n in notes for f in n.splitlines() if f.strip()))


def end_of(rows, series_id):
    """A series' end: its `last` feature (where the reader marked the drawn line's ink ending) when it lies at or beyond
    the last trace sample, else None (the caller takes the last sample in drawing order). On LPT 87 the end is a peak
    feature beyond the last trace sample, and the page had called an earlier sample the end (Codex's review)."""
    ser = [x for x in rows if x["series_id"] == series_id]
    tr = [x for x in ser if x["point_kind"] in ("trace", "gridline")]
    lasts = [x for x in ser if x["point_kind"] == "feature" and (x.get("note") or "").lower().lstrip().startswith("last")]
    if not lasts:
        # no `last` feature: a feature beyond the trace's last sample (LPT 87's end is its peak) is the drawn end
        beyond = [x for x in ser if x["point_kind"] == "feature" and tr and float(x["x_si"]) > float(tr[-1]["x_si"])]
        return max(beyond, key=lambda x: float(x["x_si"])) if beyond else None
    lf = max(lasts, key=lambda x: float(x["x_si"]))
    return lf if not tr or float(lf["x_si"]) >= float(tr[-1]["x_si"]) else None


# What explains a run table's bed densities where the comparison of bed_density_note finds them off the printed D_r,
# by record (cold read 4, reader F, items 1 and 3; Codex's answer of 2026-11-28, item 6, checked by Claude on the scans):
# the model-drop beds' cause is open; the drag beds' printed unit weight is the minimum measured for the soil of test
# SSD 1-1 (AM-68-1 Vol. I, Fig. 2-56, printed 2-95, PDF 120: SSD 1-1, unused soil, gamma min 41.1 and max 53.6 pcf).
BED_DENSITY_WHY = {
    "b68-mdrop-t5-3-rs": "The report does not say which minimum and maximum unit weights it used for these beds: it says "
                         "that it found D_r from dynamic penetrometer readings taken on each bed after the drop, through "
                         "the correlation of its Paragraph 2.7.1 (printed 5-44, PDF 324). The cause of the difference is not "
                         "known; this data set keeps the printed values.",
    "b68-drag-f4-6a": "The printed unit weight equals the minimum unit weight that Fig. 2-56 (printed 2-95, PDF 120) gives for "
                      "the red scoria of drag test SSD 1-1 (SSD: subscale drag; the runs of this table are numbered from 1-1), "
                      "labeled unused soil, that is, soil not yet used in a test; Fig. 2-56 gives its maximum as 53.6 pcf "
                      "(8,420 N/m³). Against those two values the printed unit weight is D_r 0, as printed.",
}


def dr_off_printed(d, r):
    """The relative densities that the report's definition (Eq. 2-1) gives for the printed unit weights of a record's
    beds, with the soil family's average minimum and maximum unit weights of Fig. 2-17, as (lowest, highest, number of
    beds), when any bed's value differs from its printed D_r by more than 0.1; else None. The beds are the record's own
    runs (runs.csv) or, for a single drop, its row of Table 5-T3 (table_runs_of). Cold read 5, finding 1: the model-drop
    page gave the printed D_r 0 to 0.3 in its first sentence and its setup table, with the comparison only further down
    (0.54 to 1.01); the first sentence and the setup row now carry it. Only the drops of Table 5-T3 on red scoria are
    affected as of 2026-11-28; the drag table b68-drag-f4-6a (D_r -0.02 against the printed 0) is within 0.1."""
    rows = ([x for _, x in table_runs_of(d, r)] if r["test_type"] == "mdrop" else
            d["runs"].get(r["experiment_id"], {}).get("rows", []))
    mm_ = next((s for s in d["experiments"] if s["soil_family"] == r["soil_family"] and s["test_type"] == "dens"
                and (s["measured_channels"] or "").startswith("gamma_min and gamma_max")
                and "F2-17" in fig_ids(s) and s["unit_weight_printed_pcf"]), None)
    lim = nums(mm_["unit_weight_printed_pcf"])[:2] if mm_ else []
    if len(lim) != 2 or not rows:
        return None
    lo, hi = lim
    calc, off = [], False
    for x in rows:
        try:
            dr, g = float(x["Dr"]), float(x["gamma_pcf"])
        except (KeyError, TypeError, ValueError):
            continue
        c = hi * (g - lo) / (g * (hi - lo))
        calc.append(c)
        off = off or abs(c - dr) > 0.1
    return (min(calc), max(calc), len(calc)) if off else None


def dr_off_text(lo, hi):
    return f"{lo:.2f}" if f"{lo:.2f}" == f"{hi:.2f}" else f"{lo:.2f} to {hi:.2f}"


def bed_density_note(d, r, rows):
    """A comparison made for this data set: the D_r that the report's definition gives for the printed unit weight of each
    bed, against the average minimum and maximum unit weights of the soil family (Fig. 2-17), where it differs from the
    printed D_r by more than 0.1 or falls below 0. Eq. 2-1 (AM-68-1 Vol. I, printed 2-29, PDF 54) with e = G gamma_w /
    gamma - 1 gives D_r = gamma_max (gamma - gamma_min) / (gamma (gamma_max - gamma_min)). '' when nothing differs."""
    mm_ = next((s for s in d["experiments"] if s["soil_family"] == r["soil_family"] and s["test_type"] == "dens"
                and (s["measured_channels"] or "").startswith("gamma_min and gamma_max")
                and "F2-17" in fig_ids(s) and s["unit_weight_printed_pcf"]), None)
    lim = nums(mm_["unit_weight_printed_pcf"])[:2] if mm_ else []
    if len(lim) != 2:
        return ""
    lo, hi = lim
    pairs, shown, beds = OrderedDict(), {}, Counter()   # printed D_r -> unit weights; a unit weight as printed ('53.0')
    for x in rows:
        try:
            dr, g = float(x["Dr"]), float(x["gamma_pcf"])
        except (KeyError, TypeError, ValueError):
            continue
        pairs.setdefault(dr, set()).add(g)
        shown[g] = x["gamma_pcf"].strip()
        beds[dr] += 1
    calc = lambda g: hi * (g - lo) / (g * (hi - lo))
    off = [(dr, sorted(gs)) for dr, gs in pairs.items() if any(abs(calc(g) - dr) > 0.1 or calc(g) < 0 for g in gs)]
    if not off:
        return ""
    nm = lambda pcf: f"{grp(f'{pcf * FACTORS[('pcf', 'N_m3')]:.0f}')} N/m³"
    rng = lambda vals, f: f(vals[0]) if len(vals) == 1 or f(vals[0]) == f(vals[-1]) else f"{f(vals[0])} to {f(vals[-1])}"
    one = "run" if r["test_type"] == "drag" else "bed"
    parts = [f"D_r {rng(gs, lambda g: f'{calc(g):.2f}')} for the {beds[dr]} {agree(beds[dr], one, one + 's')} printed as D_r "
             f"{dr:g} (unit weight {rng(gs, nm)}, {rng(gs, lambda g: shown[g])} pcf)" for dr, gs in off]
    return ("Relative density of the beds, a comparison made for this data set: the report's definition of relative density "
            "(Eq. 2-1, printed 2-29, PDF 54), written with unit weights, is D_r = gamma_max (gamma - gamma_min) / (gamma "
            "(gamma_max - gamma_min)). With the average minimum and maximum unit weights of this soil in Fig. 2-17, "
            f"{nm(lo)} and {nm(hi)} ({lo:g} and {hi:g} pcf; record [{mm_['experiment_id']}]({mm_['experiment_id']}.qmd)), "
            f"the printed unit weights give " + "; and ".join(parts) + ". " + BED_DENSITY_WHY.get(
                r["experiment_id"], "The report does not say which minimum and maximum unit weights it used for these beds; "
                "this data set keeps the printed values."))


# What the report says about repeated drops among the detail correlation drops (AM-68-1 Vol. I, printed 5-46, PDF 326),
# quoted by both AI readings of batch tables-s5-b1 (extractions/claude/tables-s5-b1/notes.md, item 6;
# extractions/codex/tables-s5-b1/notes.md). Cold read 5, finding 7: until 2026-11-28 the repeats were said only in
# Claude's notes on the provenance page. The nominal conditions are those of the text (printed 5-44, PDF 324) and Fig.
# 6-10 (printed 6-15, PDF 373): a vertical drop at 10 ft/s, or 5 ft/s vertical with 7 ft/s horizontal.
MDROP_REPEATS = {
    "b68-mdrop-t5-3-rs": ("NASA Test No. 4 was made as a duplicate of Test No. 1, and Test No. 3 as a duplicate of Test No. "
                          "2: \"These duplicate drops were made to check the repeatability of the test equipment and "
                          "procedure with due allowance for the slight variation of individual RS loose soil beds.\" Tests "
                          "No. 5 and 6 \"repeated the two test conditions on RS intermediate soil\" (AM-68-1 Vol. I, "
                          "printed 5-46, PDF 326). Each drop had a bed of its own, so a duplicate is a second physical "
                          "test under the same nominal conditions, not the same test printed twice."),
    "b68-mdrop-t5-3-ss": ("NASA Tests No. 7 and 8 repeated on loose silica sand the two test conditions of the drops on red "
                          "scoria in [b68-mdrop-t5-3-rs](b68-mdrop-t5-3-rs.qmd): a vertical drop at a nominal 3.048 m/s (10 "
                          "ft/s), and a drop at a nominal 1.524 m/s (5 ft/s) vertical and 2.134 m/s (7 ft/s) horizontal "
                          "(AM-68-1 Vol. I, printed 5-44 and 5-46, PDF 324 and 326)."),
}


def mdrop_related(d, r):
    """The Related tests section of a record of Table 5-T3 (the detail correlation drops): the repeated drops, and the
    drops that are records of their own with their time histories, with the touchdown velocities that those records take
    from the inset of a strut-load figure beside the table's (cold read 5, finding 7)."""
    i = r["experiment_id"]
    if r["test_type"] != "mdrop" or i not in d["runs"]:
        return []
    rows, meta = d["runs"][i]["rows"], d["runs"][i]["meta"]
    by_id = {s["experiment_id"]: s for s in d["experiments"]}
    items = [MDROP_REPEATS[i]] if i in MDROP_REPEATS else []
    linked = [x for x in rows if x.get("same_test_as") in by_id]
    for x in linked:
        s = by_id[x["same_test_as"]]
        ins = re.findall(r"(V[vh]) = (-?\d+(?:\.\d+)?)", s["rate_printed"] or "")
        inset = ", ".join(f"{'V_v' if k == 'Vv' else 'V_h'} {float(v) * 0.0254:.4g} m/s ({v} in/s)" for k, v in ins)
        table_ = (f"V_v {float(x['VV_in_s']) * 0.0254:.4g} m/s ({x['VV_in_s']} in/s), "
                  f"V_h {float(x['Vh_in_s']) * 0.0254:.4g} m/s ({x['Vh_in_s']} in/s)")
        # the strut-load figure of the drop, whose inset prints its velocities (corpus/1968/figures.csv: F5-25, F5-32)
        fig = next((f["id"] for f in d["figures"] if f["title_as_printed"].startswith("Strut Axial Load")
                    and f"(NASA Test No. {x['run_number']})" in f["title_as_printed"]), "")
        items.append(f"NASA Test No. {x['run_number']} (Bendix drop No. {x['bendix_drop_no']}) is also the record "
                     f"[{s['experiment_id']}]({s['experiment_id']}.qmd), which holds four of its time histories read off "
                     "Section V of the report: the footpad's penetration and the loads of three struts (Section V prints "
                     "more histories of each drop). That record takes the touchdown velocities from the inset of the drop's strut-load "
                     f"figure{' (' + fig_label(fig) + ')' if fig else ''}: {inset}, where this table prints {table_}."
                     if inset else
                     f"NASA Test No. {x['run_number']} is also the record [{s['experiment_id']}]({s['experiment_id']}.qmd), "
                     "which holds its time histories.")
    if meta.get("no_histories") and len(linked) < len(rows):
        items.append(f"The time histories of the {'other ' if linked else ''}drops of this record are "
                     f"{meta['no_histories']}.")
    if not items:
        return []
    b = ["## Related tests", "", "Repeated drops and other records of the same drops (when some tests tune a model and "
         "others check it, no test may be counted twice):", ""]
    b += [f"{k + 1}. {x}" for k, x in enumerate(items)]
    b.append("")
    return b


def missing_runs(rows):
    """Run numbers absent from a table numbered '1-1', '1-2', ...: the numbers between the first and the last that no row
    has (Fig. 4-6a prints no run 1-9; cold read 4, reader F, item 17)."""
    nums_ = [tuple(int(p) for p in x["run_number"].split("-")) for x in rows if re.fullmatch(r"\d+-\d+", x["run_number"] or "")]
    if not nums_ or len({a for a, _ in nums_}) != 1:
        return []
    a, have = nums_[0][0], {b for _, b in nums_}
    return [f"{a}-{n}" for n in range(min(have), max(have) + 1) if n not in have]


def run_table_section(d, r):
    """The data block of a run-table record: downloads, the check, and the runs in SI (D-050, roadmap 6b)."""
    i = r["experiment_id"]
    if i not in d["runs"]:
        return []
    rows, meta = d["runs"][i]["rows"], d["runs"][i]["meta"]
    b = ["## Data", ""]
    if r["test_type"] == "mdrop":   # Table 5-T3, the detail correlation drops (tools/build_run_table.py --family mdrop)
        b.append(f"Download: [runs.csv](../files/data/experiments/{i}/runs.csv) holds the {len(rows)} drops of this record, "
                 "one physical drop per row: every value the table prints for the drop, in SI units and as printed, and, "
                 "for a drop whose time histories the data set holds, the record id of those histories. "
                 f"[runs.json](../files/data/experiments/{i}/runs.json) gives the units, the conversion factors and how the "
                 "table was read.")
        b.append("")
        if meta.get("definitions"):
            b.append(meta["definitions"])
            b.append("")
        ar = meta.get("arithmetic", {})   # tools/check_mdrop_table.py: |V_v| against g tau, over the whole printed table
        if ar.get("vertical"):
            st = ar.get("standard") or {}
            fit_std = {x["run"]: x["fits"] for x in st.get("drops_detail", [])}
            # The table's other records (Table 5-T3 is split by soil family): the check covers the whole table, so each
            # drop is named with its record.
            rec_of = {x["run_number"]: k for k, v in sorted(d["runs"].items())
                      if v["meta"].get("figure_id") == meta.get("figure_id") for x in v["rows"]}
            others = sorted(set(rec_of.values()) - {i})
            det = sorted(ar.get("drops_detail", []), key=lambda x: int(x["run"]) if x["run"].isdigit() else 0)
            pct = lambda x: (abs(float(x["VV_in_s"])) / x["g_tau_in_s"] - 1) * 100
            far = [x for x in det if abs(pct(x)) > 1]
            # Until 2026-11-28 (cold read 4, reader F, item 11) the paragraph gave only counts of consistent drops and
            # said that the verdicts depend on the value of g, which holds for two drops only; the sizes are shown now.
            b.append("A check of the printed velocities, made for this data set (the report describes no such check): a "
                     "model that leaves the rig with no vertical velocity and falls freely for the time tau reaches the "
                     "vertical speed |V_v| = g tau. The table below compares the printed |V_v| with g tau for the "
                     f"{len(det)} drops of {fig_label(meta.get('figure_id', ''))}"
                     + (f" (the {len(rows)} of this record and the {len(det) - len(rows)} of "
                        + " and ".join(f"[{k}]({k}.qmd)" for k in others) + ")" if others else "")
                     + ", with the report's g for Earth, 9.81456 m/s² (32.2 ft/s², glossary, printed 2-2, PDF 27). A drop "
                     "is within rounding when |V_v| lies in the interval that g tau takes over the rounding of the printed "
                     "tau (printed to 0.001 s), allowing |V_v| its own rounding (printed to 0.1 in/s, 0.00254 m/s); the last "
                     "column gives the same verdict with standard gravity, 9.80665 m/s², 0.08 percent less."
                     + (" " + ("NASA Test No. " if len(far) == 1 else "NASA Tests No. ") + " and ".join(x["run"] for x in far)
                        + f" {'differs' if len(far) == 1 else 'differ'} by far more than any rounding or the choice of g."
                        if far else "")
                     + "".join(f" NASA Test No. {x['run']} lies just outside the rounding with either value of g."
                               for x in det if x not in far and not x["fits"] and not fit_std.get(x["run"]))
                     # printed 5-44 (PDF 324) names the input but not the formula (Codex's final fact check of phase 2,
                     # 2026-11-28; until then this sentence said the report gives no method)
                     + " The report says that it calculated the velocities from the time between the model's release and "
                     "its contact with the ground, measured with the model's x-direction accelerometer (AM-68-1 Vol. I, "
                     "printed 5-44, PDF 324), but it does not give the formula; agreement with g tau is therefore "
                     "consistent with free fall over that time but does not prove that the report computed |V_v| = g tau.")
            b.append("")
            yn = lambda v: "yes" if v else "no"
            # no "|" in a header or cell: it would split the pipe table
            b.append(table(["NASA Test No.", "record", "printed vertical speed, in SI (m/s)", "g tau (m/s)",
                            "printed speed minus g tau (percent of g tau)", "within rounding (report's g; standard g)"],
                           [[x["run"], f"[{rec_of[x['run']]}]({rec_of[x['run']]}.qmd)" if rec_of.get(x["run"], i) != i
                             else "this record", f"{abs(float(x['VV_in_s'])) * 0.0254:.3f}", f"{x['g_tau_in_s'] * 0.0254:.3f}",
                             f"{pct(x):+.1f}", f"{yn(x['fits'])}; {yn(fit_std.get(x['run']))}"] for x in det],
                           num_cols=["printed vertical speed, in SI (m/s)", "g tau (m/s)",
                                     "printed speed minus g tau (percent of g tau)"]))
            b.append("")
        dens = bed_density_note(d, r, rows)
        if dens:
            b += [dens, ""]
        # the drops whose time histories are records of their own: under Related tests (mdrop_related), since 2026-11-28
        printed_of = {"VV_m_s": "VV_in_s", "Vh_m_s": "Vh_in_s", "bulk_density_kg_m3": "gamma_pcf"}   # the column it came from
        num = lambda x, k: num_text(x.get(k), ".4g", x.get(printed_of.get(k, k)))
        asis = lambda x, k: num_text(x.get(k), "g")   # a number kept as printed ('.298'), shown as 0.298
        # seven columns, as many as the text column shows without scrolling sideways (the drag table's count)
        tbl = [[f"{x['run_number']} ({x['bendix_drop_no']})", f"{x['soil_printed']} ({asis(x, 'Dr')})", num(x, "VV_m_s"),
                num(x, "Vh_m_s"), asis(x, "tau_s"), num(x, "bulk_density_kg_m3"), x["phi_deg"]] for x in rows]
        b.append(table(["NASA Test No. (Bendix drop No.)", f"bed as printed ({term('Dr')})", f"{term('V_v')} (m/s)",
                        f"{term('V_h')} (m/s)", f"{term('tau')} (s)", "bulk density (kg/m³)", f"{term('phi')} (deg)"], tbl))
        b.append("")
        return b
    gone = missing_runs(rows)
    b.append(f"Download: [runs.csv](../files/data/experiments/{i}/runs.csv) holds the {len(rows)} runs of this table, one "
             "physical test per row: every value the table prints for the run, in SI units and as printed, including the "
             "four columns the report derived from the measurements, and the findings of the check described below. "
             f"[runs.json](../files/data/experiments/{i}/runs.json) gives the units, the conversion factors and how the "
             "table was read."
             + (f" The table numbers its runs {rows[0]['run_number']} to {rows[-1]['run_number']} and prints no run "
                + " or ".join(gone) + "; it gives no reason." if gone else ""))
    b.append("")
    f = meta.get("arithmetic", {}).get("factor") or {}
    # tools/check_drag_table.py: (1) V_H/sqrt(d g) recomputed with standard gravity; (2) the two pressure columns, whose
    # ratio is d gamma, against one common factor; (3) the areas each run implies, as heuristic flags, more than
    # DRAG_AREA_FLAG percent from the median of a group (the tool's 0.85 and 1.15). Until 2026-11-28 the second finding was
    # given as "one common factor of 0.9738 to 0.9763 on that ratio", which cold readers could not decode (cold read 4,
    # reader F, item 15), and the threshold was only in the tool's report.
    kn = FACTORS[("pcf", "N_m3")] / 1000   # pcf to kN/m^3: SI first, the report's pcf in parentheses
    if f.get("common"):
        g_lo, g_hi = f["effective_gamma_pcf"]
        arith = (f"Second, the columns F_D/A_ft and F_D/(d gamma A_ft) (read as psi and as a pure number; the table prints "
                 "no unit for them): for each run, the first divided by the second should equal d gamma. One range of "
                 f"unit weights, {g_lo * kn:.3f} to {g_hi * kn:.3f} kN/m³ ({g_lo:.2f} to {g_hi:.2f} pcf), fits every run "
                 "within the rounding of the printed numbers, while the table prints "
                 f"{f['printed_gamma_pcf'] * kn:.3f} kN/m³ ({f['printed_gamma_pcf']:g} pcf): the two columns agree with "
                 "each other if the authors used that lower unit weight. The report does not show which input differs. ")
    elif f:
        arith = (f"Second, the columns F_D/A_ft and F_D/(d gamma A_ft), whose ratio should be d gamma: the runs fit no "
                 f"single common factor, and the runs outside the median factor ({f['used']:.4f}) are named in `check`. ")
    else:
        arith = ""
    diam = sorted({x["D_m"] for x in rows if x.get("D_m")})
    b.append("The table prints four columns derived from the measurements: F_D/(d gamma A_ft), V_H/sqrt(d g), F_D/A_ft "
             "and F_V/A_pt. The report defines the two areas only by name (A_ft the total horizontal frontal area, A_pt the "
             "vertical frontal area of the footpad, Fig. 4-4); the depth d is measured from the soil surface to the bottom of "
             "the pad at zero pitch.")
    b.append("")
    b.append("A check of the derived columns, made for this data set (the report describes no such check), compares "
             "three things. First, V_H/sqrt(d g), recomputed from the printed V_H and d, against the printed value; a run "
             "outside the rounding of the printed value is marked \"off\". The check uses standard gravity, 9.80665 m/s²; "
             "the report's 32.2 ft/s² would change the recomputed value by 0.04 percent, far less than the rounding of the "
             "printed column. " + arith
             + "Third, the areas each run implies (F_D divided by F_D/A_ft gives A_ft, F_V divided by F_V/A_pt gives A_pt), "
             "each compared with the median of a group of runs: for A_pt, the runs with the same footpad diameter "
             + (f"(here all runs, D {float(diam[0]) * 1000:g} mm)" if len(diam) == 1 else "D")
             + "; for A_ft, the runs with the same diameter and depth, in groups of three runs or more (a run in a "
             "smaller group is not checked for A_ft). A run is flagged "
             f"when the whole rounding interval of its area lies more than {DRAG_AREA_FLAG} percent from the median. The "
             "areas also depend on the pad's pitch, which the check does not model, so a flag marks a place to look, not "
             "an error. The last column of the table below names the findings for each run; the column `check` of "
             "runs.csv gives the numbers.")
    b.append("")
    dens = bed_density_note(d, r, rows)
    if dens:
        b += [dens, ""]
    num = lambda x, k, f: (f"{float(x[k]) * f:.3g}" if x.get(k) else "")
    # each finding of `check` in a few words (the fragments tools/check_drag_table.py writes, joined by "; ")
    finding = lambda c: ("V_H/sqrt(d g) off" if c.startswith("VH/sqrt") else "A_ft flagged" if c.startswith("implied A_ft")
                         else "A_pt flagged" if c.startswith("implied A_pt") else "other: see runs.csv")
    tbl = [[x["run_number"], num(x, "d_m", 1000), num(x, "VH_m_s", 1), num(x, "FD_N", 1), num(x, "FV_N", 1), x.get("alpha_deg", ""),
            "; ".join(dict.fromkeys(finding(c.strip()) for c in x["check"].split(";") if c.strip())) if x.get("check") else ""]
           for x in rows]
    b.append(table(["run", "depth d (mm)", "velocity V_H (m/s)", "drag load F_D (N)", "vertical load F_V (N)", "pitch angle (deg)",
                    "findings of the check"], tbl))
    b.append("")
    return b


DRAG_AREA_FLAG = 15   # percent; tools/check_drag_table.py flags an area outside 0.85 to 1.15 times its group's median


def short_q(q):
    """A quantity's name without its parenthesis: 'dilation (normal displacement; positive up)' -> 'dilation' (the
    data-file text keeps the whole name)."""
    return q.split(" (")[0]


def is_density_chart(r, rows):
    """A chart of unit weight against relative density of Volume II, Appendix A: the report's mean curve and its two 95
    percent confidence limits, read as the series `mean`, `lower` and `upper` (the seven `b68-dens-fa-*` records)."""
    return r["test_type"] == "dens" and {x["series_id"] for x in rows} == {"lower", "mean", "upper"}


# How the density charts name their limit curves. On the seven density charts of Volume II, Appendix A, the series
# `lower` is the curve drawn lowest on the printed chart, whose unit-weight axis increases downward, so `lower` holds the
# largest unit weights (found 2026-11-27, confirmed by Codex's fact check of 2026-11-28 on all seven charts).
# Named by meaning first (cold read of round 3: "upper" and "lower" read as larger and smaller).
DENSITY_SERIES = ("In the data file, the 95 percent confidence limit with the smaller unit weights is the series `upper` "
                  "and the limit with the larger unit weights is `lower`: the names give each curve's place on the "
                  "printed chart, whose unit-weight axis increases downward.")


def mean_label_at(meta, side):
    """The unit weight (pcf) that a density chart prints at the `side` ('left': Dr 0, 'right': Dr 1) end of its mean
    curve: the middle one of three labels at that end (the mean curve lies between its two limits), or the one label
    printed for converging lines; None where the labels cannot tell (two labels at one end, as at the left end of Fig.
    A-27). The same reading of series.json `printed_labels` as mean_curve_ends_printed."""
    labs = [s for s in (meta.get("printed_labels") or []) if re.match(r"\d", s)]
    vals = [float(re.match(r"\d+(?:\.\d+)?", s).group(0)) for s in labs]
    if not vals:
        return None
    if all(("left" in s or "right" in s) for s in labs):
        one = sorted(v for s, v in zip(labs, vals) if side in s)
    else:
        one = sorted(vals)[:len(vals) // 2] if side == "left" else sorted(vals)[len(vals) // 2:]
    return one[1] if len(one) == 3 else one[0] if one and len(set(one)) == 1 else None


def mean_end_excluded(meta, panel="1"):
    """True when the review excluded an end point (a `feature` row) of the mean curve in both AI readings, from the
    decision rows of the record's batch (qa/<batch>/decisions-<figure>-p<panel>.csv). On Figs. A-19, A-23 and A-27 of
    Volume II both readings' end points lay off the drawn line, at the frame (blind adjudication items 040 and 047 of
    qa/adjudication-2026-10-15, and the rows of qa/curves-appa-b3/decisions-FA-19-p1.csv)."""
    path = ROOT / "qa" / meta.get("batch", "") / f"decisions-{meta.get('figure_id', '')}-p{panel}.csv"
    if not meta.get("batch") or not path.exists():
        return False
    gone = {}
    for x in read_csv(path.relative_to(ROOT).as_posix()):
        if x["series_id"] == "mean" and x["point_kind"] == "feature" and x["status"] == "excluded":
            gone.setdefault(x["sequence"], set()).add(x["source"].split("-")[0])
    return any({"claude", "codex"} <= v for v in gone.values())


def is_envelope_with_symbols(r, rows, meta):
    """A failure envelope whose figure marks the tests it was drawn from with plotted symbols (`marker` rows): a direct
    shear record that is not one test, with normal stress on the horizontal axis."""
    pm = (meta.get("panels") or {}).get("1", {})
    return (r["test_type"] == "ds" and r["kind"] != "single" and "normal stress" in pm.get("x_quantity", "")
            and any(x["point_kind"] == "marker" for x in rows))


def envelope_contents(r, rows, meta):
    """What a failure envelope record holds, for the opening of its page (cold read of round 3, item A-2: "say at the top
    what the record contains"): the figure's plotted symbols, one per test, the points along the drawn envelope, and the
    friction angle that the figure prints beside the envelope. The angle is series.json `printed_labels` (one label in
    degrees), given only when both AI readings' notes in the index name the same value: on Fig. C-2A the two notes give
    the two printed angles to different envelopes (the legend's symbols appear swapped), so no angle is shown there."""
    if not is_envelope_with_symbols(r, rows, meta):
        return ""
    n_m = sum(1 for x in rows if x["point_kind"] == "marker")
    out = (f"The record holds the figure's {n_m} plotted {agree(n_m, 'symbol', 'symbols')}, "
           f"{'one test' if n_m == 1 else 'each one test'} at its own normal stress, and {len(rows) - n_m} "
           f"{agree(len(rows) - n_m, 'point', 'points')} along the drawn envelope.")
    degs = [m.group(1) for s in (meta.get("printed_labels") or []) for m in [re.match(r"(\d+(?:\.\d+)?)\s*°", s)] if m]
    both = lambda v: all(re.search(rf"(?<![\d.]){re.escape(v)}(?![\d])", r[c] or "") for c in ("notes_claude", "notes_codex"))
    if len(degs) == 1 and both(degs[0]):
        out += f" The figure prints the friction angle of this envelope as {degs[0]} degrees."
    return out


def data_section(d, r):
    """The data block of a record page: plot, key values, the data file, the reading bounds, the link to the scan
    check. The counts of agreement are said once, in the note at the top of the page (reading_account), and the reading
    bound is defined there; this block uses the term bare (round 2 of the site text revision, 2026-11-28)."""
    i = r["experiment_id"]
    obs = d["observations"].get(i)
    if not obs:
        return [], None
    rows, meta = obs["rows"], obs["meta"]
    fig_id = meta.get("figure_id", "")
    panels = meta.get("panels", {})
    figs = meta.get("figures") or [fig_id]   # a record from several figures links each figure's check
    dens = is_density_chart(r, rows)
    by_panel = sorted(panels.items(), key=lambda kv: int(kv[0]))
    b = ["## Data", ""]
    if i in d["plots"]:
        # one x quantity for all panels (the usual figure), or each panel named (a record from several figures)
        xs = list(dict.fromkeys(v["x_quantity"] for _, v in by_panel))
        # a density chart's unit weight without the parenthesis "(minimum at Dr 0 to maximum at Dr 1.0)" of series.json,
        # which the opening sentence already explains (cold read of round 3)
        yq_ = (lambda q: short_q(q)) if dens else (lambda q: q)
        what = (f"{' and '.join(yq_(v['y_quantity']) for _, v in by_panel)} against {xs[0]}" if len(xs) == 1 else
                "; ".join(f"{yq_(v['y_quantity'])} against {v['x_quantity']}" for _, v in by_panel))
        # the gray curves are the other records read off the same figure, as the plot cache groups them. One visible
        # caption; the image's alternative text is a short description, not a copy of the caption (cold read C5). The
        # reading bound is defined here, its first use on the page since round 4 (the note at the top no longer says it).
        cap = (f"{what[:1].upper() + what[1:]}, in SI units. Red: this record"
               + (f"; gray: the other records read off {fig_label(fig_id)}" if plot_companions(d, i) else "") + ". "
               + ("The three red curves are the report's mean curve and its two 95 percent confidence limits. " if dens else "")
               + f"Error bars on the red points: reading bounds ({BOUND_SHORT}). " + marker_legend(d, i))
        alt = f"Plot of {what} for record {i}".replace('"', "'")
        b.append(f'![{cap.strip()}](../{IMG_PLOTS}/{i}.png){{.lightbox fig-alt="{alt}"}}')
        b.append("")
    # key values from panel 1 traces (or markers)
    # file order is drawing order; `sequence` is each reading's own numbering (Codex's review, 2026-11-19)
    p1 = [x for x in rows if x["panel"] == min(panels)]
    tr = in_order(p1)
    pm = panels[min(panels)]
    sentences = []
    yq, xq = short_q(pm["y_quantity"]), short_q(pm["x_quantity"])
    val = lambda x, ax: si_quantity(float(x[f"{ax}_si"]), pm[f"{ax}_unit_si"], pm[f"{ax}_quantity"])
    pk = None
    if dens:
        # a density chart: the ends of the mean curve, and which limit curve is which (cold read B-F1, B-F2: the page
        # gave the largest unit weight, on a limit curve, beside the mean curve's printed ends, without saying so)
        mean = sorted((x for x in p1 if x["series_id"] == "mean"), key=lambda x: float(x["x_si"]))
        x0, x1 = abs(float(mean[0]["x_si"])), float(mean[-1]["x_si"])
        # Codex's fact check of round 2: on Figs. A-23 and A-27 the retained points of the mean curve stop at Dr 0.90 (and
        # on Fig. A-19 start at Dr 0.10), because the review excluded both readings' end points; the page says so, calls
        # the end value the largest (smallest) of the retained readings, and gives the value the chart prints at Dr 1 (0)
        short = [side for side, gap in (("left", x0 > 0.01), ("right", x1 < 0.99)) if gap]
        if not short:
            # the printed labels at the ends of the mean curve are given in the setup table's unit-weight row (setup_rows,
            # when mean_curve_ends_printed); one sentence says which value is which (cold read of round 3, item B-1)
            uw = r["unit_weight_printed_pcf"]
            printed = bool(uw) and mean_curve_ends_printed(meta, uw)
            sentences.append(f"Read off the drawn line, the mean curve (series `mean`) runs from {val(mean[0], 'y')} at "
                             f"{term('Dr')} {x0:.2f} to {val(mean[-1], 'y')} at {term('Dr')} {x1:.2f}"
                             + ("; these values follow the drawn line, while at its two ends the values that the chart "
                                "prints (row \"unit weight\" of the setup table) are the report's own numbers for the "
                                "minimum and maximum unit weight and take precedence there. " if printed else ". ")
                             + DENSITY_SERIES)
        else:
            # "retained points", not "retained readings": on these pages an AI reading is the whole set of points that
            # one AI system read off the figure
            ends = {"left": (mean[0], "smallest", "0.00", "start"), "right": (mean[-1], "largest", "1.00", "stop")}
            at = lambda side: f"{val(ends[side][0], 'y')} at {term('Dr')} {abs(float(ends[side][0]['x_si'])):.2f}"
            excl = mean_end_excluded(obs["meta"])
            text = (f"Read off the figure, the retained points of the mean curve (series `mean`) run from {at('left')} to "
                    f"{at('right')}; " + " and ".join(f"{val(ends[side][0], 'y')} is the {ends[side][1]} unit weight among "
                                                     "the retained points" for side in short) + ".")
            for side in short:
                lab = mean_label_at(obs["meta"], side)
                text += (f" The retained points {ends[side][3]} at {term('Dr')} {abs(float(ends[side][0]['x_si'])):.2f}"
                         + (": at that end of the drawn curve, two AI reviewers found the points of both AI readings "
                            "off the drawn line, and the points were excluded" if excl else "") + "."
                         + (f" The chart labels the mean curve at {term('Dr')} {ends[side][2]} as {lab:g} pcf "
                            f"({conv_text(f'{lab:g}', 'pcf', 'N_m3', 0, 'N/m³')}; {fig_cite(d, fig_id)})."
                            if lab is not None else ""))
            sentences.append(text + " " + DENSITY_SERIES)
    elif tr and not is_envelope_with_symbols(r, rows, meta):   # an envelope's contents are said in the opening (round 4)
        # the highest point is read where it was digitized: a feature (a marked peak, or a last point above every sample)
        # as well as the line's samples, which pass beside a sharp apex (Codex's review, 2026-11-19: 272.4 against the
        # agreed peak of 284.6 m/s^2). Until 2026-11-28 only `peak` features counted, so on a curve whose `last` feature
        # lay above every sample the page named a lower point the largest.
        feats = [x for x in p1 if x["point_kind"] == "feature"]
        pk = max(tr + feats, key=lambda x: float(x["y_si"]))
        own = lambda xs: in_order([x for x in xs if x["series_id"] == pk["series_id"]])
        end = end_of(p1, pk["series_id"]) or (own(p1) or tr)[-1]
        drawn = any(x["point_kind"] in ("trace", "gridline") for x in p1)
        n_curves = len({x["series_id"] for x in tr})
        # the same point when the highest point and the end are one row, or two readings of one place that differ by less
        # than their reading bounds (b68-ds-fc-5a-dr48: the two readings' right ends of the line, 139.4 and 138.9 kPa,
        # were given as a peak and an end; cold read A-F2)
        near = lambda a, e, ax: abs(float(a[f"{ax}_si"]) - float(e[f"{ax}_si"])) <= float(a[f"{ax}_bound_si"] or 0) + float(e[f"{ax}_bound_si"] or 0)
        same = pk is end or (pk["series_id"] == end["series_id"] and near(pk, end, "x") and near(pk, end, "y"))
        curve = ("the drawn curve" if n_curves == 1 else f"the {n_curves} drawn curves") if drawn else "the plotted symbols"
        named = f" (on the curve `{pk['series_id']}`)" if drawn and n_curves > 1 else ""
        head = f"The highest point of {curve}{named} has a {yq} of {val(pk, 'y')}, at a {xq} of {val(pk, 'x')}"
        if same:
            sentences.append(head + (f"; it is also the last point of {'the' if n_curves == 1 else 'that'} curve." if drawn else
                                     f"; it is also the plotted symbol with the largest {xq}."))
        else:
            last = (f"The last point of {'the' if n_curves == 1 else 'that'} curve" if drawn else
                    f"The plotted symbol with the largest {xq}" + ("" if n_curves == 1 else " in the same series"))
            sentences.append(f"{head}. {last} has a {yq} of {val(end, 'y')}, at a {xq} of {val(end, 'x')}.")
        for p, v in by_panel:
            if p == min(panels) or v.get("relation"):   # a panel that re-plots another adds no end value of its own
                continue
            pr = [x for x in rows if x["panel"] == p]
            pp = in_order([x for x in pr if x["series_id"] == pk["series_id"]]) or in_order(pr)
            if pp:
                lp = end_of(pr, pk["series_id"]) or pp[-1]
                q = v["y_quantity"].split(" (")[0]   # keeps "strut No. 3"
                sentences.append(f"The plot of {q} ends at {si_quantity(float(lp['y_si']), v['y_unit_si'], v['y_quantity'])}.")
    if sentences:
        b.append(" ".join(sentences))
        b.append("")
    fig_of = lambda v: f" (Fig. {v['figure_id'][1:]})" if v.get("figure_id") else ""   # set on a record from several figures
    # a quantity name of series.json that holds the code Dr gets the code's hover definition in body text
    coded = lambda q: re.sub(r"\bDr\b", lambda _: term("Dr"), q)
    # What one row is, and each quantity with its unit and its column. The other columns (the values in the units of the
    # plot, the pixel coordinates, `status`, `note`) are described once, on the Download page (cold read of round 3: "the
    # generic column dictionary of observations.csv"; until round 4 every record page listed them).
    yq_ = (lambda q: short_q(q)) if dens else (lambda q: q)
    if len(panels) == 1:
        gives = (f"columns `x_si` and `y_si` give the {coded(pm['x_quantity'])}{unit_phrase(pm['x_unit_si'], pm['x_quantity'])} "
                 f"and the {coded(yq_(pm['y_quantity']))}{unit_phrase(pm['y_unit_si'], pm['y_quantity'])}")
    else:
        gives = ("column `panel` names the plot of the figure that a row belongs to, and columns `x_si` and `y_si` give, "
                 + "; ".join(f"in panel {p}{fig_of(v)}, the {coded(v['x_quantity'])}{unit_phrase(v['x_unit_si'], v['x_quantity'])} "
                             f"and the {coded(v['y_quantity'])}{unit_phrase(v['y_unit_si'], v['y_quantity'])}"
                             for p, v in by_panel))
    n_series = len({x["series_id"] for x in rows})
    series = (" Column `series_id` names the curve: `mean`, `upper` or `lower`." if dens else
              f" Column `series_id` names which of the {n_series} curves or sets of symbols a row belongs to." if n_series > 1
              else "")
    b.append(f"[observations.csv](../files/data/experiments/{i}/observations.csv) holds {len(rows)} rows, each a data point read off "
             f"the report's {'figure' if len(figs) == 1 else 'figures'}. {row_kinds(rows)}{series} "
             f"For each row, {gives}, and `x_bound_si` and `y_bound_si` their reading bounds. The "
             "[Download](../downloads/index.qmd#files-of-each-record) page describes the other columns; "
             f"[series.json](../files/data/experiments/{i}/series.json) gives the units, the conversion factors and how the "
             "points were read.")
    b.append("")
    # the x bound per x quantity (time and displacement on a record from several figures), then the y bound per panel
    acc = []
    for xq_ in dict.fromkeys(v["x_quantity"] for _, v in by_panel):
        ps = [p for p, v in panels.items() if v["x_quantity"] == xq_]
        bx = median_or_none(x["x_bound_si"] for x in rows if x["panel"] in ps)
        acc.append(f"{si_quantity(bx, panels[ps[0]]['x_unit_si'], xq_, bound=True)} in {short_q(xq_)}")
    for p, v in by_panel:
        by = median_or_none(x["y_bound_si"] for x in rows if x["panel"] == p)
        extra = ""
        if p == min(panels) and pk is not None and by is not None and float(pk["y_si"]) > 0:
            extra = f" ({by / float(pk['y_si']) * 100:.1f} percent of {val(pk, 'y')}, the highest point named above)"
        acc.append(f"{si_quantity(by, v['y_unit_si'], v['y_quantity'], bound=True)} in {short_q(v['y_quantity'])}"
                   + (f" in Fig. {v['figure_id'][1:]}" if v.get("figure_id") else "") + extra)
    checks = ", ".join(f"[{fig_label(f)}](../figures/index.qmd#check-{re.sub(r'[^a-z0-9]+', '-', f.lower())})" for f in figs)
    # 'reading bounds', the data's own term: the uncertainty of the reading of the printed figure, not of the test
    # (Codex's suggestion, 2026-11-19; Dan, 2026-11-20). The agreement counts are in the note at the top of the page.
    b.append(f"Median reading bounds of the {len(rows)} points: {', '.join(acc[:-1]) + ' and ' + acc[-1] if len(acc) > 1 else acc[0]}. "
             + (f"The [Figures page](../figures/index.qmd#check-{re.sub(r'[^a-z0-9]+', '-', fig_id.lower())}) shows both AI "
                "readings drawn over the scanned figure." if len(figs) == 1
                else f"The Figures page shows both AI readings drawn over each scanned figure: {checks}."))
    b.append("")
    # what a user of the values must know about an axis or a gap in a line (series.json panel `note`, `breaks`): shown
    # beside the data, not only in the sidecar (Codex's review, 2026-11-19: the misprinted time labels of Fig. 4-19)
    notes = list(dict.fromkeys(v["note"] for _, v in by_panel if v.get("note")))
    gaps = list(dict.fromkeys(br["reason"].split(";")[0] for br in meta.get("breaks", [])))
    notes = note_fragments(notes)   # a sentence shared by several panels once
    if notes or gaps:
        b.append("**About these values.** " + " ".join(n.rstrip(".") + "." for n in notes)
                 + (" Where the scan has no ink the line is left open: " + "; ".join(gaps) + "." if gaps else ""))
        b.append("")
    return b, fig_id


def audit_counts(rows):
    """(points two reviewers confirmed, points the reviewers sampled) from the audit notes of observations.csv."""
    sampled = [x for x in rows if " | audit: " in x["note"] or x["note"].startswith("audit: ")]
    return sum(1 for x in sampled if x["status"] in ("audited", "confirmed")), len(sampled)


def run_audit_counts(d, i):
    """(cells two reviewers confirmed, cells the reviewers sampled, cells of the record) of a run-table record, from the
    `audit` summary tools/build_run_table.py writes in runs.json."""
    au = d["runs"][i]["meta"].get("audit", {})
    return au.get("cells_confirmed", 0), au.get("cells_sampled", 0), au.get("cells", 0)


# What happened at a point where the two AI readings did not simply agree, by the status the readings gave the point
# (docs/DATA-ORGANIZATION.md, `status` of observations.csv; the Glossary's status words). Until 2026-11-27 the record
# pages said of all these points that they "were settled against the scan", which was false for a point that nobody
# verified (one-sided) and silent about which points were only verified by the other reader (Dan's review of the site
# text). `other` is the wording for a status this table does not know: such a point is never counted as agreement.
# `one-sided-verified`: until round 4 (2026-11-28) "the other AI system corroborated the point using the scan or its own
# reading", which cold readers took for the reading that lacks the point. Codex's wording of round 4: usually a fresh
# reviewer from the AI system whose reading had omitted the point checked it on the scan; on Fig. C-1B of Volume II (the
# early review, qa/curves-pilot-b1/review.md, decision 5) Claude checked 7 peak locations against the curves it had traced
# and 14 end points against plot symbols already verified. The counts are in Methods (outside_blind_review).
# `resolved` names no actor: the blind examination of the scan was made by one session of each AI system, except for
# Fig. C-1B of Volume II, the first figure read, which Claude re-read knowing which reading was whose (the provenance
# pages of its records say so), and three points of b68-mdrop-10 and -11, settled after a review of the page: two line
# ends by the 2 px rule and one broad crest kept with a widened bound on its time (qa/curves-s5-b1/review.md).
READING_CLAUSE = OrderedDict([
    ("resolved", "the two AI readings disagreed, and a further examination of the scanned page settled the disagreement"),
    ("one-sided-verified", "only one AI reading holds the point, and a check found the point right (usually, a new "
                           "session of the AI system whose reading had omitted the point checked it on the scan)"),
    ("one-sided", "only one AI reading holds the point, and no check has found the point right"),
    ("pending-review", "the two AI readings disagree, and the disagreement is not settled yet"),
    ("other", "the point has a status that this sentence does not describe (the `status` column of the data file gives "
              "the status)")])
# The definition of a reading bound, given once on a record page, in the note at the top, where the term is first used
# (round 2 of the site text revision: the term was defined two or three times per page, never as a half-width).
BOUND_DEF = ("a reading bound is a plus-or-minus half-width: how precisely a point could be read off the printed figure, "
             "not the scatter of the test")
# the same, in a plot caption (round 4: the caption is the first use of the term on a record page)
BOUND_SHORT = "plus or minus, how precisely each point could be read off the printed figure, not the scatter of the test"


def count_points(n):
    return f"{n} {agree(n, 'point', 'points')}"


def reading_statuses(rows):
    """What the two AI readings did at each point: a Counter over `agreed` and the keys of READING_CLAUSE. A point that
    two student reviewers confirmed carries the status `audited` or `confirmed`; it is counted under the status the
    readings had given it, which tools/build_observations.py keeps in the note ('audit: confirmed by ...; was <status>';
    `audited` is only given to a point that was `agreed`)."""
    c = Counter()
    for x in rows:
        st = x["status"]
        if st == "audited":
            st = "agreed"
        elif st == "confirmed":
            m = re.search(r"audit: confirmed by [^|]*; was ([a-z-]+)", x.get("note") or "")
            st = m.group(1) if m else "other"
        c[st if st == "agreed" or st in READING_CLAUSE else "other"] += 1
    return c


def count_rows(n):
    return f"{n} {agree(n, 'row', 'rows')}"


def disputed_trough(rows):
    """The rows of observations.csv that hold the two AI readings' positions of one disputed trough, as [(row number
    counted from 1 after the header, row)]: `feature` rows whose note names a minimum, when there are two or more. Only
    LPT 24 has such a pair (rows 3 and 5, Claude's `pending-review` and Codex's `one-sided-verified`; checked over all
    records on 2026-11-28). The LPT 24 page (the plot's legend, the curve and the count of distinct points) and the
    provenance page use this one rule."""
    t = [(k, x) for k, x in enumerate(rows, 1) if x["point_kind"] == "feature" and "minimum" in x["note"]]
    return t if len(t) > 1 and any(x["status"] == "pending-review" for _, x in t) else []


def reading_account(rows):
    """Sentences that say, with counts, on how many rows of observations.csv the two AI readings agree and what happened
    at every other row, with the definition of a reading bound; used on the provenance page. Counted in rows since
    2026-11-28 (cold read 5, finding 3): until then the sentences counted points, and on LPT 24 counted Codex's position
    of the disputed trough as a point that only one AI reading holds, though both readings hold the trough at different
    positions; the trough is now said in its own sentence (disputed_trough)."""
    n, c = len(rows), reading_statuses(rows)
    ag = c["agreed"]
    where = f"on {'the 1 row' if n == 1 else f'all {n} rows'}" if ag == n else f"on {ag} of the {n} rows"
    out = f"The two AI readings agree within their reading bounds {where} ({BOUND_DEF})."
    rest = [(k, c[k]) for k in READING_CLAUSE if c[k]]
    if not rest:
        return out
    if len(rest) == 1:
        k, v = rest[0]
        out += (f" In the other row, {READING_CLAUSE[k]}." if v == 1 else
                f" In each of the other {v} rows, {READING_CLAUSE[k]}.")
    else:
        out += (f" Of the other {n - ag} rows: "
                + "; ".join(f"in {count_rows(v)}, {READING_CLAUSE[k]}" for k, v in rest) + ".")
    tr = disputed_trough(rows)
    if tr:
        who = lambda x: {"claude": "Claude's", "codex": "Codex's"}.get(x["source"], f"{x['source']}'s")
        out += (f" {({2: 'Two', 3: 'Three'}).get(len(tr), str(len(tr)))} of these {n - ag} rows, rows "
                f"{' and '.join(str(k) for k, _ in tr)} of the file (counted from the first row after the header), are the "
                "two AI readings' positions of one trough of the curve, each counted above under its own status: "
                + " and ".join(f"{who(x)} row (status `{x['status']}`)" for _, x in tr)
                + "; Claude and Codex are the two AI systems. "
                + " ".join(f"{who(x)} row passed a check on the scan." for _, x in tr if x["status"] == "one-sided-verified")
                + " The two positions of the trough differ, and which one to keep is not settled; the file holds this one "
                "point twice.")
    return out


# What the student reviewers' answers were at a point they checked that two of them have not both confirmed, from the
# pair outcome that tools/ingest_review.py writes into the note of the point ('audit: <outcome> by ...';
# docs/DATA-ORGANIZATION.md, "Reviewer audits"). `replaced`: the answers concern a reading that a later decision replaced
# (the note says so); `other`: an outcome this table does not know. Every count is given with its total (cold read of
# 2026-11-28, item T-F1: the page said that 6 of 7 checked points were confirmed and nothing about the 7th).
AUDIT_OUTCOME = OrderedDict([
    ("ok + cannot tell", "one reviewer found the point correct and the other could not tell"),
    # `unreadable` is a reviewer's answer that tools/ingest_review.py (`verdict`) could not read as ok, problem or cannot
    # tell, not a scan that could not be read (found 2026-11-28 in round 3; until then this said "the scan unreadable")
    ("ok + unreadable", "one reviewer found the point correct, and the other reviewer's answer could not be read as ok, "
                        "problem or cannot tell"),
    ("split", "one reviewer found the point correct and the other marked a problem"),
    ("problem + cannot tell", "one reviewer marked a problem and the other could not tell"),
    ("cannot-tell", "neither reviewer could tell whether the point is correct"),
    ("flagged", "both reviewers marked a problem"),
    ("replaced", "the reviewers checked an earlier AI reading of the point, which a later decision replaced"),
    ("other", "the reviewers' answers are in the note of the point (column `note`)")])
# The answer of the one reviewer who has checked a point so far ('audit: single (<answer>) by ...'), as a verb phrase
SINGLE_ANSWER = OrderedDict([("ok", "{n} found correct"), ("cannot tell", "{n} could not be judged"),
                             ("unreadable", "{n} answered in a form that could not be read as ok, problem or cannot tell"), ("problem", "{n} marked as a problem")])


def audit_outcome(x):
    """The pair outcome of a checked point that is not confirmed: a key of AUDIT_OUTCOME, or ('single', answer)."""
    a = re.search(r"audit: ([^|]*)", x.get("note") or "")
    if not a:
        return "other"
    if "replaced" in a.group(1):
        return "replaced"
    k = re.sub(r" by .*", "", a.group(1)).strip()
    s = re.fullmatch(r"single \(([a-z ]+)\)", k)
    if s and s.group(1) in SINGLE_ANSWER:
        return ("single", s.group(1))
    return k if k in AUDIT_OUTCOME else "other"


def review_account(rows):
    """The sentences on what people have checked, counted in rows of observations.csv since 2026-11-28 (cold read 5,
    finding 3; one row is one point read off the figure): how many of the record's rows student reviewers checked, how many of
    those points two reviewers confirmed and what status the confirmation gave them, and what the answers were at the
    other checked points (cold read of 2026-11-28, item T-F1: the page said that 6 of 7 checked points were confirmed and
    nothing about the 7th). Every count is given with its total."""
    n_aud, n_samp = audit_counts(rows)
    n = len(rows)
    if not n_samp:
        return f"No person has yet checked {'the 1 row' if n == 1 else f'any of the {n} rows'} against the scanned page."
    out = f"Human reviewers have checked {n_samp} of the {n} rows against the scanned page."
    if n_aud:
        st = Counter(x["status"] for x in rows if x["status"] in ("audited", "confirmed"))
        parts = [f"`audited` ({st['audited']} {agree(st['audited'], 'row', 'rows')} on which the two AI readings had "
                 "agreed)" if st["audited"] else "",
                 f"`confirmed` ({st['confirmed']} {agree(st['confirmed'], 'row', 'rows')} that the AI readings had not "
                 "simply agreed on)" if st["confirmed"] else ""]
        which = "that row" if n_samp == 1 else f"all {n_samp}" if n_aud == n_samp else f"{n_aud} of those {n_samp} rows"
        out += f" Two reviewers confirmed {which}, which then took the status {' or '.join(p for p in parts if p)}."
    if n_aud == n_samp:
        return out
    left = [audit_outcome(x) for x in rows
            if (" | audit: " in x["note"] or x["note"].startswith("audit: ")) and x["status"] not in ("audited", "confirmed")]
    k_left = len(left)
    singles = Counter(k[1] for k in left if isinstance(k, tuple))
    pairs = Counter(k for k in left if not isinstance(k, tuple))
    clauses = []
    if singles:
        n_s = sum(singles.values())
        ans = [SINGLE_ANSWER[a].format(n=singles[a]) for a in SINGLE_ANSWER if singles[a]]
        clauses.append(f"{n_s} {agree(n_s, 'has', 'have')} one reviewer's answer so far ("
                       + ", ".join(ans) + ")")
    clauses += [f"in {count_rows(pairs[k])}, {AUDIT_OUTCOME[k]}" for k in AUDIT_OUTCOME if pairs[k]]
    if k_left == 1:   # one point checked and not confirmed: its answers in one clause
        if singles:
            ans = SINGLE_ANSWER[next(iter(singles))].format(n="").strip()
            return out + (f" The other row checked has one reviewer's answer so far: {ans}." if n_aud else
                          f" The row has one reviewer's answer so far: {ans}.")
        clause = AUDIT_OUTCOME[next(iter(pairs))]
        return out + (f" In the other row checked, {clause}." if n_aud else
                      f" Two reviewers have not both confirmed it: {clause}.")
    if singles and not pairs:   # every unconfirmed point has one answer so far
        clauses = [f"each has one reviewer's answer so far ({', '.join(SINGLE_ANSWER[a].format(n=singles[a]) for a in SINGLE_ANSWER if singles[a])})"]
    return out + (f" Of the other {k_left} rows: " if n_aud else " None is yet confirmed by two reviewers: ") + "; ".join(clauses) + "."


def short_account(rows, i):
    """The note at the top of a record page, round 4 of the site text (2026-11-28, decided with Codex): who read the
    points, then two sentences in Codex's form ("The two AI readings matched on 20 of 26 CSV rows. Students checked 7 of
    the 26 rows, and two students confirmed 6 of those 7."), with links to the Glossary's status table and to the
    record's provenance page, which carries the per-status breakdown (reading_account, review_account). Counted in rows
    of observations.csv, because one point can be two rows (the two AI readings' positions of one disputed trough on LPT
    24; the plot caption says so)."""
    n, ag = len(rows), reading_statuses(rows)["agreed"]
    rows_of = lambda k: f"{k} {agree(k, 'row', 'rows')}"
    s1 = ("The two AI readings matched on the one CSV row." if n == 1 and ag == 1 else
          f"The two AI readings matched on all {n} CSV rows." if ag == n else
          f"The two AI readings matched on none of the {rows_of(n)}." if ag == 0 else
          f"The two AI readings matched on {ag} of {n} CSV rows.")
    n_aud, n_samp = audit_counts(rows)
    if not n_samp:
        s2 = "No human reviewer has checked " + ("the row yet" if n == 1 else f"any of the {n} rows yet")
    else:
        s2 = f"Human reviewers checked {'all ' + rows_of(n) if n_samp == n else f'{n_samp} of the {rows_of(n)}'}"
        if n_aud == n_samp:
            s2 += ", and two human reviewers confirmed " + ("it" if n_samp == 1 else f"all {n_samp}")
        elif n_aud:
            s2 += f", and two human reviewers confirmed {n_aud} of those {n_samp}"
        else:
            s2 += ("; two human reviewers have not yet both confirmed it" if n_samp == 1 else
                   f"; none of those {n_samp} has yet been confirmed by two human reviewers")
    # cold read 5, finding 27: the bare link texts "status of each row; count of rows by status" did not say what they open
    links = (f" (the [Glossary](../glossary/index.qmd#status-words) defines the status of a row; the record's "
             f"[provenance page](../review/{i}.qmd) counts the rows by status)")
    return f"{s1} {s2}{links}."


def row_kinds(rows):
    """What a row of observations.csv is (`point_kind`) and how the plot draws it, with counts that add up to the number
    of rows; only the kinds present are named (cold read of 2026-11-28, item T-F1)."""
    kinds = Counter(x["point_kind"] for x in rows)
    words = OrderedDict([("marker", "a plotted symbol of the figure"), ("trace", "a sample along a drawn curve"),
                         ("gridline", "a sample where a drawn curve crosses a grid line"),
                         ("feature", "a marked first point, peak, trough or last point of a curve")])
    parts = [f"`{k}` ({kinds[k]} {agree(kinds[k], 'row', 'rows')}), {w}" for k, w in words.items() if kinds[k]]
    parts += [f"`{k}` ({v} {agree(v, 'row', 'rows')})" for k, v in sorted(kinds.items()) if k not in words]
    # how the plot draws each kind is said once, in the plot caption (marker_legend; round 4 of the site text)
    return "Column `point_kind` says what a row is: " + "; ".join(parts) + "."


def plot_companions(d, i):
    """The other records drawn in gray in a record's plot: those read off the same figure (the `figure_id` of
    series.json), as tools/figures/build_plot_cache.py groups them."""
    fig = d["observations"][i]["meta"].get("figure_id")
    return [k for k, v in d["observations"].items() if k != i and fig and v["meta"].get("figure_id") == fig]


def marker_legend(d, i):
    """How a record's plot draws its rows: the line through the samples of a drawn curve, and the dots of the plotted
    symbols and marked features, filled or hollow by status. tools/figures/plot_observations.py (FILLED) draws `marker`
    and `feature` rows as dots, filled when the status is `agreed`, `audited` or `confirmed` and hollow otherwise (round 4
    of the site text, 2026-11-28, decided with Codex: until then only `agreed` was filled, and cold readers read the
    hollow `audited` dots as backward). The plot's own word "marker" is not used here, because `marker` is also a value
    of `point_kind` (a plotted symbol of the report's figure; cold read of round 3). The gray records of the same figure
    are drawn by the same rule, so they count too."""
    recs = [i] + plot_companions(d, i)
    kinds = {x["point_kind"] for k in recs for x in d["observations"][k]["rows"]}
    line = "The line joins the samples read along each drawn curve" if kinds & {"trace", "gridline"} else ""
    dots = (["plotted symbols of the report's figure"] if "marker" in kinds else []) + (
        ["marked first points, peaks, troughs or last points"] if "feature" in kinds else [])
    if not dots:
        return line + "." if line else ""
    return ((line + "; dots" if line else "Dots") + f" are {' and '.join(dots)}, filled where the two AI readings agreed "
            "or two human reviewers confirmed the point on the scan (status `agreed`, `audited` or `confirmed`), hollow "
            "otherwise.")


NATIVE_UNIT_WORDS = {"inch": "inches", "lbf": "pounds-force", "psf": "pounds per square foot", "psi": "pounds per square inch",
                     "ksi": "thousands of pounds per square inch", "pcf": "pounds per cubic foot", "mil": "thousandths of an inch",
                     "g": "multiples of the acceleration of gravity", "ms": "milliseconds", "s": "seconds", "mm": "millimeters",
                     "deg": "degrees", "percent": "percent"}


def native_phrase(quantity, unit):
    """'load in pounds-force': a quantity with the unit of the plot it was read off, in words (series.json
    `x_unit_native`, `y_unit_native`); a quantity without a unit says so."""
    q = quantity.split(" (")[0]
    return f"{q}, which has no unit" if unit == "none" else f"{q} in {NATIVE_UNIT_WORDS.get(unit, unit)}"


# The test types in running text, without the codes of TYPE_NAME (DPT, LM), as an adjective before "test"
TYPE_WORDS = {"ds": "direct shear", "lpt": "load-penetration", "dpt": "dynamic penetrometer", "dens": "density",
              "gs": "grain size", "gs;dens": "grain size and density", "sonic": "sonic modulus",
              "tx": "triaxial compression", "imp": "footpad impact", "mdrop": "1/6-scale Lunar Module model drop",
              "drag": "footpad drag"}
# The report, named once on a record page (cold read T-G20: "Bendix" was not introduced; the authors are the Bendix
# Corporation, Energy Controls Division, under NASA contract NAS 9-5759: sources/register.csv)
# Kept for the record page of the pilot (page_experiment_card) until its port to the fresh text replaces it.


def kind_lead(d, r, soil, at):
    """The first sentence of a record page: what the record is, by its kind (the Glossary's "Kinds of record" and
    docs/DATA-ORGANIZATION.md, `kind`), with the type of test and the soil. Until 2026-11-27 every page opened with
    "<type> test on <soil>", which called a failure envelope or an averaged chart a test; until 2026-11-28 a summary was
    said to be given "only in its text", though some are rows of the soil table."""
    tw, k = TYPE_WORDS.get(r["test_type"], r["test_type"]), r["kind"]
    if r["test_type"] == "gs":   # a grain size analysis is not called a test
        tw = "grain size"
    tests = "analyses" if r["test_type"] == "gs" else "tests"
    envelope = (r["test_type"] == "ds" and k == "derived-series"
                and axis_of(plot_axes(d, r), r"normal stress|normal load") == "horizontal")
    if envelope:
        return f"This record is a failure envelope that the report drew from several direct shear tests on {soil}{at}; it is not one physical test."
    return {
        "single": f"This record is one {tw} test on one bed of {soil}{at}.",
        "averaged-series": f"This record is a curve that the report averaged from several {tw} {tests} on {soil}{at}; it is not one physical test.",
        "derived-series": f"This record is a result that the report derived from several {tw} tests on {soil}{at}; it is not one physical test.",
        "correlation": f"This record is a fitted curve that the report draws for {tw} tests on {soil}{at}, without the points behind the curve; it is not one physical test.",
        "summary": f"This record is a {tw} result on {soil}{at} that the report gives as a value in its text or in a table, not as a plot.",
        "sample": f"This record is a sample of {soil} taken from a soil bin and analyzed for "
                  + ("grain size" if r["test_type"] == "gs" else "grain size and for its minimum and maximum unit weight") + ".",
        "run-table": f"This record is a printed table of {tw} tests on {soil}{at}, with one physical test in each row.",
    }.get(k, f"This record is a {tw} record of kind `{k}` on {soil}{at}.")


def text_cite(t):
    """A text entry of the `evidence` column, 'text 2-56 (PDF 81)', as a citation with its volume. The volume is told
    from the printed page number: Volume I numbers its pages by section ('2-56'); every other form is a page of Volume
    II (its appendix pages 'A-5' and 'C-1', and the pages '1' to '3' of the report bound as Appendix B). Checked on all
    525 text entries of the index, 2026-11-27. An entry of another form is returned as it is."""
    m = re.fullmatch(r"text (\S+) \(PDF (\d+)\)", t)
    if not m:
        return t
    vol = "Vol. I" if re.fullmatch(r"\d+-\d+[a-z]?", m.group(1)) else "Vol. II"
    return f"AM-68-1 {vol}, printed page {m.group(1)}, PDF page {m.group(2)}"


def page_experiment(d, r):
    """The web page of a record (every record but the pilot, which has the virtual experiment card). Round 2 of the site
    text revision (2026-11-28): the first screen says what the record is and gives the routes to the data and the setup;
    each fact is said once (the agreement counts and the reading bound in the note, the meaning of "printed" and "PDF"
    in the setup table's introduction); the apparatus, the loading and what the report gives are rows of the setup
    table, no longer quoted in the opening paragraph as well."""
    i = r["experiment_id"]
    fam, state = state_of_row(d, r)
    ev = [t.strip() for t in r["evidence"].split(";") if t.strip()]
    figs = [d["fig_by_id"][t] for t in ev if t in d["fig_by_id"]]
    # a Volume II figure of the evidence is a figure, not text (until 2026-11-27 the page read 'Text: FC-5A.')
    figs2 = [d["fig2_by_id"][t] for t in ev if t in d["fig2_by_id"]]
    texts = [t for t in ev if t not in d["fig_by_id"] and t not in d["fig2_by_id"]]
    # in the report's order, not sorted as text (cold read 5, cut: Fig. 5-10 stood before Fig. 5-2, printed 5-17 before
    # printed 5-2 on b68-mdrop-t5-3-rs)
    order = figure_order(d)
    figs.sort(key=lambda f: order(f["id"]))
    figs2.sort(key=lambda f: order(f["id"]))
    pdf_of = lambda t: int(m.group(1)) if (m := re.search(r"\(PDF (\d+)\)", t)) else 10 ** 6
    texts.sort(key=lambda t: (text_cite(t).startswith("AM-68-1 Vol. II"), pdf_of(t)))
    members = family_of(d, r)
    title = record_title(d, r)
    obs = d["observations"].get(i)
    b = []
    # opening paragraph: what the record is, the type of test and the soil, and the report
    code = r["soil_family"]
    # A family code that the soil number the report prints contradicts (b68-drag-f4-10: family RSM, soil No. 5, RSM-a;
    # cold read 5, finding 10): the page names the printed soil and says that the index's code is wrong
    m_ = d["mat_by_no"].get(r["soil_no"]) if r["soil_no_status"] == "reported" else None
    printed_fam = m_["bendix_designation"].split()[0] if m_ else ""
    fam_fix = bool(code) and printed_fam.startswith(code + "-")
    if fam_fix:
        code = printed_fam
    soil = ("the test soils in general (the report names no single soil for this record)" if code == "all" else
            soil_phrase(code) if code else "an unnamed soil")
    words = (state.split(" (")[0] if state and not state.startswith("state not") and state != "conflicting evidence"
             and state != ALL_DENSITIES else "")
    at = (f" at {define('Dr')} {r['dr_printed']}" if r["dr_printed"] else
          f", in the {words} {'states' if ' and ' in words else 'state'}" if words else "")
    if obs and is_density_chart(r, obs["rows"]):
        # cold read B-F2 and round 3, item B-2: the record is three curves, not "a curve"; say what the tests measure and
        # what the chart is for
        s = [f"This record is the report's chart of unit weight against {define('Dr')} for {soil}: a mean curve averaged "
             f"from several density tests (each finds {TEST_TYPES['dens'][2]}), drawn with two curves at its 95 percent "
             "confidence limits; it is not one physical test. Such a chart converts the relative density of a bed into "
             "its unit weight, for example to set the density of a simulated bed."]
    else:
        s = [kind_lead(d, r, soil, at)]
    off = dr_off_printed(d, r) if r["dr_printed"] else None
    if off:   # the printed D_r beside what the printed unit weights give (cold read 5, finding 1)
        s.append(f"The relative density {r['dr_printed']} is the value the report prints; by the report's own definition "
                 f"of relative density, the printed unit {agree(off[2], 'weight of the bed gives', 'weights of the beds give')} "
                 f"{dr_off_text(off[0], off[1])} (the "
                 + ("Data section" if r["kind"] == "run-table" else "setup table") + " compares the two).")
    if fam_fix:
        s.append(f"The report prints soil No. {r['soil_no']}, {printed_fam}, for this record; the index of the data set gives "
                 f"it the family code {r['soil_family']}, an error to be corrected in a later version.")
    if obs:
        s.append(envelope_contents(r, obs["rows"], obs["meta"]))
    s.append(source_sentence(d, r))
    b.append(" ".join(x for x in s if x))
    b.append("")
    # the routes from the first screen to the data and the setup (round 2: "a direct route to the plot, the download")
    route = []
    if obs:
        route.append(btn("Download the data points (CSV)", f"../files/data/experiments/{i}/observations.csv", primary=True))
    elif i in d["runs"]:
        route.append(btn("Download the runs (CSV)", f"../files/data/experiments/{i}/runs.csv", primary=True))
    route.append(btn("Go to the setup table", "#reproduce-this-test"))
    b.append(" ".join(route))
    b.append("")
    # the note: how the data points were read and checked, and what the setup lacks
    setup, gaps = setup_rows(d, r)
    note = []
    if obs:
        read_ids = obs["meta"].get("figures") or [obs["meta"].get("figure_id", "")]
        on = " and ".join(fig_label(f) for f in read_ids if f) or "the report's figure"
        # round 4 (2026-11-28): who read the points, then two sentences in Codex's form; the per-status breakdown is on
        # the provenance page (short_account)
        note.append(f"The {len(obs['rows'])} CSV rows of this record were read off {on} of the report, one data point per "
                    "row, by two AI systems, Claude and Codex, each reading the figure without seeing the other's result (two AI readings). "
                    + short_account(obs["rows"], i))
    elif i in d["runs"]:
        rt = d["runs"][i]["rows"]
        flagged = sum(1 for x in rt if x.get("check"))
        pend = sum(1 for x in rt if x.get("status") != "agreed")   # a run with a cell the readings did not agree on or could not read
        one = "drop" if r["test_type"] == "mdrop" else "run"
        noun = one + "s"
        note.append(f"The {len(rt)} {noun} below were transcribed from the printed table by two independent AI transcriptions, which "
                    + ("agree in every cell" if not pend else
                       f"agree in every cell of {len(rt) - pend} {agree(len(rt) - pend, one, noun)}; {pend} "
                       f"{agree(pend, one + ' has', noun + ' have')} a cell still under review")
                    + (f"; {flagged} {agree(flagged, one + ' carries', noun + ' carry')} a note from the arithmetic check of the printed "
                       + ("derived columns." if r["test_type"] == "drag" else "columns.") if flagged else "."))
        n_aud, n_samp, n_cells = run_audit_counts(d, i)
        conf = ("two reviewers confirmed all of them" if n_aud == n_samp else
                "none has yet been confirmed by two reviewers" if n_aud == 0 else f"two reviewers confirmed {n_aud} of them")
        # the population named: the agreed values of these runs, run numbers aside (a Table 5-T3 record holds one soil
        # family's drops; Codex's review, round 5)
        note.append(f"Human reviewers have checked {n_samp} of the {n_cells} values of these {noun} (run numbers aside) "
                    f"against the scan; {conf}." if n_samp else
                    f"No person has yet checked the values of these {noun} against the scan.")
    else:
        note.append("The report gives this record as a value in its text or in a table, so the record has no data file."
                    if r["kind"] == "summary" else
                    "This data set does not hold data points of this record yet.")
        audited = any(a["object"] == i for a in d["audits"])   # an audit of the index row itself (none recorded yet)
        note.append("A person has checked the setup against the report (see the provenance page)." if audited else
                    "The setup below rests on two AI readings of the report, reconciled; no person has checked it yet.")
    if r["soil_no_status"] == "conflict":
        note.append(f"The report labels the soil state differently in two places ({esc(r['state_printed'])}).")
    # the same rule as the table: every row shown as not reported is named (cold read B-F3)
    part = partial_gaps(setup)
    note.append((f"The report does not give {len(gaps)} of the {len(setup)} quantities in the setup table below: {'; '.join(gaps)}."
                 if gaps else f"The report gives all {len(setup)} quantities in the setup table below"
                 + ("." if not part else ", " + ("one of them" if len(part) == 1 else f"{len(part)} of them") + " only in part: "
                    + "; ".join(part) + "."))
                + (f" It gives {len(part)} {agree(len(part), 'other', 'others')} only in part: {'; '.join(part)}."
                   if gaps and part else ""))
    b.append('::: {.callout-note appearance="simple"}')
    b.append(" ".join(note))
    b.append(":::")
    b.append("")
    ds, fig2_id = data_section(d, r)
    b += ds
    b += run_table_section(d, r)
    # reproduce (the heading is named by the Simulate a test page: keep it)
    b.append("## Reproduce this test")
    b.append("")
    whom = whom_of(r)
    # "setup table" named here, the name that the note at the top and the button use (cold read 5, finding 14)
    b.append(f"The setup table below gives what a simulation of {whom} needs: each value in SI units, the value as printed where the SI "
             "value is a conversion ([units and factors](../glossary/index.qmd#units)), and where the report prints it "
             "(\"printed 2-16, PDF 41\": printed page 2-16, PDF page 41). *Not reported*: not in the report; *not yet "
             "extracted*: in the report, not yet in this data set.")
    b.append("")
    b.append(table(["group", "quantity", "value", "as printed", "where in the report"], setup))
    b.append("")
    # family
    if len(members) > 1:
        b.append("## The other tests of this family")
        b.append("")
        if r["test_type"] == "ds":
            ps = sorted(p for p in (psf_of(x["loading"]) for x in members) if p)
            b.append(f"This test is one of {len(members)} direct shear tests on this soil at this density"
                     + (f", run at normal stresses from {ps[0] * 47.880258980336 / 1000:.1f} to {ps[-1] * 47.880258980336 / 1000:.1f} kPa"
                        if ps else "")
                     + f". The report drew the failure envelope of the soil from these {len(members)} tests; the envelope is "
                     "a derived result, not an extra measurement (the [Figures](../figures/index.qmd) page lists the envelope "
                     "figures).")
        else:
            labels = [fig_label(t) for t in fig_ids(r)]
            # the family is the tests of one type whose evidence names the same figures and tables (family_of); some of
            # these figures show the apparatus, not the tests, so the sentence does not say that each one plots the tests
            b.append(f"This test is one of {len(members)} tests of this type for which this data set cites the same figures "
                     f"and tables of the report ({', '.join(labels[:-1]) + ' and ' + labels[-1] if len(labels) > 1 else labels[0]}).")
        b.append("")
        rows = []
        for x in sorted(members, key=lambda x: (psf_of(x["loading"]) or 0, x["experiment_id"])):
            psf = psf_of(x["loading"]) if r["test_type"] == "ds" else None
            what = f"{psf * 47.880258980336 / 1000:.1f} kPa ({psf:.0f} psf)" if psf else (x["test_label_printed"] or x["experiment_id"])
            rows.append([what, f"**{x['experiment_id']}** (this page)" if x["experiment_id"] == i else f"[{x['experiment_id']}]({x['experiment_id']}.qmd)"])
        b.append(table(["normal stress" if r["test_type"] == "ds" else "test", "record"], rows))
        b.append("")
        num = re.sub(r"^LPT No\. ?", "", r["test_label_printed"])
        for x in nearest_repeats(d, r, num):   # the reciprocal of the LPT 24 page's paragraph (cold read 5, finding 2)
            b += [x, ""]
    b += mdrop_related(d, r)
    # source pages
    b.append("## Source pages")
    b.append("")
    f2 = d["fig2_by_id"].get(fig2_id) if fig2_id else None
    vol_of = lambda f: "AM-68-1 Vol. I" if d["fig_by_id"].get(f["id"]) is f else "AM-68-1 Vol. II, NASA CR-92215"
    # A figure that the figures index marks as reproducing the figure the points were read off (`relation` reproduces:
    # FA-11 and FA-15 repeat the chart FA-3 under other soils) says so. Only that case: a figure read off may itself
    # be marked as reproducing a Volume I figure of which it holds one line more or less (FA-3 and Fig. 2-17).
    reprint = lambda f: (f"; this figure reproduces {fig_label(f['relation_target'])}" if f.get("relation") == "reproduces"
                         and f.get("relation_target") in read_ids and f["id"] not in read_ids else "")
    long_cite = lambda f: (f"{fig_label(f['id'])}" + ("" if reprint(f) else f", *{esc(f['title_as_printed'])}*")
                           + f" ({vol_of(f)}, printed page {f['printed_page']}, PDF page {f['pdf_page']}{reprint(f)})")
    # the figures the data points were read off (series.json: one figure, or the `figures` of a record read off several),
    # then the other figures and tables of the evidence, then the passages of text
    read_ids = (obs["meta"].get("figures") or [obs["meta"].get("figure_id", "")]) if obs else []
    read_off = [f for f in (d["fig_by_id"].get(t) or d["fig2_by_id"].get(t) for t in read_ids) if f]
    others = [f for f in figs + figs2 if f not in read_off]
    src = []
    if read_off:
        src.append("The data points of this record were read off " + "; ".join(long_cite(f) for f in read_off) + ".")
    # a long list of one volume names the volume once (cold read 5, cut: 850 words of source list on b68-mdrop-t5-3-rs)
    one_vol = len(others) > SOURCE_LIST_MAX and len({vol_of(f) for f in others}) == 1
    if others and one_vol:
        src.append(("Other figures and tables of " if read_off else "Figures and tables of ") + f"{vol_of(others[0])} "
                   "that this record draws on, in the report's order: "
                   + "; ".join(f"{fig_label(f['id'])}" + ("" if reprint(f) else f", *{esc(f['title_as_printed'])}*")
                               + f" (printed {f['printed_page']}, PDF {f['pdf_page']}{reprint(f)})" for f in others) + ".")
    elif others:
        src.append(("Other figures and tables of the report that this record draws on: " if read_off else
                    "Figures and tables of the report that this record draws on: ") + "; ".join(long_cite(f) for f in others) + ".")
    if f2 and figs:
        src.append(f"The Volume I {agree(len(figs), 'figure shows', 'figures show')} the same tests as the Volume II figure "
                   "that the data points were read off.")
    tc = [text_cite(t) for t in texts]
    if texts and len(texts) > SOURCE_LIST_MAX and all(c.startswith("AM-68-1 Vol. I, ") for c in tc):
        src.append("Passages of the text of AM-68-1 Vol. I that this record draws on: "
                   + "; ".join(c[len("AM-68-1 Vol. I, "):].replace("printed page", "printed").replace("PDF page", "PDF")
                               for c in tc) + ".")
    elif texts:
        src.append(f"{agree(len(texts), 'Passage', 'Passages')} of the report's text that this record draws on: "
                   + "; ".join(tc) + ".")
    if any(f["id"] == "F2-60" for f in figs):
        # checked on the scan of PDF 127 and the text of PDF 126 (coordinator's note and Claude, 2026-11-28): the caption's
        # "SS" is subscale, not the silica sand of the soil code SS, so the RS records citing the figure are not in conflict
        src.append("Fig. 2-60 is captioned \"SS Drag Tests\"; SS there stands for subscale (the plot's box prints \"S.S. "
                   "Drag Tests\"), not silica sand: the report's text says the figure shows the subscale drag tests on the RS "
                   "soil (AM-68-1 Vol. I, printed 2-101, PDF 126).")
    imgs = [thumb(d, f["pdf_page"]) for f in figs] + ([thumb(d, f2["pdf_page"], vol=2)] if f2 else [])
    if imgs:
        src.append(f"Click {agree(len(imgs), 'the page image', 'a page image')} to enlarge it.")
    b.append(" ".join(src))
    b.append("")
    if imgs:
        b.append("::: {layout-ncol=2}")
        for im in imgs:
            b.append(im)
            b.append("")
        b.append(":::")
        b.append("")
    # cite: the version of the data set (How to cite is on the About page since 2026-11-28), the record id, the source
    b.append("## How to cite")
    b.append("")
    cite_figs = read_off + [f for f in others if f in figs]   # as before: the Volume I figures and the figure read
    # A long list is cited by the record's own figure or table, with a pointer to the full list above (Codex, 2026-11-28:
    # until then the citation of b68-mdrop-t5-3-rs repeated all 37 entries of its source list)
    main = read_off or [d["fig_by_id"].get(t) or d["fig2_by_id"].get(t) for t in principal_ids(d, r)]
    short = len(cite_figs) > SOURCE_LIST_MAX and main
    b.append("To cite this record, give the version of the data set ([How to cite](../about/index.qmd#how-to-cite), on the "
             f"About page), the record id `{i}` and the source in the report: "
             + ("; ".join(fig_cite(d, f["id"]) for f in (main if short else cite_figs)) if cite_figs else
                "; ".join(text_cite(t) for t in texts) if texts else SOURCE_CITE + ", text")
             + (", with the other pages listed under [Source pages](#source-pages) where a citation needs them" if short else "")
             + ".")
    if not obs:   # a record with data points links its provenance page from the note at the top (round 4)
        b.append("")
        b.append(f"<small>For the maintainers: the [provenance page](../review/{i}.qmd) of this record gives the values the "
                 "report prints for it and how the two AI readings of them were reconciled.</small>")
    yaml = OrderedDict([("record", i), ("kind", r["kind"]), ("test-type", TYPE_NAME.get(r["test_type"], r["test_type"])),
                        ("family", r["soil_family"]), ("state", state), ("printed-label", r["test_label_printed"]), ("evidence", r["evidence"]),
                        ("setup", SETUP_WORDS.get(r["setup_status"], r["setup_status"])), ("record-status", r["status"]), ("priority", r["priority"]),
                        ("mcc", r["mcc_relevant"])])
    return page(title, "\n".join(b), ["data/experiments/index.csv", "data/experiments/index.json", "corpus/1968/figures.csv",
                                      "corpus/1968-vol2/figures.csv", "data/materials/materials.csv", "data/experiments/<id>/observations.csv"],
                extra_yaml=yaml)


def audit_prefixes(d, i):
    """The beginnings of the `object` of qa/audits.csv that name a record's points: figure/panel/series/, one per panel
    and series of the record's observations.csv."""
    o = d["observations"][i]
    figs = o["meta"].get("figures") or [o["meta"].get("figure_id", "")]
    return sorted({f"{f}/{x['panel']}/{x['series_id']}/" for f in figs for x in o["rows"]})


def start_depth_cell(r):
    """The start depth of the printed values table of a provenance page. The index column `start_depth_printed_in` holds 0
    for 26 load-penetration tests, of which the report shows the start at the soil surface for 4 (SURFACE_START); for the
    other 22 the 0 is this data set's assumption, not a printed value (Codex's fact check of 2026-11-28). Until 2026-11-28
    this table gave the 0 as printed (cold read 5, finding 8); the column is listed for version 1.1.0."""
    sd = r["start_depth_printed_in"]
    if sd == "0" and r["experiment_id"] in SURFACE_START:
        return f"0 (the report shows the start at the soil surface: {SURFACE_START[r['experiment_id']][2]})"
    if sd == "0":
        return ("0, not printed: the index writes 0 as this data set's assumption that the tool starts at the soil surface; "
                "the report does not establish where the tool first touched the soil")
    return missing(sd)


def page_record_provenance(d, r):
    """Maintainers' page of a record: what the two agents read, how it was reconciled, what a person has checked."""
    i = r["experiment_id"]
    cells = d["cells_by_id"].get(i, {"cell_status": {}}); cells.setdefault("resolution_notes", {})
    # cold read 5, finding 16: the batch ids and the column names were not explained on the page
    b = [f"Provenance and review record of [{i}](../experiments/{i}.qmd). Written for the maintainers and the human reviewers; "
         "the record page itself carries only what a user of the data needs. A batch is a group of figures, tables or "
         "pages read together, named by its folder under `qa/` and `extractions/` in the repository; the column names "
         "are those of the experiment index, `data/experiments/index.csv`, described on the "
         "[Data organization](../methods/data-organization.qmd) page.", ""]
    b.append("## Status")
    b.append("")
    st = [["setup completeness", {"complete": "complete: bed state, tool, bin and rate are printed", "setup_incomplete": "incomplete: see the setup table (Reproduce this test) on the record's web page", "pending": "pending: a series whose underlying tests are not identified"}.get(r["setup_status"], r["setup_status"])],
          ["observations", (f"{len(d['observations'][i]['rows'])} points recovered, "
                            + ", ".join(f"{k} {v}" for k, v in sorted(Counter(x["status"] for x in d["observations"][i]["rows"]).items()))) if i in d["observations"]
           else (f"{len(d['runs'][i]['rows'])} runs transcribed from the printed table (`runs.csv`), "
                 + ", ".join(f"{k} {v}" for k, v in sorted(Counter(x["status"] for x in d["runs"][i]["rows"]).items()))
                 + f"; batch review `qa/{d['runs'][i]['meta'].get('batch', '')}/review.md`"
                 + (f", arithmetic check `{d['runs'][i]['meta']['arithmetic']['report']}`"
                    if d["runs"][i]["meta"].get("arithmetic", {}).get("report") else "")) if i in d["runs"]
           else MISSING["nye"] + " (no `observations.csv` for this record)"],
          ["index row reconciliation", f"{status_span(r['status'])}: " + ", ".join(f"{k} {v}" for k, v in sorted(Counter(cells["cell_status"].values()).items()))],
          # Until 2026-11-28 this row sent the reader to the audits table of the Review page, which now gives the totals
          # and the file (cold read 4, decided with Codex): the row names the file and how this record's answers are found
          ["human audit", (lambda n, s: f"{s} points sampled by the human reviewers, {n} confirmed by two of them (status audited or confirmed); "
                                       f"each answer is a row of `qa/audits.csv` whose column `object` begins with "
                                       + " or ".join(f"`{p}`" for p in audit_prefixes(d, i))
                                       + " (figure, panel and series of this record's points; the [Review](index.qmd) page "
                                       "explains the file)" if s else "No human audit recorded")(
              *audit_counts(d["observations"][i]["rows"])) if i in d["observations"] else
           (lambda n, s, c: f"{s} of the {c} agreed values of these {'drops' if r['test_type'] == 'mdrop' else 'runs'} (run numbers aside) sampled by the human reviewers, {n} confirmed by two of them; each "
                            "run's audited cells are in the `audit` column of `runs.csv`, and each answer is a row of `qa/audits.csv`"
                            if s else "No human audit recorded")(*run_audit_counts(d, i)) if i in d["runs"] else
           "No human audit recorded"],
          # D-028: the data set does not label records for calibration or validation (cold read 5, finding 16: "benchmark
          # protocol" was not defined)
          ["benchmark eligibility", "not assigned: the data set does not label records for calibration or validation "
                                    "(decision D-028 on the [Decisions](../decisions.qmd) page); a study that uses the "
                                    "records makes that choice"]]
    if r["soil_no_status"] == "conflict":
        st.insert(0, ["conflict", MISSING["conf"] + ": " + CONFLICT_WORDS.get(i, esc(r["state_printed"]))])
    b.append(table(["aspect", "state"], st))
    b.append("")
    if i in d["observations"]:
        # the per-status breakdown, moved here from the note at the top of the record page in round 4 of the site text
        # (2026-11-28, decided with Codex); the record page links this page
        rows_ = d["observations"][i]["rows"]
        b.append("## Review of the data points")
        b.append("")
        b.append(f"Counted in rows of `observations.csv` ({len(rows_)} rows); the [Glossary](../glossary/index.qmd#status-words) "
                 "defines each status. " + reading_account(rows_) + " " + review_account(rows_))
        b.append("")
    b += observations_section(d, i)
    b.append("## Printed values (not converted)")
    b.append("")
    b.append(table(["field", "as printed"], [
        ["state", missing(r["state_printed"])], ["Dr", missing(r["dr_printed"])],
        ["unit weight, pcf", missing(r["unit_weight_printed_pcf"])], ["Gp, g", missing(r["gp_printed_g"])],
        # the column can hold feet (docs/DATA-ORGANIZATION.md, `bin_printed_in`; cold read 5, finding 28)
        ["tool", missing(r["penetrator_printed"])], ["bin, inches unless the value says ft", missing(r["bin_printed_in"])],
        ["rate", missing(r["rate_printed"])], ["start depth, inches", start_depth_cell(r)]]))
    b.append("")
    b.append("## Reconciliation record of the index row")
    b.append("")
    rows = []
    for col, stt in sorted(cells["cell_status"].items()):
        rows.append([col, status_span(stt.split(":")[0].strip()), cells["resolution_notes"].get(col, "")])
    # the cell statuses of tools/build_experiments.py, defined where the table uses them (cold read 5, finding 16)
    cell_words = OrderedDict([
        ("agreed", "the two AI readings gave the same value"),
        ("normalized", "the same value once the spelling of units and tools is made uniform (the uniform form is kept)"),
        ("rule", "settled by a written pattern rule of the tool that builds the index (`tools/build_experiments.py`)"),
        ("merged", "the two readings' lists of the places in the report that show the record, joined"),
        ("resolved", "settled by a recorded resolution, whose note is in the column resolution note of the table below"),
        ("convention", "settled by a recorded convention, whose note is in the column resolution note of the table below"),
        ("one-sided-cell", "a value that only one AI reading gave, kept by a recorded resolution and listed for the "
                           "human audit")])
    used = {stt.split(":")[0].strip() for stt in cells["cell_status"].values()}
    if rows:
        b.append("Cell statuses: " + "; ".join(f"`{k}`, {w}" for k, w in cell_words.items() if k in used) + ".")
        b.append("")
    b.append(table(["column", "status", "resolution note"], rows) if rows else "One-sided row: present in one submission only.")
    alts = d["alts_by_id"].get(i, [])
    if alts:
        b.append("")
        # Until 2026-11-28 the lead-in said "the first is used on the record page", false for 333 of the 991 such cells
        # (Codex's wording kept in 301, an edited wording in 32; cold read 5, finding 9): the last column says which
        # wording the index row keeps, computed from data/experiments/index.csv
        kept = lambda a: ("Claude's" if r.get(a["column"]) == a["claude"] else "Codex's" if r.get(a["column"]) == a["codex"]
                          else "neither: an edited wording")
        b.append("Descriptive fields where the two readings differ in wording; the last column says which wording the index "
                 "row (`data/experiments/index.csv`) keeps; where the record page shows one of these columns, it shows that wording:")
        b.append("")
        b.append(table(["column", "Claude", "Codex", "kept in the index"],
                       [[a["column"], a["claude"], a["codex"], kept(a)] for a in alts]))
    b.append("")
    b.append("## Notes from the two readings")
    b.append("")
    b.append(f"- Claude: {r['notes_claude'] or '(none)'}")
    b.append(f"- Codex: {r['notes_codex'] or '(none)'}")
    b.append("")
    return page(f"{i}: provenance", "\n".join(b), ["data/experiments/index.csv", "data/experiments/index.json", "qa/audits.csv",
                                                   "data/experiments/<id>/observations.csv", "data/experiments/<id>/series.json"])


def figure_order(d):
    """A sort key that puts figure ids in the report's order: Volume I before Volume II, then by PDF page (the index
    files are not in page order, and a sort as text put A-18 before A-2 and C-10A before C-1A: cold read 4, E7)."""
    pos = {r["id"]: (1, int(r["pdf_page"])) for r in d["figures"]}
    pos.update({r["id"]: (2, int(r["pdf_page"])) for r in d["figures_vol2"]})
    return lambda fid: (pos.get(fid, (3, 0)), fid)


def figures_in_data(d):
    """The ids of the figures and tables whose numbers are in the data files, with how: `points` for a figure whose points
    were read (observations.csv, by figure and by panel), `table` for a table typed out (runs.csv, and the soil table of
    materials.csv named in materials.json's `source`)."""
    out = {}
    for o in d["observations"].values():
        m = o["meta"]
        for f in (m.get("figures") or [m.get("figure_id")]) + [p.get("figure_id") for p in (m.get("panels") or {}).values()
                                                                if isinstance(p, dict)]:
            if f:
                out[f] = "points"
    for o in d["runs"].values():
        if o["meta"].get("figure_id"):
            out.setdefault(o["meta"]["figure_id"], "table")
    t = re.search(r"Table (\d+-\d+)", d["materials_meta"].get("source", ""))
    if t:
        out.setdefault("T" + t.group(1), "table")
    # a Volume I figure whose Volume II reprint was read (FC-1B reprints Fig. 2-21): "points (as FC-1B)", so that the Volume
    # I row does not look absent from the data (the fresh reader of the unit's pages, 2026-11-28)
    for r in d["figures_vol2"]:
        if r["relation"] == "reproduces" and r["id"] in out and "(as " not in out[r["id"]]:
            for t in r["relation_target"].split(";"):
                if t in d["fig_by_id"] and t not in out:
                    out[t] = f"{out[r['id']]} (as {r['id']})"
                elif t in d["fig_by_id"] and "(as " in out[t]:
                    out[t] = out[t][:-1] + f", {r['id']})"
    return out


def overlays_section(d):
    """Figures page: the digitized points of both readings drawn on the scan, one subsection per figure, in the report's
    order. The anchors (check-<figure id>) are linked from the record pages and must not change."""
    by_fig = {}
    for k in sorted(d["overlays"]):
        fig = k.rsplit("-p", 1)[0]
        by_fig.setdefault(fig, []).append(k)
    if not by_fig:
        return []
    # Until 2026-11-28 the legend said "filled circles: the canonical reading": every qa/<batch>/overlays.csv passes
    # Claude's points first (points_a) and Codex's second, and tools/plot_grid.py draws the first reading filled.
    # Cold read 4 (E7, cut i): a caption names the figure and panel, not "both AI readings" again.
    b = ["", "## Figures whose points were read, drawn over the scan", "",
         f"Each of the {len(by_fig)} figures below had its points read for the data set. The image shows the points of the "
         "two AI readings over the scan, as each AI system read them, before the two readings were compared: filled "
         "circles for Claude's reading, hollow squares for Codex's reading, one color per curve, and a bar for each "
         "point's pixel bound (the interval of pixels within which the reading placed the point). Click an image to "
         "enlarge it. The web page of each record read from a figure links to that figure's images here. The written "
         "review of each batch (a group of figures read together) is in the `qa/` folder of the project's GitHub "
         f"repository, {REPO_NAME}.", ""]
    for fig in sorted(by_fig, key=figure_order(d)):
        anchor = "check-" + re.sub(r"[^a-z0-9]+", "-", fig.lower())   # record pages link these anchors
        b.append(f"### {fig_label(fig)} {{#{anchor}}}")   # a letter in the number (Fig. C-1B) marks Volume II
        b.append("")
        for k in by_fig[fig]:
            b.append(f"![{fig_label(fig)}, panel {k.rsplit('-p', 1)[1]}](../{IMG_OVERLAYS}/{k}.png){{.lightbox}}")
            b.append("")
    return b


def page_figures(d):
    in_data = figures_in_data(d)
    rows = []
    for r in d["figures"]:
        rows.append([thumb(d, r["pdf_page"], width=90), r["id"], r["kind"], r["title_as_printed"], r["printed_page"], r["pdf_page"],
                     r["test_type"], r["data_form"], r["panels"], r["curves"], r["in_scope"], in_data.get(r["id"], ""),
                     r["priority"], r["mcc_relevant"], status_span(r["status"])])
    figs_all = d["figures"] + d["figures_vol2"]
    scope = {v: [r for r in rs if r["in_scope"] == "yes"] for v, rs in (("I", d["figures"]), ("II", d["figures_vol2"]))}
    have = {v: sum(1 for r in rs if r["id"] in in_data) for v, rs in scope.items()}
    used = Counter(r["status"] for r in figs_all)
    # The status words of tools/build_figures.py; only the words present in the two index files are defined (cold read 4,
    # cut k). `provisional` named "a count or grade" until 2026-11-28; the five provisional rows hold a provisional curve
    # count (Figs. 2-37, 6-5, 6-7) or y-axis unit (Figs. 3-8, 3-9), corpus/1968/figures.json.
    status_words = OrderedDict([
        ("agreed", "every cell of the two lists matched"),
        ("resolved", "some cells were settled by a written rule, a convention, a re-reading of the page or a recorded "
                     "correction"),
        ("provisional", "one cell, the number of curves or the unit of an axis (a column of the data file), holds a "
                        "provisional value, to be checked "
                        "when the figure's points are read"),
        ("one-sided-verified", "only one list had the item, and a recorded decision kept it after a check against the "
                               "page image"),
        ("pending-review", "a cell is still to be settled")])
    # The column words follow docs/DATA-ORGANIZATION.md, "Figures index" (vocabularies and the three judgment columns).
    # Until 2026-11-28 the page said `MCC` "flags history-dependent behaviour" (British spelling) and defined no status.
    # Cold read 4 (reader E, 2026-11-28): the page names the report, says who settled the two lists' differences, which
    # items in scope have their numbers in the data (column "in data"), and where the method is told.
    body = [DATASET_INTRO + " " + report_defined(d, "bendix-1968") + " This web page indexes every figure and table in the parts of the report that the data set "
            "covers: Volume I, Table 1-1 and Sections II to VI, and Volume II, Appendices A, B and C. One row is one figure "
            "or table, or one PDF page of an item printed over several pages. The last section shows each figure whose "
            "points were read, with the points drawn over the scan.", "",
            "Two AI systems, Claude (made by Anthropic) and Codex (made by OpenAI), each listed the figures and tables "
            "independently. A script compared the two lists cell by cell, and Claude settled each difference in the written "
            "review of the batch, by re-reading the page, by a written rule or by a convention; some judgment questions "
            "were decided by the project lead, Dan Negrut.", "",
            f"Of the rows marked in scope, {have['I']} of the {len(scope['I'])} in Volume I and {have['II']} of the "
            f"{len(scope['II'])} in Volume II have their numbers in the data files of the data set; the column in data says "
            "which, and how: `points` for a figure whose points were read off its curves, `table` for a table whose cells "
            "were typed out, and \"as\" with the id of the Volume II reprint that was read for a Volume I figure. How the two AI readings of a figure become one value in the data, and what the status word of "
            "each point means, is told on the web page [Methods](../methods/index.qmd#the-two-agent-method-in-one-paragraph).", "",
            "The columns of the two tables:", "",
            "1. scan: a small image of the report's PDF page; click it to enlarge it. The full-resolution scan is that PDF "
            "page of the report on NTRS (NASA Technical Reports Server).",
            "2. id: the item's id in the data set. `F2-42` is Fig. 2-42 and `T2-3` is Table 2-3 of Volume I; a lower-case "
            "letter is part of the printed number (`F4-6b` is Fig. 4-6b); a Volume II id carries the appendix letter "
            "(`FC-1B` is Fig. C-1B). An item printed over several pages has one row per page, and the id of each page after "
            "the first ends in its PDF page (`F6-26-p438`). An unnumbered table is named by the PDF page where it starts "
            "(`T-p302` in Volume I, `TA-p003` in Volume II).",
            "3. printed and PDF: the item's printed page and its PDF page.",
            "4. kind, type and form: whether the item is a figure or a table; the type of test or subject it concerns; and "
            "how it gives its content: `curve`, `table`, `schematic`, `photo`, `text`, or `mixed` (a plot with numbers "
            "printed on it).",
            "5. panels and curves: the number of plot panels, and the number of curves, where each drawn line (each "
            "boundary of a shaded range included) and each series of plotted symbols, with any line fitted through it, "
            "counts as one curve.",
            "6. in scope: `yes` when the item carries numbers to extract into the data set, `maybe` when that is not yet "
            "clear, `no` otherwise. In data: `points` or `table` when the item's numbers are in the data files, as above.",
            "7. priority: 1 for items the project needed first (the shear tests, the load-penetration tests with a known "
            "bed state, the dynamic penetrometer readings and the soil tables), 2 for items needed to set up or interpret "
            "those, 3 for context.",
            "8. history-dependent (the column `mcc_relevant` of the data file, named for the Modified Cam Clay soil model, "
            "MCC): `yes` when the figure shows the same soil responding differently after different loading or handling, "
            "or is needed to read such a figure; `maybe` when that is not clear; `no` otherwise.",
            "9. status: how the row was settled between the two lists: "
            + "; ".join(f"`{k}` when {w}" for k, w in status_words.items() if used.get(k)) + ".", ""]
    body += ["## Volume I, Table 1-1 and Sections II to VI (NASA CR-92208)", ""]
    f260 = d["fig_by_id"].get("F2-60")
    recs260 = [r["experiment_id"] for r in d["experiments"] if "F2-60" in r["evidence"].split(";")
               and r["experiment_id"].startswith("b68-dens-f2-60")]
    if f260:   # the caption's "SS" is subscale, not silica sand (cold read 4, E4; page p0127 and its text, p0126)
        body += [f"One caption needs care. Fig. 2-60 (printed {f260['printed_page']}, PDF {f260['pdf_page']}) is titled "
                 f"\"{f260['title_as_printed']}\". SS there is not silica sand ({term('SS')}): the box on the plot prints "
                 "\"S.S. Drag Tests\", the test numbers along its axis, 1-1 to 4-20, are those of the subscale drag tests on "
                 "soils 1, 3 and 4, all red scoria, and the report's text says that the figure shows density measurements "
                 "\"in the subscale drag tests performed on the RS soil\" (printed 2-101, PDF 126). The data set files the records of Fig. 2-60 "
                 f"({', '.join(f'`{x}`' for x in recs260)}) under red scoria (RS).", ""]
    body += [table(["scan", "id", "kind", "title as printed", "printed", "PDF", "type", "form", "panels", "curves",
                    "in scope", "in data", "priority", "history-dependent", "status"], rows,
                   caption="Source: [`corpus/1968/figures.csv`](../files/corpus/1968/figures.csv); the status of each cell and the notes of both AI readings are in [`corpus/1968/figures.json`](../files/corpus/1968/figures.json). Scans at 110 dpi from the NTRS copy of Volume I ([19680021852](https://ntrs.nasa.gov/citations/19680021852)), courtesy of NASA.",
                   num_cols=["PDF", "panels", "curves"])]
    rows2 = []
    for r in d["figures_vol2"]:
        rel = r["relation"] if r["relation"] == "none" else f"{r['relation']} {r['relation_target']}".strip()
        rows2.append([thumb(d, r["pdf_page"], width=90, vol=2), r["id"], r["kind"], r["title_as_printed"], r["printed_page"], r["pdf_page"],
                      r["test_type"], r["data_form"], r["panels"], r["curves"], r["in_scope"], in_data.get(r["id"], ""),
                      r["priority"], r["mcc_relevant"], rel, status_span(r["status"])])
    n2 = Counter(r["appendix"] for r in d["figures_vol2"])
    # Until 2026-11-28 the page said "`reproduces` rows hold no new numbers and are out of scope": some are in scope
    # (Fig. C-1B, the density charts of Appendix A), so the counts are given from the data.
    rep = [r for r in d["figures_vol2"] if r["relation"] == "reproduces"]
    rep_in = sum(1 for r in rep if r["in_scope"] == "yes")
    # The cross-volume `derived-from` links point the wrong way (docs/DATA-ORGANIZATION.md, "Relations"; the index files
    # are corrected in a later version): the rows are found from the data, so the sentence goes when the links are fixed.
    backward = [r["id"] for r in d["figures_vol2"] if r["relation"] == "derived-from"
                and r["relation_target"] and all(t in d["fig_by_id"] for t in r["relation_target"].split(";"))]
    targets = sorted({r["relation_target"] for r in d["figures_vol2"] if r["id"] in backward})
    body += ["", "## Volume II, Appendices A, B and C (NASA CR-92215)", "",
             f"Appendix A ({n2['A']} rows) gives the specification of each of the twelve soils: a chemical analysis, a "
             "photomicrograph, a grain-size curve, a density chart and a friction-angle chart; soils of the same material "
             f"repeat the same four figures (all but the chemical analysis, a table). Appendix B ({n2['B']} rows) reproduces in full the report on the sonic modulus "
             f"tests by the IIT Research Institute (IITRI). Appendix C ({n2['C']} rows) gives the direct shear tests: the "
             "data sheets of 85 single tests in 15 series, each series one soil in one range of density (the data set files "
             "the 7 tests of Fig. C-1B, a reprint of Fig. 2-21 of Volume I, under Fig. 2-21's records); failure envelopes "
             "drawn by hand and plotted by computer; and charts of friction angle against relative density.", "",
             "Volume II has one more column, relation, which links an item to another item in either volume: "
             "`reproduces` (the item prints the other item's content again), `derived-from` (the item's data come from "
             "the other item), `same-as` (the same test), `unresolved` (a plausible link not confirmed), or `none`. "
             f"Of the {len(rep)} `reproduces` rows, {len(rep) - rep_in} are out of scope and {rep_in} in scope."
             + (f" The {len(backward)} `derived-from` links from Volume II to Volume I point the wrong way: "
                f"{', '.join(f'`{x}`' for x in backward)} are marked derived from {' and '.join(f'`{t}`' for t in targets)}, "
                "but the Volume I item is the summary drawn from the Volume II items, not their source (found in the review of the "
                "Volume II batch; the index files of this version keep the links as they are)." if backward else ""),
             "",
             table(["scan", "id", "kind", "title as printed", "printed", "PDF", "type", "form", "panels", "curves",
                    "in scope", "in data", "priority", "history-dependent", "relation", "status"], rows2,
                   caption="Source: [`corpus/1968-vol2/figures.csv`](../files/corpus/1968-vol2/figures.csv); the status of each cell, the notes of both AI readings and the other ids the two lists gave the same item are in [`corpus/1968-vol2/figures.json`](../files/corpus/1968-vol2/figures.json). Scans at 110 dpi from the NTRS copy of Volume II ([19680021853](https://ntrs.nasa.gov/citations/19680021853)), courtesy of NASA.",
                   num_cols=["PDF", "panels", "curves"])]
    body += overlays_section(d)
    return page("Figures", "\n".join(body), ["corpus/1968/figures.csv", "corpus/1968/figures.json",
                                               "corpus/1968-vol2/figures.csv", "corpus/1968-vol2/figures.json", "qa/<batch>/overlays.csv"])


def page_materials(d):
    m, meta = d["materials"], d["materials_meta"]

    def mpa(r):   # the modulus in MPa for the page (cold read 4, E21: eight-digit pascals); the file keeps pascals
        v = finite_or_none(r["elastic_modulus_Pa"])
        return f"{v / 1e6:.1f}" if v is not None else r["elastic_modulus_Pa"]
    rows = [[r["soil_no"], r["bendix_designation"], term(r["family"]), r["state"], r["relative_density"], r["unit_weight_N_m3"],
             r["bulk_density_kg_m3"], r["friction_angle_deg"], mpa(r), r["mean_grain_size_mm"],
             r["uniformity_coeff"], r["percent_passing_200"], r["d95_mm"], status_span(r["status"])] for r in m]
    # Soils. The page title matches the navigation label (site/_quarto.yml) since 2026-11-28; it was "Materials". The row
    # statuses are those of tools/build_materials.py (`partial` when a cell is pending review). Cold read 4 (reader E,
    # 2026-11-28): "7 soil materials" stood beside a material column of six codes, since materials.csv files both mixes
    # of red scoria and marble under RSM; the page now names the seven materials and says which soil each mix is.
    codes = soil_codes(d)
    soil_of = {c: [r["soil_no"] for r in m if r["bendix_designation"].split()[0] == c] for c in codes}
    mixes = [c for c in codes if c.startswith("RSM-")]
    plain = [c for c in codes if c not in mixes]
    cell_st = {c["soil_no"]: c["cell_status"] for c in meta.get("cells", [])}
    unsure = [k for k, st in cell_st.items() if "uncertain" in st.values()]
    typo = [k for k, st in cell_st.items() if "typography-resolved" in st.values()]

    def soils(ks):
        ks = sorted(ks, key=int)
        return ("soil " + ks[0]) if len(ks) == 1 else "soils " + ", ".join(ks[:-1]) + " and " + ks[-1]
    status_words = ["`agreed` when the two AI readings of the table (Claude's and Codex's) matched in every cell of the row"]
    if unsure or typo:
        why = ([f"{soils(unsure)}, where both readings gave the same value for a cell but flagged it as hard to read (the "
                "column read flags of the second table names the cell)"] if unsure else []) + \
              ([f"{soils(typo)}, whose description the printed table breaks across two lines at a hyphen (the second table "
                "shows it joined), where the two readings "
                "differed only in that hyphen or space and the written rule keeps the printed hyphen"] if typo else [])
        status_words.append("`resolved-with-notes` for " + "; and ".join(why))
    if any(r["status"] == "partial" for r in m):
        status_words.append("`partial` when a cell is still to be settled")
    body = [DATASET_INTRO + " " + report_defined(d, "bendix-1968") + f" This web page gives the report's table of its {len(m)} test soils, numbered 1 to {len(m)} "
            f"({meta['source'].replace('Bendix AM-68-1 Vol. I', 'Volume I')}). Each numbered soil is one soil material "
            "in one state of compaction, set by its relative density. The "
            f"{len(codes)} materials are " + ", ".join(define(c) for c in plain) + ", and two mixes of red scoria and "
            "crushed marble: " + " and ".join(f"{term(c)} ({soils(soil_of[c])})" for c in mixes) + ". The column material "
            "gives the code of the data file `materials.csv`, which files both mixes under RSM; the column designation keeps "
            "the report's name of each soil, such as `RSM-a Loose`. The [Glossary](../glossary/index.qmd#soils) describes "
            "each material.", "",
            "The first table gives the soil table's values in SI units, one row per soil; the second gives the values as "
            "printed, for checking against the scan."
            # the WES section names its own source (D-057); without the pointer a reader takes the page for AM-68-1 alone
            + (" The last section, [Soil conditions of the WES wheel tests](#wes-soil-conditions), gives the soils of a "
               "second source, the wheel tests of the U.S. Army Engineer Waterways Experiment Station."
               if d.get("wes_soils") else ""), "",
            # the codes in the header carry their hover definitions (Dan, 2026-11-20); num_cols matches the same strings
            table(["no.", "designation", "material", "state", term("Dr"), "unit weight (N/m³)", "bulk density (kg/m³)",
                   term("phi") + " (deg)", "E (MPa)", term("D50") + " (mm)", term("Cu"), "passing No. 200", term("D95") + " (mm)",
                   "status"], rows,
                  caption="Source: [`data/materials/materials.csv`](../files/data/materials/materials.csv), which gives E "
                          "in pascals. Bulk density is the unit weight divided by standard "
                          "gravity, 9.80665 m/s². Table 2-3 does not say how its friction angles were measured; the soil "
                          "specifications of Volume II, Appendix A, chart each soil's friction angle against relative "
                          "density \"as determined by the direct shear test\" (for example Fig. A-4, printed A-8, PDF 9, "
                          "for RS). E is the initial tangent modulus at a confining pressure of 27.6 kPa "
                          "(4 psi), measured by sonic means, except for soils 5, 10 and 12: the report determined no modulus for "
                          "those three soils, and the soil specifications give their moduli, 53.8 MPa (7,800 psi), 27.6 MPa "
                          "(4,000 psi) and about 138 MPa (20,000 psi), as estimates based on tests of other soils or, for "
                          "soil 10, of the same material (LSM, RC2-type cinders mixed with clay) at a relative density of 0.77 ("
                          + ESTIMATED_MODULUS_CITE + "). Passing No. 200: the percent by weight passing a No. 200 sieve, as "
                          "printed. Status: " + "; ".join(status_words) + ".",
                  num_cols=[term("Dr"), "unit weight (N/m³)", "bulk density (kg/m³)", term("phi") + " (deg)", "E (MPa)", term("D50") + " (mm)", term("Cu"), term("D95") + " (mm)"]),
            "", "## Values as printed in the soil table", "",
            "Unit weight and modulus with their printed units (pcf: pounds-force per cubic foot; psi: pounds-force per "
            "square inch). Read flags are notes the AI readings attached to a hard-to-read or unusual cell. The printed "
            "descriptions of soils 10 and 11 say RC for the broadly graded red scoria that the data set calls RC2.", "",
            table(["no.", "description as printed", "unit weight", "modulus", "read flags", "source"],
                  [[r["soil_no"], r["description_verbatim"], r["unit_weight_native"] + " " + r["unit_weight_unit"],
                    r["elastic_modulus_native"] + " " + r["elastic_modulus_unit"], r["read_flags"] or "", r["source_locator"]] for r in m]),
            "", "## Conversion factors", "",
            "The factors that convert the printed values to SI units:", ""]
    factor_words = {"pcf->N_m3": "pcf to newtons per cubic meter, for unit weight",
                    "pcf->kg_m3": "pcf to kilograms per cubic meter, for bulk density under standard gravity",
                    "psi->Pa": "psi to pascals, for the modulus"}
    body += [f"- `{k}` ({factor_words[k]}): {v}" if k in factor_words else f"- `{k}`: {v}" for k, v in meta["factors"].items()]
    # a source inconsistency: the soil table and another page of the report print different values for one cell (who found
    # it is in materials.json; the page leaves it out since cold read 4, cut j)
    column_words = {"unit_weight_native": ("unit weight", " pcf")}
    incons = meta.get("source_inconsistencies", [])
    if incons:
        body += ["", "## Where the report gives two values", ""]
        for s in incons:
            what, unit = column_words.get(s["column"], (f"`{s['column']}`", ""))
            where, _, pages = s["elsewhere_locator"].partition(", ")   # "Table 1-1, printed 1-6, PDF 20"
            body.append(f"- Soil {s['soil_no']}, {what}: the soil table (Table 2-3) prints {s['canonical']}{unit}, the value "
                        f"the data set uses; {where}{f' ({pages})' if pages else ''} prints {s['elsewhere']}{unit}.")
    inputs = ["data/materials/materials.csv", "data/materials/materials.json"]
    wes = d.get("wes_soils", [])
    if wes:   # the soil conditions of the WES wheel tests (D-057), one section per condition, linked from the wheel records
        inputs.append("data/materials/wes-soil-conditions.csv")
        # the section names its own source: "the report" on this web page means AM-68-1 (report_defined above)
        body += ["", "## Soil conditions of the WES wheel tests {#wes-soil-conditions}", "",
                 "The single-wheel tests of Lunar Roving Vehicle wheels in Technical Report M-71-10 of the U.S. Army "
                 "Engineer Waterways Experiment Station (WES), Reports 1 and 2, ran on beds of a crushed-basalt lunar soil "
                 "simulant (LSS), prepared to conditions that the reports label LSS1 to LSS5, and on beds of Yuma sand. "
                 f"Report 2 prints in its Table 1 ({wes_cite(d, 'W2-T1')}) the soil properties of its three conditions, "
                 "measured before the wheel passed: for each property, the number of measurements and their minimum, maximum "
                 "and average. The tables below give these values in SI units; the file "
                 "`data/materials/wes-soil-conditions.csv` also keeps them as printed. Report 1's conditions are not yet in "
                 "the data. "
                 + (d["wes_soils_meta"]["check_status"]["statement"] if d.get("wes_soils_meta") else
                    "Two independent AI transcriptions, compared; human check pending.")]
        for cond in dict.fromkeys(x["soil_no"] for x in wes):
            xs = [x for x in wes if x["soil_no"] == cond]
            body += ["", f"### {xs[0]['soil_no_printed']} {{#wes-{cond.lower()}}}", ""]
            def shown(v, u):
                """The printed value with its printed precision, in an SI unit: MN/m³ and kN/m² (kPa) as printed, g/cm³
                as kg/m³ (the decimal point moved three places), percent and degrees as printed."""
                v = (v or "").strip()
                if not v or v in ("-", "–", "—"):
                    return "-" if v else ""
                if u in ("g/cm³", "g/cm3"):
                    q = v.lstrip("≈~")
                    dec = len(q.split(".")[1]) if "." in q else 0
                    return v[:len(v) - len(q)] + f"{float(q) * 1000:.{max(dec - 3, 0)}f} kg/m³"
                return f"{v} " + {"MN/m³": "MN/m³", "MN/m3": "MN/m³", "%": "percent", "deg": "deg",
                                  "kN/m²": "kPa", "kN/m2": "kPa"}.get(u, u)
            body.append(table(["quantity", "method", "n", "minimum", "maximum", "average"],
                              [[esc(x["quantity"]), esc(x["method_or_location_printed"])
                                + (f" (normal stress {float(x['normal_stress_Pa']) / 1e3:g} kPa)" if x["normal_stress_Pa"] else ""),
                                x["n_printed"] if x["n_printed"] not in ("-",) else "", shown(x["min_printed"], x["unit_printed"]),
                                shown(x["max_printed"], x["unit_printed"]), shown(x["avg_printed"], x["unit_printed"])]
                               for x in xs]))
            recs = [r for r in d["experiments"] if r["source_id"] in WES and r["soil_no"] == cond]
            if recs:
                body += ["", "Wheel tests on this condition: " + ", ".join(f"[{r['experiment_id']}](../experiments/{r['experiment_id']}.qmd)"
                                                                         for r in recs) + "."]
    return page("Soils", "\n".join(body), inputs)


def source_disagreements(d):
    """The places where the leads table (sources/leads.csv, the literature search's first assessment) and the register
    (sources/register.csv, after Codex's screening) disagree, or where two entries name one document: cold read 4, reader
    E, item 5, checked against both files on 2026-11-28 (the last two items found then by the unit agent). The files are
    downloads, frozen at v1.0.0; the corrections go into the next data version.
    Each item is shown only while the data still disagree, so a corrected file removes its sentence."""
    reg = {r["source_id"]: r for r in d["register"]}
    lead = {r["lead_id"]: r for r in d["leads"]}
    has = lambda tbl, k, col, text: k in tbl and text in tbl[k][col]
    items = []
    if has(lead, "wes-m71-10-rpt2", "report_or_doi", "19720007590") and has(reg, "wes-m71-10-rpt2", "ntrs_id", "19730004536"):
        items.append("`wes-m71-10-rpt2`: the leads table gives NTRS record 19720007590; the screening found that this "
                     "record is a different report (C. H. Mullis, on a dust-profile test program) and the register gives "
                     "19730004536.")
    if has(lead, "wes-1973-lrv-followup", "report_or_doi", "19730004536"):
        items.append("`wes-1973-lrv-followup` (leads table) names NTRS record 19730004536, which the register gives to "
                     "`wes-m71-10-rpt2`, so the two entries are probably one document.")
    if has(lead, "surveyor-smss-1969", "year", "1969") and has(reg, "surveyor-smss-1969", "date", "1967"):
        items.append("`surveyor-smss-1969`: the leads table gives a 1969 report on the Surveyor soil mechanics surface "
                     f"sampler; the screening found that the NTRS record cited is \"{reg['surveyor-smss-1969']['title']}\" "
                     "(1967).")
    if has(lead, "berney-2022-dcp", "rights_assessment", "public_domain") and has(reg, "berney-2022-dcp", "rights_evidence", "not observed"):
        items.append("`berney-2022-dcp`: the leads table rates the rights `public_domain`; the register records an approval "
                     "for public release with no separate copyright determination found.")
    pairs = [(a, b) for a, b in (("surveyor-jpl-tm-33-443", "jpl-tm33-443"), ("berkeley-cr-102963", "berkeley-cr102963"))
             if a in lead and b in reg and a not in reg]
    if pairs:
        items.append("Two documents carry a different id in each file: " + " and ".join(f"`{a}` in the leads table is `{b}` in the "
                                                                               "register" for a, b in pairs) + ".")
    if has(reg, "wes-m71-10", "ntrs_id", "19730004536"):
        items.append("`wes-m71-10` (register, status `lead`) stands for the report series M-71-10 but carries, in the file's column "
                     "`ntrs_id`, NTRS record "
                     "19730004536, the record of its Report 2 (`wes-m71-10-rpt2`, `acquired`, as is Report 1).")
    if has(reg, "berkeley-cr102963", "ntrs_id", "19710005729") and has(lead, "costes-1970-msfc-tn", "report_or_doi", "19710005729"):
        items.append("`berkeley-cr102963` (register) and `costes-1970-msfc-tn` (leads table) give the same NTRS record (in the register, column `ntrs_id` of the file), "
                     "19710005729, for two different documents. NASA's record is the Berkeley report (\"Lunar surface "
                     "engineering properties experiment definition\", Volume 1; checked against the archive on "
                     "2026-11-28), so the leads table's number for `costes-1970-msfc-tn` is wrong.")
    # each NTRS record number links to NASA's archive, so a reader can see which document it is (Codex's review of 1.0.1)
    return [re.sub(r"\b(19[67]\d{8})\b", r"[\1](https://ntrs.nasa.gov/citations/\1)", x) for x in items]


def page_sources(d):
    return sources_pages(d)[0]


def page_source_search(d):
    return sources_pages(d)[1]


def sources_pages(d):
    """The Sources page (the sources of the records) and, under Project records, the source search (the register of
    documents that may hold soil-test data and the candidates of the literature search). Dan, 2026-11-28: the register
    and the candidates are internal information that a reader of the data does not need, so they left the Sources page
    for the maintainers' records."""
    st = Counter(r["status"] for r in d["register"])
    reg_ids = {r["source_id"] for r in d["register"]}
    pri = Counter(r["priority"] for r in d["leads"])
    screened = [r for r in d["leads"] if r["priority"] == "1"]
    screened_in = [r for r in screened if r["lead_id"] in reg_ids]
    by_status = Counter(next(x["status"] for x in d["register"] if x["source_id"] == r["lead_id"]) for r in screened_in)
    others = len(d["leads"]) - len(screened)
    # the BibTeX entries of the 1968 report moved here from About in round 4 of the site text (cold read of round 3)
    # Until 2026-11-28 the data forms of the leads were listed without `unknown` (20 of the 64 leads) and without saying
    # that a lead may have several forms joined by ";" (sources/leads.csv). Cold read 4 (reader E, 2026-11-28): the word
    # "lead" had three meanings on this page (a register status, a row of the leads table, a screening verdict); the
    # prose now says "candidate" for a row of the leads table, defines the verdicts and the status `located`, says which
    # candidates were screened, and lists where the register supersedes the leads table. The repeated opening of the
    # register's notes ("Screened 2026-10-07 by codex (gpt-6-astra), text and metadata only:") is the text of the CSV cell,
    # printed as it is; the introduction explains it once.
    # Sources of the records, from the register's website columns (Dan, 2026-11-28: the data set grows by sources, so
    # this section lists them from sources/register.csv and counts each one's records instead of naming one report)
    works = OrderedDict()
    n_rec = Counter(SOURCES[r["source_id"]]["work_id"] for r in d["experiments"])
    for x in d["register"]:
        if x["work_id"] in n_rec:   # a work is listed when the data set holds records from it
            works.setdefault(x["work_id"], x)
    body = [DATASET_INTRO + " This web page lists the sources of the data set's records, with the full reference and "
            "the BibTeX entries for citing each source.", "",
            "## Sources of the records", ""]
    for wid, x in works.items():
        body += [f"### {x['work_label']}", "",
                 f"{x['work_citation']}. The data set holds {n_rec[wid]} records from this {x['kind']}, first included in "
                 f"version {x['first_version']}. {METHOD_TEXT.get(x['method'], x['method'])}"
                 + (" No human reviewer has checked a value from this source yet." if work_unchecked(d, wid) else ""), ""]
        bib = bibtex(wid)
        if bib:
            body += ["BibTeX entries:", "", "```bibtex", bib, "```", ""]
    # v1.0.0's anchor #register, kept for old links: the register now lives under Project records
    public = body + ["[The register of other documents that may hold soil-test data is among the project's records, "
                     "under [Source search](../records/source-search.qmd).]{#register}", ""]
    body = ["This web page belongs to the project's records, written for the maintainers: the register of documents that "
            "may hold soil-test data, how far each has been obtained, and the candidates found by a literature search. "
            "The [Sources](../sources/index.qmd) page lists the sources of the data set's records.", ""]
    body += ["## Register", "",
            "The register lists the documents the project has found that may hold soil-test data, the sources of the "
            "records among them, "
            f"and how far each has been obtained. Of its {len(d['register'])} sources:", "",
            f"1. {st.get('acquired', 0)} are `acquired`: the project holds the file and has recorded its checksum.",
            f"2. {st.get('located', 0)} are `located`: an AI screening by Codex (OpenAI's AI system) on 2026-10-07 confirmed "
            "the document's identity against its archive record, and sometimes read parts of its text online, but the "
            "project does not hold the file.",
            f"3. {st.get('lead', 0)} are `lead`: named in the report or by an AI search, and not yet located.", "",
            "The notes of each screened source begin \"Screened 2026-10-07 by codex (gpt-6-astra), text and metadata only\": "
            "the date, the AI model, and that the screening read the archive record and the document's text, not its "
            "figures. Then come the screening's verdict and its judgment of setup recoverability (how much of the test "
            "setup the document lets one rebuild: `high`, `medium` or `low`). The verdicts: `acquire` (worth obtaining), "
            "`acquire-with-caveat` (worth obtaining, with the limitation stated after it) and `lead-only` (the screening "
            "could not open the document, so its data could not be judged; this does not mean that the document lacks "
            "data).", "",
            table(["source id", "status", "title", "report numbers", "date", "pages", "rights evidence", "what it holds", "notes"],
                  [[r["source_id"], r["status"], r["title"], r["report_numbers"], r["date"], r["pages"], r["rights_evidence"], r["holds"], r["notes"]] for r in d["register"]],
                  caption="Source: [`sources/register.csv`](../files/sources/register.csv). The screening's results and "
                          "their review are in the folders `extractions/codex/leads-screen-b1/` and `qa/leads-screen-b1/` "
                          f"of the project's GitHub repository, {REPO_NAME}.", num_cols=["pages"]),
            "", "## Candidates from a literature search", "",
            f"On 2026-10-07 Claude and Codex, two AI systems, each searched the literature independently for further test "
            f"data and gave every candidate source they found a priority, 1 to acquire first, then 2 and 3; the "
            f"{len(d['leads'])} candidates are listed here (the data file `sources/leads.csv` calls each one a lead). "
            f"Only the {len(screened)} candidates of priority 1 were screened, and all {len(screened_in)} entered the "
            "register (" + ", ".join(f"{n} as `{k}`" for k, n in sorted(by_status.items())) + f"); the {others} candidates "
            f"of priorities 2 and 3 ({pri.get('2', 0)} and {pri.get('3', 0)}) have not been screened.", "",
            "The table keeps the search's first assessment. Where it disagrees with the register (on a document's identity, "
            "its report numbers or its rights), the register, written from the screening, supersedes the table; Claude "
            "checked 4 of the 5 identity corrections that the screening made against the archive records. The rights "
            "readings of the table are the search's first guesses and differ from the register's rights evidence for "
            "several sources. The disagreements of identity, report numbers and ids, and one example of a rights reading that "
            "claims more than the register's evidence:", ""]
    body += [f"{n}. {s}" for n, s in enumerate(source_disagreements(d), 1)]
    body += ["",
             "The columns: found by (`found_by` in the data file) names the system that found the source, `claude`, "
             "`codex` or `both`; where both systems found a source, the data file keeps both systems' priorities and rights "
             "readings, and the table shows "
             "the lower priority number (acquire sooner) and the stricter rights reading. Rights: `public_domain`, "
             "`open_license`, `restricted`, `unknown`. Data form: `raw`, `tables`, `curves`, `parameters-only` or "
             "`unknown`; a source with several forms lists them joined by `;`. Setup: how much of the test setup the "
             "source lets one rebuild, as the search judged it.", ""]
    rows = []
    for r in d["leads"]:
        # titles unlinked: the search's first links point to the wrong archive record for some candidates (the list
        # above), and the register holds the verified links (Codex's review of the 1.0.1 candidate)
        link = esc(r["title"])
        rows.append([r["lead_id"], r["year"], link, r["report_or_doi"], r["rights_assessment"], r["data_form"], r["setup_recoverability"],
                     r["test_types"], r["materials"], r["gravity_condition"], r["priority"], r["found_by"]])
    body.append(table(["candidate", "year", "title", "report or DOI", "rights", "data form", "setup", "tests", "materials", "gravity", "pri", "found by"],
                      rows, caption="Source: [`sources/leads.csv`](../files/sources/leads.csv); every search run is in "
                                    "[`sources/searches-log.csv`](../files/sources/searches-log.csv)."))
    return (page("Sources", "\n".join(public), ["sources/register.csv"]),
            page("Source search", "\n".join(body), ["sources/register.csv", "sources/leads.csv"]))


# The six records whose soil the report labels in two conflicting ways (index column soil_no_status `conflict`), each
# conflict in words, from the two AI readings' notes in data/experiments/index.csv, checked by Claude against the scans
# on 2026-11-28 (AM-68-1 Vol. I, printed 2-55, 2-78 and 2-110, PDF 80, 103 and 135; Vol. II, printed C-28, PDF 142).
# Until then the Review page showed the state as printed, a single label for three of the six (cold read 4, item 14). A
# record missing here shows its printed state.
CONFLICT_WORDS = {
    "b68-dens-p2-110-soil-10": "soil number: the text first numbers the intermediate LSM soil No. 11, then gives its "
                               "rolling recipe under Soil No. 10",
    "b68-dpt-r54-65": "state: Fig. 2-54 labels this DPT record \"LPT 26\", RS Dense; Fig. 2-43 plots LPT 26 under RS "
                      "Intermediate",
    "b68-dpt-r54074": "state: Fig. 2-29, the plotted record of LPT 27, which names this DPT record in its inset, is "
                      "titled RS Dense; Fig. 2-43 plots LPT 27 under RS Intermediate",
    "b68-lpt-026": "state: Fig. 2-43 plots LPT 26 under RS Intermediate; Fig. 2-54 labels its bed RS Dense",
    "b68-lpt-027": "state: Fig. 2-29 is titled RS Dense; Fig. 2-43 plots LPT 27 under RS Intermediate",
    "b68-ds-fc-10a": "state: Fig. C-10A is captioned PS Loose (relative density 0), but its six tests and their average "
                     "density match those of Fig. C-2B, which prints relative densities of 0.33 to 0.53 (a match that the "
                     "AI readings inferred)",
}
# The provisional cells of the figures indexes, in words (qa/inventory-*/resolutions.csv, status `provisional`)
PROVISIONAL_COLUMN = {"curves": "number of curves", "y_unit": "unit of the vertical axis", "x_unit": "unit of the horizontal axis"}


def evidence_words(d, ev):
    """An `evidence` cell of the index ('F2-43;text 2-90 (PDF 115)') as citations with their volume."""
    out = []
    for t in (x.strip() for x in (ev or "").split(";") if x.strip()):
        out.append(f"Vol. I {fig_label(t)}" if t in d["fig_by_id"] else f"Vol. II {fig_label(t)}" if t in d["fig2_by_id"]
                   else text_cite(t).replace("AM-68-1 ", ""))
    return "; ".join(out)


def work_unchecked(d, wid):
    """True when no person has checked a value of the source work wid: none of its records holds points read off a figure
    (those carry the human reviewers' answers record by record), and no cell of its printed tables has been checked
    (runs.json `check_status` or `audit`). Codex's review of the 1.1.0 candidate: the Sources page should say so for the
    WES reports, as their record pages do."""
    recs = [r for r in d["experiments"] if SOURCES[r["source_id"]]["work_id"] == wid]
    if not recs or any(r["experiment_id"] in d["observations"] for r in recs):
        return False
    for r in recs:
        meta = d["runs"].get(r["experiment_id"], {}).get("meta", {})
        cs = meta.get("check_status") or meta.get("audit") or {}
        if cs.get("cells_checked_by_people", cs.get("cells_sampled", 0)):
            return False
    return True


def table_cell_audits(d):
    """True when qa/audits.csv holds an answer on a cell of a printed run table (an `object` that begins with the figure
    or table id of a record's runs.json); none as of 2026-11-28."""
    tabs = {v["meta"].get("figure_id", "") for v in d["runs"].values()} - {""}
    return any(a["object"].split("/")[0] in tabs for a in d["audits"])


def page_review(d):
    """The checks of the data set as a whole. Until 2026-11-28 the page printed every row of qa/audits.csv, 3,360 rows and
    about 47,000 words of table, with reviewer and chunk codes a reader could not decode (cold read 4, items 6, 7 and 28);
    decided with Codex: the outcome totals, the point counts as on Methods, and the file itself. Until then the heading
    "Cells that one agent supplied and nobody checked" also counted 42 whole rows that a recorded decision had kept."""
    body = ["This web page gathers the checks of the data set as a whole. Each record also has a provenance page, linked "
            "from the record's web page, with the checks of that record.", "", "## Human audits recorded", ""]
    aud = d["audits"]
    if aud:
        pts = [x for o in d["observations"].values() for x in o["rows"]]
        a = audit_breakdown(pts)
        out = Counter(x["outcome"] for x in aud)
        # the answers on a curve that no record holds as data points (a fitted curve of the report, or a test's second
        # plot when its record was read off another figure): their figure, panel and series match no record
        held = {(f, x["panel"], x["series_id"]) for o in d["observations"].values()
                for f in (o["meta"].get("figures") or [o["meta"].get("figure_id", "")]) for x in o["rows"]}
        stray = sum(1 for x in aud if tuple(x["object"].split("/")[:3]) not in held)
        # among them, answers whose object names no series (one in v1.0.0: an unidentified mark of Fig. C-5A, so not
        # every unmatched answer is on a curve the data lack; Codex's final fact check of phase 2, 2026-11-28)
        blank = [x["object"].split("/")[0] for x in aud
                 if tuple(x["object"].split("/")[:3]) not in held and not x["object"].split("/")[2]]
        ex = next((x["object"] for x in aud if x["object"].startswith("FC-1C/1/n3520/marker/")), aud[0]["object"])
        exf, exp_, exs, exk, exr, exn = (ex.split("/") + [""] * 6)[:6]
        # the answers as tools/ingest_review.py `verdict` makes them from the checklist's yes, no, cannot tell (and, on a
        # row comparing the two AI readings, the mark the reviewer found on the curve)
        prob = Counter()   # the points still holding a problem answer, by pair outcome (audit_outcome)
        for o in d["observations"].values():
            for x in o["rows"]:
                if "audit:" in (x.get("note") or "") and x["status"] not in ("audited", "confirmed"):
                    k = audit_outcome(x)
                    if k in ("flagged", "split", "problem + cannot tell"):
                        prob[k] += 1
                    elif k == ("single", "problem"):
                        prob["single"] += 1
        meaning = {"ok": "the point lies on its curve or symbol (and, where the reviewer was asked, on the right one)",
                   "problem": "the point lies off its curve or symbol, or on the wrong one",
                   "cannot tell": "the reviewer could not decide from the scan",
                   "unreadable": "an answer that the intake script could not read as one of the other three (not an "
                                 "unreadable scan)"}
        body += [f"Human reviewers compare values that the two AI readings (one by Claude, one by Codex) took from the figures of "
                 "report AM-68-1 (Bendix, 1968) with the scanned page, one point at a time. Each answer is one row of the file "
                 f"`qa/audits.csv` ([download](../files/qa/audits.csv)), which holds {len(aud):,} answers:", "",
                 table(["answer", "answers", "meaning"],
                       [[f"`{k}`", f"{out[k]:,}", meaning.get(k, "")] for k in ("ok", "problem", "cannot tell", "unreadable")
                        if out[k]] + [[f"`{k}`", f"{v:,}", ""] for k, v in sorted(out.items()) if k not in meaning],
                       num_cols=["answers"]), "",
                 f"The answers concern {a['checked']:,} of the {len(pts):,} points read off figures; a point is meant to "
                 f"get answers from two human reviewers. At {a['replaced']} of those points the answers concern an earlier AI "
                 "reading that a later decision replaced with the other AI reading; those answers are noted, not applied. "
                 f"Of the other {a['kept']:,} points, two human reviewers confirmed {a['confirmed']:,} (both answered `ok`), and "
                 f"{a['kept'] - a['confirmed']:,} keep their status (the [Glossary](../glossary/index.qmd#status-words) "
                 "defines the status words) and their value, with the answers noted in the `note` column of the record's "
                 "data file `observations.csv`. "
                 # cold read 5, finding 23: what became of the problem answers, counted from the notes of the points
                 + (f"Problem answers stand on {sum(prob.values())} of those {a['kept'] - a['confirmed']:,} points: "
                    + "; ".join(t for t in (
                        f"at {prob['flagged']}, both human reviewers marked a problem" if prob["flagged"] else "",
                        f"at {prob['split']}, one marked a problem and the other found the point correct" if prob["split"] else "",
                        f"at {prob['problem + cannot tell']}, one marked a problem and the other could not tell"
                        if prob["problem + cannot tell"] else "",
                        f"at {prob['single']}, the one human reviewer who has answered so far marked a problem" if prob["single"] else "")
                        if t)
                    + ". Such a point keeps its value and status; it can go to a new blind review by the two AI systems, and some such "
                    "points await that review. "
                    if sum(prob.values()) else "")
                 + "The "
                 "[Methods](../methods/index.qmd#the-two-agent-method-in-one-paragraph) page breaks these counts down."
                 + (f" Separately, {stray} of the {len(aud):,} answers concern points whose figure, panel and series match "
                    "the series of no record, such as a curve the report fitted to its tests, or a test's second plot when "
                    "the test's record was read off another figure"
                    + (f"; {len(blank)} of those {stray} answers {'names' if len(blank) == 1 else 'name'} no series"
                       + (f" (a mark on {'Vol. II ' if blank[0] in d['fig2_by_id'] else 'Vol. I '}{fig_label(blank[0])} "
                          "whose series was not identified)" if len(blank) == 1 else "") if blank else "")
                    + "." if stray else ""), "",
                 "To find the answers on one record's points: the record's provenance page names the figure and the series "
                 "of its points, and in `qa/audits.csv` the column `object` begins with the figure, the panel and the "
                 f"series. For example, `{ex}` is "
                 + (f"point {exn} of {'Claude' if exr == 'claude' else 'Codex'}'s reading, a "
                    f"{'plotted symbol' if exk == 'marker' else 'point of a drawn curve' if exk == 'trace' else exk}, in "
                    f"series {exs} of panel {exp_} of {'Vol. II ' if exf in d['fig2_by_id'] else 'Vol. I '}{fig_label(exf)}"
                    if exn else "one such object")
                 + ". The column `column` says what the reviewer checked: `position` (the point lies on the scanned curve "
                 "or symbol) or `position+identity` (the point also belongs to the right curve or symbol); `auditor` is a "
                 "reviewer's code; `note` is the reviewer's free comment, whose numbers are in the units of the plot."]
        rt = [i for i in d["runs"] if run_audit_counts(d, i)[1]]
        tabs = sorted({v["meta"].get("figure_id", "") for v in d["runs"].values()} - {""})
        # cold read 5, finding 15: "the 3 records made from printed tables of runs" read as all of them; 15 records are
        # of kind run-table, and only these have their runs typed out (runs.csv)
        n_rt = sum(1 for r in d["experiments"] if r["kind"] == "run-table")
        # each table named with its source: the WES tables (W<report>-T<n>, D-057) share their numbers with the 1968
        # report's, so "Table 4 and Table 5" alone named neither (merge of the WES branch into the release, 2026-11-28)
        tab_words = [f"{fig_label(t)} of WES Report {t[1]}" if re.fullmatch(r"W\d-T\d+", t) else
                     fig_label(t) + " of the 1968 report" + (" (a table that the report numbers as a figure)"
                                                             if t.startswith("F") else "") for t in tabs]
        of = (f"the {len(d['runs'])} records whose runs are typed out in a file `runs.csv` ("
              + ", ".join(f"[{k}](../experiments/{k}.qmd)" for k in sorted(d["runs"])) + ", from "
              + (", ".join(tab_words[:-1]) + " and " + tab_words[-1] if len(tab_words) > 1 else "".join(tab_words))
              + ")")
        rest_rt = (f" The other {n_rt - len(d['runs'])} of the {n_rt} records that are printed tables of runs (kind "
                   "`run-table`) have no data file." if n_rt > len(d["runs"]) else "")
        body += ["", (f"Human reviewers have checked values of {len(rt)} of {of}." if rt else
                      f"No human reviewer has yet checked the values of {of}.") + rest_rt]
    else:
        body.append("**No human audit recorded.** Every value rests on the two AI readings (their agreement, a re-reading "
                    "that settled a disagreement, or a written rule); no person has checked any value.")
    body += ["", "## Batch reviews", "",
             "A batch is one step of the work of the two AI systems: a group of figures, tables or pages read together, "
             "or a review step such as an adjudication, a re-derivation or a search for sources. Its name says what was "
             "done (for example `curves-appc-b1`, the first batch of curves of Appendix C of Volume II). The written "
             # cold read 5, cut: the list of all the review files (53 paths) became the one pattern they follow
             f"review of each of the {len(d['reviews'])} batches is the file `qa/<batch>/review.md` of the project's "
             f"[GitHub repository]({GITHUB}), for example `qa/curves-appc-b1/review.md`; the folders under `qa/` are "
             "named by batch.", ""]
    body += ["", "## Per-record provenance pages", "",
             f"The web page of every record links to the record's provenance page, under `review/<record>` "
             f"({len(d['experiments'])} pages, one per record). A provenance page gives the status of the record's row of the experiment "
             "index and, for a record with points read off a figure, the status of its points, the comparison of the two "
             "AI readings and the calibration residuals; for a printed table, the comparison of the two transcriptions and "
             "the check status of its cells; and the values as printed and the notes of both AI readings. The record's own "
             "web page carries only what a user of the data needs.",
             "", "## Index entries that rest on one AI reading", ""]
    one = [[c["experiment_id"], col] for c in d["experiments_meta"]["cells"] for col, st in c["cell_status"].items()
           if st.startswith("one-sided") and col != "row"]
    rows_one = [(c["experiment_id"], c["cell_status"]["row"].split(":", 1)[1].strip() if ":" in c["cell_status"]["row"] else "")
                for c in d["experiments_meta"]["cells"] if c["cell_status"].get("row", "").startswith("one-sided")]
    by_id = {r["experiment_id"]: r for r in d["experiments"]}
    body.append(f"In the experiment index (`data/experiments/index.csv`), {len(one)} cells come from one AI reading only: the "
                "other AI reading left the field empty. No person has checked these cells; they are candidates for the "
                "human audit:")
    body.append("")
    if one:
        body.append(table(["record", "column", "value"], [[f"[{e}](../experiments/{e}.qmd)", f"`{c}`", by_id.get(e, {}).get(c, "")]
                                                          for e, c in one]))
    if rows_one:
        body += ["", f"{len(rows_one)} whole rows (records) of the index come from one AI reading only: the other AI reading "
                 "did not list the record, and a recorded decision kept it, for the reason given below (the decisions are "
                 "in the files `qa/<batch>/row-decisions.csv` of the repository). These records have the row status "
                 "`one-sided` on [Find a test](../experiments/index.qmd).", "",
                 table(["record", "reason recorded for keeping it"], [[f"[{e}](../experiments/{e}.qmd)", why] for e, why in rows_one])]
    conflicts = [r for r in d["experiments"] if r["soil_no_status"] == "conflict"]
    prov = [x for p in sorted((ROOT / "qa").glob("inventory-*/resolutions.csv"))
            for x in read_csv(p.relative_to(ROOT).as_posix()) if x.get("status") == "provisional"]
    body += ["", "## Conflicting and provisional entries", "",
             f"For {len(conflicts)} records the report labels the soil in two conflicting ways, by its state or by its "
             "soil number; the web pages of these records give the soil state as *conflicting evidence*. The table names "
             # the codes defined where the table uses them (cold read 5, finding 26)
             f"tests by the report's codes, {define('LPT')} and {define('DPT')}:", "",
             table(["record", "what conflicts", "where in the report"],
                   [[f"[{r['experiment_id']}](../experiments/{r['experiment_id']}.qmd)",
                     CONFLICT_WORDS.get(r["experiment_id"], "state as printed: " + r["state_printed"]),
                     evidence_words(d, r["evidence"])] for r in conflicts])]
    if prov:
        body += ["", f"{len(prov)} entries of the figures index (`corpus/1968/figures.csv`) are provisional: the two AI "
                 "readings disagreed or the print is unclear, and the entry is to be checked again when the figure's points "
                 "are read:", "",
                 table(["figure", "title", "provisional entry"],
                       [[fig_label(x["id"]), (d["fig_by_id"].get(x["id"]) or {}).get("title_as_printed", ""),
                         f"{PROVISIONAL_COLUMN.get(x['column'], x['column'])}: {x['value']}"] for x in prov])]
    return page("Review", "\n".join(body), ["qa/audits.csv", "data/experiments/index.json", "data/experiments/index.csv",
                                            "corpus/1968/figures.csv", "qa/inventory-*/resolutions.csv"])


def md_body(rel):
    """A repository Markdown file as a page body: the H1 dropped (the page has a title), other headings kept."""
    text = (ROOT / rel).read_text(encoding="utf-8")
    lines = [l for l in text.splitlines() if not l.startswith("# ")]
    return "\n".join(lines).strip()


def page_insights_index(d):
    # Until 2026-11-27 this page and every note said "review_status: pending ... until the transcription is
    # reconciled": a status the notes do not carry, and false by then (every transcribed page is agreed or resolved).
    # The notes were written by Claude (their commits are co-authored by Claude) and no person has reviewed them.
    b = ["Five notes on the report behind this data set: \"Lunar Module (LM) Soil Mechanics Study\", written for NASA in "
         "1968 by the Bendix Corporation (report AM-68-1, Volumes I and II), which tested twelve soils in order to relate "
         "soil properties to the forces on the lunar module's footpads. Two notes collect the judgments "
         "and caveats that the report's authors wrote about their soils and tests (Volume I, Section II; Volume II, "
         "Appendices A to C), with Claude's own comparisons where the two volumes disagree. Three notes check figures of "
         "Volume II, as two AI systems (Claude, made by Anthropic, and Codex, made by OpenAI) read them for this data "
         "set, against other parts of the report: the grain-size curves of Appendix A against the parameter tables "
         "printed on them, the computer-plotted shear envelopes of Appendix C against the fits printed in their boxes, "
         "and the hand-drawn shear envelopes of Appendix C against the peaks on their data sheets. Claude wrote the "
         "notes; no person has reviewed them. Each finding cites the report's figure or table, the printed page number "
         "(the number on the report's page) and the PDF page number (the page's position in the scanned file).", ""]
    for name in d["insights"]:
        stem = name[:-3]
        title = (ROOT / "insights" / name).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
        b.append(f"- [{title}]({stem}.qmd)")
    return page("Insights", "\n".join(b), ["insights/*.md"])


def page_insight(d, name):
    """A note of insights/ as a web page. The note's closing section "## About this note" (who wrote it, whether a
    person has reviewed it, the evidence it rests on) is shown first, in a titled box, so that a reader knows what kind
    of text follows (an untitled callout renders the bare heading "Note"); record ids in code font become links to the
    records' web pages."""
    title = (ROOT / "insights" / name).read_text(encoding="utf-8").splitlines()[0].lstrip("# ").strip()
    parts = re.split(r"^## About this note[ \t]*$", md_body(f"insights/{name}"), maxsplit=1, flags=re.M)
    if len(parts) != 2:
        raise SystemExit(f"insights/{name}: no section '## About this note'")
    main, about = parts[0].strip(), parts[1].strip()
    # The notes quote the report's numbers in the report's own units, so that each stays auditable against its page,
    # and give SI beside them; the Glossary holds the conversion factors.
    about += (" Numbers are quoted in the report's units (inch, pound, psi, psf, pcf), so that each can be checked "
              "against its page, with SI in parentheses or a conversion factor beside them; the "
              "[Glossary](../glossary/index.qmd#units) gives the factors.")
    ids = {r["experiment_id"] for r in d["experiments"]}
    main = re.sub(r"(?<!\[)`(b68-[a-z0-9-]+)`",
                  lambda m: f"[`{m[1]}`](../experiments/{m[1]}.qmd)" if m[1] in ids else m[0], main)
    body = '::: {.callout-note title="About this note"}\n' + about + "\n:::\n\n" + main
    return page(title, body, [f"insights/{name}"])


def audit_breakdown(points):
    """What the student reviewers' answers did, over the points read off figures, from the audit notes that
    tools/build_observations.py writes into observations.csv ('audit: <pair outcome> by ...'). Returns a Counter with
    `checked` (points with an audit note), `replaced` (answers given on a reading that a later decision replaced at that
    point: noted, not applied), `kept` (checked points as they stand in the data), `confirmed` (two students answered ok:
    status audited or confirmed), and, for the other kept points, one group each: `single` (one student's answer so far,
    whatever it was, problem included), `problem` (answers from more than one student, at least one of them a problem:
    the pair outcomes flagged, split and `problem + ...`) and `unsure` (answers from more than one student, none a problem,
    at least one cannot tell or an answer that could not be read: cannot-tell, `ok + cannot tell`, `ok + unreadable`).
    The page's labels for the three groups follow this grouping exactly (Codex's fact check of round 2: the earlier labels
    overlapped, since a single answer of problem is in `single`). An `unreadable` answer is one the checklist's answer
    could not be parsed into ok, problem or cannot tell (tools/ingest_review.py, `verdict`), not an unreadable scan."""
    c = Counter()
    for x in points:
        note = x.get("note") or ""
        if " | audit: " not in note and not note.startswith("audit: "):
            continue
        c["checked"] += 1
        audit = note.split("audit: ", 1)[1]
        if "before the decision replaced it" in audit:
            c["replaced"] += 1
            continue
        c["kept"] += 1
        outcome = re.split(r"[ (;,]", audit, 1)[0]
        if x["status"] in ("audited", "confirmed") and outcome == "confirmed":
            c["confirmed"] += 1
        elif outcome == "single":
            c["single"] += 1
        elif outcome in ("flagged", "problem", "split"):
            c["problem"] += 1
        else:
            c["unsure"] += 1
    return c


def page_methods_index(d):
    # The audit sentences give the counts of the data (the audit notes of every observations.csv), not a planned rate.
    # Until 2026-11-27 the page said "a student reviews every disagreement and audits a 5 to 10 percent sample of
    # agreements": the plan's figure, which the audit did not follow (it samples by figure, and not every disagreement).
    # From 2026-11-28 (Codex's fact check) the 3 answers given on a reading that a decision later replaced are counted
    # apart from the points as they stand.
    points = [x for o in d["observations"].values() for x in o["rows"]]
    a = audit_breakdown(points)
    # Until 2026-11-27 step 2 said a point still split after the second round "is always included in the student
    # review". False (phase 2, unit U3; counted by Claude): at version 1.0.0, 12 of the 26 pending-review points have a
    # student answer; 12 others are first, last or peak points (point_kind feature), which tools/make_audit_packet.py
    # never samples, and 2 lie on grain-size figures no audit wave has sampled yet. The counts come from the data.
    pending = [x for x in points if x["status"] == "pending-review"]
    pending_answered = sum(1 for x in pending if " | audit: " in (x.get("note") or "")
                           or (x.get("note") or "").startswith("audit: "))
    ob, rule_figs, rule_recs = outside_blind_review(d)
    version = read_cff()[0]["version"]
    agents = not private("AGENTS.md")
    # 1.1.0 (Codex's review): the data set has more than one source, so the opening names them from the register and
    # says which procedure below is the 1968 report's
    b = [DATASET_INTRO + " The [Sources](../sources/index.qmd) page lists the sources. This page is for a reader who wants "
         "to know how the numbers were taken from the sources and checked, and how the files of the data set are "
         "organized. The procedure for figures below was applied to the figures of report AM-68-1 (Bendix, 1968), the "
         "source whose numbers are mostly read off plots; numbers printed in tables, such as those of the WES wheel tests, "
         "were typed out twice and compared, as the paragraph on tables below says.", "",
         f"The {'two documents' if agents else 'document'} linked below {'are' if agents else 'is'} shown in full, as the "
         "maintainers and the AI agents that work on the data use "
         f"{'them' if agents else 'it'}. A working document is dense and cites the project's decisions by number (for "
         "example D-025); the [Decisions](../decisions.qmd) page lists the decisions under those numbers.", "",
         "- [Data organization and conventions](data-organization.qmd): the reference for the files of the data set. "
         "The document says where to find the values in SI units, lists the folders and which of them the public copy "
         "keeps, the identifiers of the source documents (the report's two volumes and other documents the project has "
         "collected), of the report's pages and of its records, and the unit conversion factors; it describes each "
         "column of each data file, with the values the column may take. It also defines the status words of every "
         "file, the rule for a reading bound and the rule that decides whether two AI readings agree. How the files "
         "are rebuilt and the rules of this website are in a separate document, `docs/MAINTAINING.md` in the "
         "repository, which this website does not show.",
         *([] if not agents else [
             "- [Guide for agents](agents.qmd): the instructions for an AI agent that works in the repository: how the "
             "agent answers a question from the transcribed pages of the report, how it may change the data, and how two "
             "AI agents do the same step separately so that their results can be compared."]),
         # About and the Glossary link the anchor `the-two-agent-method-in-one-paragraph`; the heading was renamed in round
         # 4 (2026-11-28: it heads several paragraphs), so the anchor is given explicitly. The procedure, its exceptions and
         # the student-answer breakdown are told here and nowhere else; the status words are defined once, in the Glossary.
         "", "## How each point was read and checked {#the-two-agent-method-in-one-paragraph}", "",
         "Every list of the report's tests or figures, and every set of values taken from the report, is made twice, by "
         "two AI systems from two companies: Claude, made by Anthropic, and Codex, made by OpenAI, so that the two are "
         "unlikely to share a mistake. Both work from the same evidence (the PDF file of the report, the table that "
         "matches each PDF page to its printed page number, and indexes of the report that the two had already agreed "
         "on), and neither sees the other's result. In the earliest groups of figures, both systems also saw notes from "
         f"an earlier step of the project, so those readings were not fully independent (the `qa/` folder of the "
         f"[repository]({GITHUB}) records where). For a figure, the set of points that one system reads off the figure "
         "is called an AI reading. Each point then goes through the steps below, and its status word records the "
         "outcome; the [Glossary](../glossary/index.qmd#status-words) defines the seven status words in one table.", "",
         "1. **Comparison.** A script compares the two AI readings point by point. A point gets the status `agreed` when "
         "the two readings' values differ by no more than the sum of their two reading bounds (a reading bound is a "
         "half-width, plus or minus: how precisely the point could be read off the printed figure).",
         "2. **Blind review by two AI reviewers.** A point on which the two readings differ, and a point that only one "
         "reading holds, goes to two AI reviewers, a new session of Claude and a new session of Codex, unless a written "
         "reading rule decides it (for example, a mark more than 2 pixels of the 300 dpi scan past the end of a drawn "
         "line's ink is not on the line). Each reviewer sees a crop of the scanned figure with the two readings drawn under "
         "the neutral labels P and Q, so that neither can tell which AI system made which reading, and the two answer "
         "separately. The outcomes:",
         "   - Where the readings differ and both reviewers choose the same reading, the point keeps that reading: "
         "`resolved`.",
         "   - Where only one reading holds the point, the reviewer from the AI system whose reading lacks the point checks "
         "it on the scan. If that reviewer confirms the point and the reviewer from the system that supplied it does not "
         "object, the point is kept: `one-sided-verified`. If both reviewers reject the point, it is removed.",
         "   - Where the two reviewers answer differently, the point goes to a second round: two new reviewer sessions "
         "answer the same question, with the reading conventions of the earlier rounds quoted to them. A point still "
         "split after the second round stays in the data as `pending-review`, or as `one-sided` when only one reading "
         f"holds it. Human reviewers have answered on {pending_answered} of the {len(pending)} `pending-review` points so far: "
         "the sample for human review leaves out the first, last and peak points of a curve, and the audit waves have not yet "
         "reached every figure.",
         # the exceptions, counted from the decision notes (outside_blind_review); Codex's fact check of round 2 asked for
         # both numbers of the C-1B points, and round 4 for the counts of the one-sided checks made against Claude's own
         # traced curves and against verified symbols
         "3. **Points decided outside the blind review.** Fig. C-1B of Volume II was the first figure read, before the "
         "blind review existed: Claude settled the differences between its two AI readings alone, knowing which reading "
         "was whose"
         + (f". {count_points(ob['c1b_resolved'] + ob['c1b_verified'])} of the data rest on such a decision: "
            f"{ob['c1b_resolved']} settled disagreements"
            + (f" ({ob['c1b_resolved'] - ob['c1b_resolved_confirmed']} still `resolved`, "
               f"{ob['c1b_resolved_confirmed']} since `confirmed` by two human reviewers)" if ob["c1b_resolved_confirmed"] else
               ", which keep the status `resolved`")
            + f", and {ob['c1b_verified']} points held by one reading only, which Claude verified"
            + (f" ({ob['c1b_verified_own']} of them from Claude's own reading)" if ob["c1b_verified_own"] else "")
            + f": {ob['c1b_verified'] - ob['c1b_verified_confirmed']} keep the status `one-sided-verified` and "
            f"{ob['c1b_verified_confirmed']} have since been `confirmed` by two human reviewers. Claude checked most of these "
            "points on the scan"
            + (f"; it checked {ob['c1b_peak']} peak locations against the curves that its own reading had traced and "
               f"{ob['c1b_end']} first and last points against plot symbols already verified" if ob["c1b_peak"] or ob["c1b_end"] else "")
            if ob["c1b_verified"] else "") + "."
         + (f" On other figures, {count_points(ob['rule_resolved'])} of {rule_figs} (records "
            + " and ".join(f"[{x}](../experiments/{x}.qmd)" for x in rule_recs) + ") were settled by a written decision: "
            + ", and ".join(([f"{ob['rule_resolved'] - ob['rule_span']} line {agree(ob['rule_resolved'] - ob['rule_span'], 'end', 'ends')} "
                              "by the 2-pixel rule"] if ob["rule_resolved"] - ob["rule_span"] else [])
                            + ([f"{ob['rule_span']} {agree(ob['rule_span'], 'peak', 'peaks')} on a broad crest, where one "
                                "reading's mark was kept and its bound on time widened to cover the other reading's mark"]
                               if ob["rule_span"] else []))
            + "." if ob["rule_resolved"] else ""),
         "4. **Human review.** Human reviewers then compare a sample of the points with the scanned figure, one point "
         "at a time, and answer ok, problem or cannot tell; each checked point is meant to get answers from two human "
         f"reviewers. In version {version} the human reviewers are four students of the laboratory that maintains the "
         f"data set. In the data of version {version}, human reviewers have checked {a['checked']:,} of the {len(points):,} points read "
         f"off figures. At {a['kept']:,} of them the answers concern the point as it stands in the data; at "
         f"{a['replaced']} they concern an earlier AI reading that a later decision replaced with the other AI reading, "
         f"and those answers are noted, not applied. Two human reviewers confirmed {a['confirmed']:,} of the {a['kept']:,} "
         "points, which then took the status `audited` (the two AI readings had agreed) or `confirmed` (any other "
         f"status). The other {a['kept'] - a['confirmed']:,} points keep their status, with the answers in the point's "
         f"`note` column: {a['single']:,} have one human reviewer's answer so far; {a['problem']:,} have answers from two or "
         f"more human reviewers, at least one marking a problem; and {a['unsure']:,} have answers from two or more human reviewers, "
         "none marking a problem and at least one that is cannot tell or could not be read as one of the three answers. "
         "A point marked as a problem can go to a new blind review by two AI reviewers; some such points await that "
         "review. Every human reviewer's answer is a row of the file `qa/audits.csv`; these counts are made from those answers, "
         "as written into each point's `note`.", "",
         "Numbers printed in tables are transcribed twice in the same way and compared cell by cell. A difference is "
         "settled by a written rule, by a stated convention or by reading the scanned page again; a cell that is not "
         "settled is left empty in the data. Agreement between the two AI systems is not confirmation by a person: "
         "until a human check is recorded, an `agreed` value has been checked only by the two AI systems."]
    return page("Methods", "\n".join(b), ["docs/DATA-ORGANIZATION.md"] + (["AGENTS.md"] if agents else [])
                + ["data/experiments/<id>/observations.csv"], reader=True)


def wes_setup_body():
    """The WES setup facts as a page body: the file's own status line dropped (the page's callout says it), and the
    readers' tags such as [both] or [one: claude] escaped, because Markdown reads the tag legend ("- [both]: ...") as
    link definitions and turned every tag into a link (93 broken links, Codex's review of the 1.1.0 candidate)."""
    body = "\n".join(l for l in md_body(WES_SETUP).splitlines() if not l.startswith("Status: no human reviewer"))
    return re.sub(r"\[(both|checked|page|one: [^\]\n]+)\]", r"\\[\1\\]", body).strip()


def page_methods_doc(d, title, rel):
    return page(title, md_body(rel), [rel])


# The files the Downloads page lists and links. tools/render_site.py and tools/make_public_release.py copy them into
# _site/files/ after the render, so a link there opens the file of the commit the site was rendered from.
DOWNLOAD_FILES = ["data/experiments/index.csv", "data/experiments/index.json", "data/materials/materials.csv",
                  "data/materials/materials.json", "corpus/1968/figures.csv", "corpus/1968/figures.json", "corpus/1968/page-map.csv",
                  "corpus/1968-vol2/figures.csv", "corpus/1968-vol2/figures.json", "corpus/1968-vol2/page-map.csv",
                  "corpus/1968-vol2/page-map-corrections.csv", "sources/register.csv", "sources/leads.csv",
                  "sources/searches-log.csv", "qa/audits.csv", "docs/decisions.csv",
                  # the WES wheel reports (D-057)
                  "data/materials/wes-soil-conditions.csv", "data/materials/wes-soil-conditions.json",
                  "corpus/wes-m71-10-rpt1/tables.csv", "corpus/wes-m71-10-rpt1/page-map.csv",
                  "corpus/wes-m71-10-rpt2/tables.csv", "corpus/wes-m71-10-rpt2/page-map.csv"]

# The two volumes of the source report, as in the lab's uwsbel/BibFiles (refsTerramech.bib), same keys.
def bibtex(work_id):
    """The BibTeX entries of one source work, from sources/bib/<work_id>.bib (one file per work; a new source adds its
    file). Until 2026-11-28 the 1968 report's entries were typed here."""
    f = ROOT / "sources" / "bib" / f"{work_id}.bib"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


def read_cff(text=None):
    """The top-level scalars and the authors of CITATION.cff (this repository's, or the given text: the release tool reads
    the file of the commit it releases). A small reader for this file's flat layout (no YAML library in the tools'
    environment): top-level `key: value` lines, and the `authors:` list of `key: value` items."""
    top, authors, in_authors = {}, [], False
    for line in (text if text is not None else (ROOT / "CITATION.cff").read_text(encoding="utf-8")).splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if not line.startswith(" "):
            in_authors = line.startswith("authors:")
            m = re.match(r"([\w-]+):\s*(.*)$", line)
            if m and m.group(2) and m.group(2) not in (">-", ">", "|", "|-"):
                top[m.group(1)] = m.group(2).strip().strip('"')
        elif in_authors:
            m = re.match(r"\s*(-\s+)?([\w-]+):\s*(.*)$", line)
            if m:
                if m.group(1) or not authors:
                    authors.append({})
                authors[-1][m.group(2)] = m.group(3).strip().strip('"')
    return top, authors


def release_bibtex():
    """A BibTeX entry for the data release, from CITATION.cff, so the two never disagree. The DOI appears once CITATION.cff
    carries a `doi:` line; for a Zenodo DOI, Zenodo is named in `howpublished`, the field the standard BibTeX styles print
    for @misc (they ignore `publisher` there; Codex, 2026-11-27)."""
    top, authors = read_cff()
    names = [f"{a['family-names']}, {a['given-names']}" if "family-names" in a else "{" + a.get("name", "") + "}" for a in authors]
    year = top.get("date-released", "")[:4]
    # the key names the laboratory and the data set, not an author (Dan, 2026-11-28; the same key in uwsbel/BibFiles,
    # refsTerramech.bib); it was "negrut2026terramechanics"
    key = f"uw-sbel-terramechanics-database-{year}"
    doi = top.get("doi", "")
    zenodo = ", Zenodo" if doi.startswith("10.5281/zenodo") else ""
    fields = [("author", " and ".join(names)), ("title", "{" + top["title"] + "}"),
              ("howpublished", f"Data set, version {top['version']}{zenodo}"), ("year", year)]
    if doi:
        fields += [("doi", doi), ("url", f"https://doi.org/{doi}")]
    else:
        fields += [("url", top["repository-code"])]
    w = max(len(k) for k, _ in fields)
    return f"@misc{{{key},\n" + ",\n".join(f"  {k:<{w}} = {{{v}}}" for k, v in fields) + "\n}", bool(doi)


def release_reference():
    """The data release as one line of plain text for a paper's reference list, from CITATION.cff like release_bibtex, so
    the two never disagree: 'Negrut, D., & Serban, R. (2026). Terramechanics Reference Data (Version 1.0.0) [Data set].
    Zenodo. https://doi.org/...'. The address is written as a Markdown autolink, so the page shows it in full."""
    top, authors = read_cff()

    def name(a):
        if "family-names" not in a:
            return a.get("name", "")
        return f"{a['family-names']}, " + " ".join(p[0] + "." for p in a.get("given-names", "").split())

    names = [name(a) for a in authors]
    who = names[0] if len(names) == 1 else ", ".join(names[:-1]) + ", & " + names[-1]   # APA form (Codex, 2026-11-27)
    doi = top.get("doi", "")
    return (f"{who} ({top.get('date-released', '')[:4]}). {top['title']} (Version {top['version']}) [Data set]. "
            + ("Zenodo. " if doi.startswith("10.5281/zenodo") else "")
            + (f"<https://doi.org/{doi}>" if doi else f"<{top['repository-code']}>"))


def unpaired_words(unpaired):
    """The Download page's sentences on the CSV files that have no JSON file beside them: the page maps and the tables
    indexes of the WES reports (D-057). Each sentence appears only when such files are listed, so a new kind of file
    without a JSON file is counted, not described wrongly."""
    if not unpaired:
        return ""
    maps = [f for f in unpaired if f.endswith("/page-map.csv")]
    fixes = [f for f in unpaired if f.endswith("/page-map-corrections.csv")]
    tabs = [f for f in unpaired if f.startswith("corpus/wes-") and f.endswith("/tables.csv")]
    other = [f for f in unpaired if f not in maps + fixes + tabs]
    n = {1: "one", 2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}
    w = f" The other {len(unpaired)} have no JSON file."
    if maps:
        w += (f" The {n.get(len(maps), len(maps))} files `page-map.csv` were made by a script that reads the page number "
              "printed on each page of the scan by text recognition and checks it against the page's place in its section.")
    if fixes:
        w += (" The entries of `page-map-corrections.csv` were read by hand from the page images, for the pages of Volume "
              "II where the script failed.")
    if any(f.startswith("corpus/wes-") for f in maps):
        w += (" In the page maps of the WES reports, the page numbers that the script could not find (most of them on pages "
              "that carry no printed number) were read from the page images by the two AI systems, each without seeing "
              "the other's reading, and are marked `corrected` in the column `label_source`.")
    if tabs:
        w += (f" The {n.get(len(tabs), len(tabs))} files `tables.csv` were written by a script from two lists of the "
              "report's numbered tables, made by Claude and Codex each from the page images without seeing the other's "
              "list; the column `status` is `agreed` when the two lists gave the same title, and `checked` when the title "
              "was read again on the page to settle a difference.")
    if other:
        w += f" The Data organization document says how the other {len(other)} were made."
    return w


def page_downloads(d):
    files = DOWNLOAD_FILES
    what = {"data/experiments/index.csv": "the list of all records, one row per record: the kind of record, the type of test, "
                                          "the soil, the setup values as printed, and the figures, tables and pages of the "
                                          "source that show the record",
            "data/experiments/index.json": "how `data/experiments/index.csv` was made: the status of each compared field, how "
                                           "differences were settled, both AI systems' wordings where the two describe one thing "
                                           "differently, and the rules applied",
            "data/materials/materials.csv": "the twelve soil conditions (seven soils, each at one or more states of packing) of "
                                            "AM-68-1 (Table 2-3 of Volume I), one row per soil condition, in SI "
                                            "units, with the unit weight and the elastic modulus also as printed",
            "data/materials/materials.json": "how `data/materials/materials.csv` was made: the source page, the conversion "
                                             "factors, the status of each cell, and the values that the report prints "
                                             "differently in two places",
            "corpus/1968/figures.csv": "the figures and tables of Volume I (Table 1-1 and Sections II to VI), one row each: "
                                       "the title, the printed page number, the PDF page number and what the figure or table "
                                       "shows",
            "corpus/1968/figures.json": "how `corpus/1968/figures.csv` was made: the rules, the status of the compared fields, "
                                        "and both AI systems' notes",
            "corpus/1968/page-map.csv": "the printed page number of each PDF page of Volume I",
            "corpus/1968-vol2/figures.csv": "the figures and tables of Volume II (Appendices A to C), one row each, with any "
                                            "relation to another figure of the report (such as a reprint of a figure of "
                                            "Volume I)",
            "corpus/1968-vol2/figures.json": "as for Volume I, plus the former ids of the unnumbered tables, which are now "
                                             "named by their PDF page (as in `TA-p003`)",
            "corpus/1968-vol2/page-map.csv": "the printed page number of each PDF page of Volume II",
            "corpus/1968-vol2/page-map-corrections.csv": "the PDF pages of Volume II whose printed page number was read from "
                                                         "the page image, because the automatic assignment failed (no number "
                                                         "or a wrong one, or pages bound out of order)",
            "sources/register.csv": "the registered sources, one row per source: the title, the report numbers, the address, "
                                    "whether the project has obtained the file, and the evidence that the source may be used "
                                    "publicly",
            "sources/leads.csv": "candidate sources from a wider literature search, with a priority and an assessment of the "
                                 "rights to their data; a candidate enters `sources/register.csv` once it has been screened",
            "sources/searches-log.csv": "the literature searches that were run, one row per search: the query, the date, the "
                                        "number of results and the outcome",
            # "or table cell" only when such an answer exists (cold read 5, finding 15: none is recorded, and Review says
            # that no student has checked the values of the run tables)
            "qa/audits.csv": "the human reviewers' answers, one row per answer of one reviewer on one point"
                             + (" or table cell" if table_cell_audits(d) else ""),
            "docs/decisions.csv": "the decisions taken in the project, one row per decision: the question, the options and "
                                  "the decision",
            # the WES wheel reports (D-057), worded like the entries above
            "data/materials/wes-soil-conditions.csv": "the soil conditions of the WES wheel tests (LSS4, LSS5 and Yuma sand) "
                                                      "as Table 1 of WES Report 2 prints them, measured before the wheel "
                                                      "passed: one row per condition and property, with the number of "
                                                      "measurements and their minimum, maximum and average, in SI units and "
                                                      "as printed",
            "data/materials/wes-soil-conditions.json": "how `data/materials/wes-soil-conditions.csv` was made: the method, the "
                                                       "meaning of the status words, and how many of its values people have "
                                                       "checked",
            "corpus/wes-m71-10-rpt1/tables.csv": "the numbered tables of WES Report 1, one row per table: the title, the PDF "
                                                 "pages of its sheets and the number of sheets (the tables carry no printed "
                                                 "page number)",
            "corpus/wes-m71-10-rpt1/page-map.csv": "the printed page number of each PDF page of WES Report 1",
            "corpus/wes-m71-10-rpt2/tables.csv": "the numbered tables of WES Report 2, one row per table, as for Report 1",
            "corpus/wes-m71-10-rpt2/page-map.csv": "the printed page number of each PDF page of WES Report 2"}
    rows = []
    for f in files:
        p = ROOT / f
        n = ""
        if f.endswith(".csv"):
            with p.open(encoding="utf-8-sig", newline="") as fh:
                n = f"{sum(1 for _ in csv.reader(fh)) - 1:,} rows"
        rows.append([f"[`{f}`](../files/{f})", what.get(f, ""), n])
    # Round 4 of the site text (cold read of round 3, Download): one way to get everything (the Zenodo archive), whether
    # these files are the archived ones, the data files apart from the project's bookkeeping, how the CSV files without a
    # JSON file were made, and where the columns are defined. The note on the archived website text moved here from About.
    BOOKKEEPING = ("sources/", "qa/", "docs/")
    data_files = [f for f in files if not f.startswith(BOOKKEEPING)]
    book_files = [f for f in files if f.startswith(BOOKKEEPING)]
    row_of = lambda f: rows[files.index(f)]
    csvs = [f for f in data_files if f.endswith(".csv")]
    paired = [f for f in csvs if f[:-4] + ".json" in files]
    unpaired = [f for f in csvs if f not in paired]
    top, _ = read_cff()
    version, doi = top["version"], top.get("doi", "")
    lic = DATA_LICENSES.get(top.get("license", ""))
    n_records, n_obs, n_runs = len(d["experiments"]), len(d["observations"]), len(d["runs"])
    n_run_tables = sum(1 for r in d["experiments"] if r["kind"] == "run-table")
    # the WES values people have checked, over every WES run table (runs.json `check_status`, D-057)
    wes_checked = sum(v["meta"].get("check_status", {}).get("cells_checked_by_people", 0)
                      for k, v in d["runs"].items() if k.startswith("wes"))
    zenodo = doi.startswith("10.5281/zenodo")
    b = [f"This page links to the files that cover the whole data set; the files of each record are linked from the "
         "record's web page and described under [Files of each record](#files-of-each-record) below. Selecting a file "
         "name opens or downloads the copy of the file that this website carries, the same as the file in the project's "
         f"[repository]({GITHUB}) at version {version} of the data set (the footer of each web page names the version). "
         "The [Sources](../sources/index.qmd) page gives the reference and the online copy of each source.", ""]
    # The 1968 report's own paragraph (cold read 5, finding 22) gave way on 2026-11-28 to the pointer above: the Sources
    # and About pages list every source with its online copy, from sources/register.csv.
    if zenodo:
        b += [f"To get every file at once, every record's data points included, download the archive of version {version} "
              f"on Zenodo, [doi.org/{doi}](https://doi.org/{doi}): one zip file of the data set's public repository at that "
              "version. The data in the files linked here are the data of that archive. The archive also holds the website "
              f"text as released with version {version}"
              + ("; the text has since been reworded to make it clearer, and the data have not changed"
                 if version in WEBSITE_TEXT_REVISED_AFTER_ARCHIVE else "")
              + ". A paper that quotes the website gives the address of the web page and the date it was read.", ""]
    wes_dirs = sorted({f.split("/")[1] for f in files if f.startswith("corpus/wes-")})
    b += ["## Data files", "",
          "Files under `corpus/1968/` describe Volume I of the 1968 report, and files under `corpus/1968-vol2/` describe "
          "Volume II."
          + (" Files under " + " and ".join(f"`corpus/{x}/`" for x in wes_dirs) + " describe Reports 1 and 2 of Technical "
             "Report M-71-10 of the U.S. Army Engineer Waterways Experiment Station (WES), the wheel tests; the file names "
             "that begin with `wes` hold the data of those reports." if wes_dirs else "")
          + " The [Data organization](../methods/data-organization.qmd) document defines every column of these "
          "files and every status word.", "",
          f"Of the {len(csvs)} CSV files below, {len(paired)} have a JSON file of the same name beside them (for example "
          "`index.json` beside `index.csv`). Each of these CSV files was made twice from its source, separately by the two "
          "AI systems Claude and Codex (see [Methods](../methods/index.qmd#the-two-agent-method-in-one-paragraph)), and a "
          "script compared the two results; the JSON file says what was read and compared and, for the fields covered by "
          "the comparison, whether the two results agreed or how a difference was settled."
          # the page maps (tools/page_map.py, docs/MAINTAINING.md, "Regeneration", docs/DATA-ORGANIZATION.md, "Page identity")
          # and the WES tables indexes (tools/build_wes_tables_index.py, D-057)
          + unpaired_words(unpaired), "",
          table(["file", "what it contains", "size"], [row_of(f) for f in data_files]), "",
          "## Project bookkeeping", "",
          "These files record the project's own work, not values from the report: the sources and the search for them, the "
          "human reviewers' answers and the decisions taken. They were written by the maintainers and their tools, once, "
          "and have no JSON file.", "",
          table(["file", "what it contains", "size"], [row_of(f) for f in book_files]), "",
          "## License", "",
          ("The data are licensed under the " + (f"{lic[0]} ([{lic[1]}]({lic[2]}))" if lic else f"license `{top.get('license', '')}`")
           + ". The data may be shared and adapted for any purpose, provided that the version of the data set used is cited "
           "(see [How to cite](../about/index.qmd#how-to-cite)) and that any change to the data is stated. The license covers "
           "this project's work (the readings, the checks and the records built from them), not the source reports. The file "
           f"`LICENSE-DATA.md` in the project's [repository]({GITHUB}) gives the full statement; the file `LICENSE` there "
           "gives the separate license of the project's code."), "",
          "## Files of each record {#files-of-each-record}", "",
          "A record is one entry of the data set, with its own web page and a row in `data/experiments/index.csv`. The files "
          "of a record are in the folder `data/experiments/<record id>/` and are linked from its web page:", "",
          "1. `observations.csv` holds the points read off the source's figure for the record, one row per point: the two "
          "coordinates in SI units (`x_si`, `y_si`) and in the units of the plot (`x_native`, `y_native`, with the units "
          "named in `x_unit_native` and `y_unit_native`), a reading bound for each coordinate (a half-width: how precisely "
          "the coordinate could be read) in SI and in the units of the plot, the point's position on the scan in pixels "
          "(`pixel_u`, `pixel_v`), the kind of point (`point_kind`), the curve it belongs to (`series_id`), the AI reading "
          "it comes from (`source`), a status word that says how the point was checked (`status`), and a `note` with the "
          "reviewers' decisions and answers. `series.json` names the figure, gives the units and the conversion factors, and "
          f"says how the points were read. These two files exist for {n_obs} of the {n_records} records. For the other "
          f"{n_records - n_obs} records, the figure that shows the record has not been read, or the source gives the numbers "
          "only in a table or in the text, or the source cites the record without plotting it"
          # cold read 5, finding 15: Find a test counts these records less the run tables typed out, as "index only"
          + (f"; {n_runs} of them have the file `runs.csv` of item 2 instead, and the other {n_records - n_obs - n_runs} "
             "have no data file (the count \"index only\" in the table of [Find a test](../experiments/index.qmd))" if n_runs else "")
          + ".",
          "2. `runs.csv` holds a table of test runs that a source prints, in SI units and as printed. In the tables of the "
          "1968 report each row is one physical test. In the WES wheel tables each row is one printed line, and the column "
          "`row_kind` says what the line is: `pass` (one pass of the wheel over the soil in one test), `portion` (a further "
          "part of a pass listed on another line), `pooled-pass` (a pass whose values average several tests), `average` (an "
          "average line as printed), `load-case` (one load of a wheel in a table of static wheel measurements), `heading` "
          "(a line that names a wheel) or `unknown` (the two transcriptions did not agree on what the line is). "
          "`runs.json` gives the units and the conversion factors, and says how the table was transcribed and checked. "
          + ("No person has yet checked the values of the WES wheel tables. " if not wes_checked else "")
          + "Each WES file gives, in its JSON file (`check_status`), how many of its values people have checked, each "
          "line's column `human_check` says whether a person has checked the line, and each WES record's web page gives "
          f"the same counts. {n_runs} of the {n_run_tables} records that are printed tables of "
          f"runs have these two files; the other {n_run_tables - n_runs} tables are not in the data. The "
          "[Data organization](../methods/data-organization.qmd#the-records-folder) document lists the columns of "
          "`runs.csv` in order.",
          "", "## How to cite", "",
          "The reference for the data set, with the authors' names, the DOI and the BibTeX entry, is under "
          "[How to cite](../about/index.qmd#how-to-cite) on the About page."]
    # the title matches the navigation label "Download" (site/_quarto.yml) since 2026-11-28; it was "Downloads"
    return page("Download", "\n".join(b), files + ["CITATION.cff"], reader=True)


# ----------------------------------------------------------------------------- WES wheel reports (D-057)

WES_SETUP = "corpus/wes-m71-10-setup-facts.md"


def wes_source_line(d, src):
    """The report as the register describes it: authors, title, report numbers, date, NTRS link."""
    g = next((x for x in d["register"] if x["source_id"] == src), None)
    if not g:
        return src
    authors = g["authors"].replace("; ", " and ") if g["authors"] else g["organization"]
    return (f"{authors}, \"{g['title']}\", U.S. Army Engineer Waterways Experiment Station, "
            f"{g['report_numbers'].split(';')[0].strip()} ({'; '.join(x.strip() for x in g['report_numbers'].split(';')[1:2])}), "
            f"{g['date']}, [NTRS {g['ntrs_id']}]({g['url']})")


def wes_thumb(d, src, pdf_page, depth=1):
    name = f"p{int(pdf_page):04d}"
    if name not in d["wes_thumbs"].get(src, {}):
        return f"*page image not rendered (PDF {pdf_page})*"
    return f"![{WES[src]['short']}, PDF page {pdf_page}]({'../' * depth}{WES[src]['img']}/{name}.png){{.lightbox}}"


def wes_sheet_pages(d, fid):
    t = d["wes_tables"].get(fid, {})
    a, _, b = (t.get("pdf_pages") or "").partition(" to ")
    return list(range(int(a), int(b or a) + 1)) if a else []


def wes_title(d, r):
    tt = r["test_type"]
    wheel = (r["penetrator_printed"] or "").split(";")[0].split("(")[0].strip()
    rep = WES[r["source_id"]]["n"]
    fid = d["runs"].get(r["experiment_id"], {}).get("meta", {}).get("figure_id", "")
    where = f"WES Report {rep}, {fig_label(fid)}" if fid else f"WES Report {rep}"
    plain = lambda s: (s or "").translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    span = lambda xs: xs[0] if len(xs) == 1 else f"{xs[0]} to {xs[-1]}"   # a printed list shown by its ends
    wheels = [w.strip() for w in plain(wheel).split(",") if w.strip()]
    soils = [{"YUMA": "Yuma sand"}.get(s.strip(), s.strip()) for s in plain(r["soil_no"] or r["state_printed"]).split(";") if s.strip()]
    if tt == "wheel":
        return f"Single-wheel tests: {span(wheels)} on {span(soils)} ({where})"
    statics = [w.strip() for w in plain(r["penetrator_printed"]).split(",") if w.strip()]
    return f"Static wheel data: {span(statics) if len(statics) > 2 else ', '.join(statics)} ({where})"


def page_wes_record(d, r):
    """The page of a WES wheel table (kind run-table, tools/build_wheel_table.py): what it holds, its check status (the
    sentence D-057 puts on every page of the source), the data, the source sheets, how to cite."""
    i, src = r["experiment_id"], r["source_id"]
    run = d["runs"].get(i, {"rows": [], "meta": {}})
    rows, meta = run["rows"], run["meta"]
    fid = meta.get("figure_id", "")
    cs = meta.get("check_status", {})
    b = ["::: {.callout-warning}", "## Check status", "",
         (cs.get("statement") or "Not yet built.") + " These values are the printed numbers of the source report, read twice "
         "from the scan and compared; the human check of a sample follows.", ":::", "",
         # the register's sentence that names the source and says what "the report" means on this page, as on the other
         # record pages (merge of the WES branch into the release, 2026-11-28)
         source_sentence(d, r), ""]
    kinds = meta.get("by_row_kind", {})
    fam = meta.get("family", "")
    if fam == "wheel1":   # Report 1 Table 5: six wheels on four soil conditions, no speed, load or sinkage printed
        soils = sorted({x["soil"] for x in rows if x.get("soil")})
        wheels = list(dict.fromkeys(x["wheel"] for x in rows if x.get("wheel")))
        b.append(f"The report's {fig_label(fid)}, *{esc(d['wes_tables'].get(fid, {}).get('title_as_printed', ''))}*: "
                 f"{meta.get('tests_identified', '?')} tests of {len(wheels)} versions of the wire-mesh wheel "
                 f"({', '.join(wheels)}) on soil conditions {', '.join(soils)} of a crushed-basalt lunar soil simulant, "
                 f"{kinds.get('pass', 0)} passes and {kinds.get('average', 0)} printed average lines. Each pass gives the towed "
                 "point, the self-propelled point and the 15-degree point (PN_15: \"Value of PN when P/W = 0.27 (corresponds "
                 "to 15-deg slope)\", Rpt. 1, printed ix, PDF 5), each with its slip, and the pull "
                 "coefficient P/W, the torque coefficient M/(W r_e) and the power number PN at 20 and 50 percent slip; the "
                 "table prints no sinkage, speed or load (the text gives the load).")
    elif fam in ("wheel5", "wheel6"):   # Report 2 Phase I: GM XIII on LSS4 (Table 5) and the sand portions (Table 6)
        b.append(f"The report's {fig_label(fid)}, *{esc(d['wes_tables'].get(fid, {}).get('title_as_printed', ''))}*: "
                 f"{meta.get('tests_identified', '?')} Phase I tests of the GM XIII wheel at 253 N (the load is in the caption), "
                 + (f"{kinds.get('pass', 0)} passes, {kinds.get('portion', 0)} further portions of those passes (the second "
                    f"groups of five tests, row kind `portion`), {kinds.get('pooled-pass', 0)} passes that average three Report 1 tests, "
                    f"and {kinds.get('average', 0)} printed average lines. Each pass gives the towed and self-propelled "
                    "points and two blocks at the slips printed in each line (x-percent slip)." if fam == "wheel5" else
                    f"{kinds.get('portion', 0)} sand portions of passes whose Lunar soil simulant portions are in Table 5 (each "
                    f"line's `same_run_as` names it, so a run counts once) and {kinds.get('average', 0)} printed average lines. "
                    "Each gives the slip, P/W, M/(W r_e), PN and sinkage of two constant-slip portions."))
    elif r["test_type"] == "wheel":
        b.append(f"The report's {fig_label(fid)}, *{esc(d['wes_tables'].get(fid, {}).get('title_as_printed', ''))}*: "
                 f"{meta.get('tests_identified', '?')} tests of the {esc(r['penetrator_printed'].split(';')[0])} on soil condition "
                 f"{r['soil_no']} of a crushed-basalt lunar soil simulant, {kinds.get('pass', 0)} passes and "
                 f"{kinds.get('average', 0)} printed average lines. A pass gives the towed point, the self-propelled point, "
                 "and the pull coefficient P/W, the torque coefficient M/(W r_e), the power number PN and the sinkage at 20 and "
                 "50 percent slip, where the report prints them: some passes print dashes for some or all of these.")
    else:
        b.append(f"The report's {fig_label(fid)}, *{esc(d['wes_tables'].get(fid, {}).get('title_as_printed', ''))}*: "
                 f"{kinds.get('load-case', 0)} load cases of the wheels {esc(r['penetrator_printed'])}, measured under static "
                 "load; width, diameter, effective and rolling radius, section height unloaded and loaded, deflection and "
                 "contact pressure.")
    b.append("")
    soil_txt = (f"{r['soil_no']}; relative density {r['dr_printed']}" if r["soil_no"] and r["dr_printed"] else
                r["soil_no"] or r["state_printed"] or "none (static test)")
    soil_txt = esc(soil_txt)
    if r["soil_no"] and any(x["soil_no"] == r["soil_no"] for x in d.get("wes_soils", [])):
        soil_txt += f" ([the condition's measured properties](../materials/index.qmd#wes-{r['soil_no'].lower()}))"
    facts = [["soil condition", soil_txt],
             ["apparatus", esc(r["apparatus"])], ["wheel", esc(r["penetrator_printed"])], ["test section", esc(r["bin_printed_in"])],
             ["loads", esc(r["loading"])], ["speeds and test technique", esc(r["rate_printed"])],
             ["setup", SETUP_WORDS.get(r["setup_status"], r["setup_status"])]]
    b.append(table(["", "as printed in the report"], [x for x in facts if x[1]]))
    b.append("")
    b.append("## Data")
    b.append("")
    b.append(f"Download: [runs.csv](../files/data/experiments/{i}/runs.csv) ({len(rows)} printed lines: every printed value "
             "as printed and in SI, each line's kind, its test and how the test was identified, and its status) and "
             f"[runs.json](../files/data/experiments/{i}/runs.json) (units, factors, the identity and average rules, the check "
             "status). A blank in the table below is blank on the page; a dash is printed where the report gives no value. "
             "A line's `status` in runs.csv is its transcription status (agreed: the two transcriptions agree on every cell; "
             "resolved: its disputed cells were settled by fresh readers; pending-review: a cell is unresolved or "
             "unreadable), not a human check; `human_check` says whether a person has checked it.")
    b.append("")
    # values shown with their printed precision: a dimensionless or SI-printed value is its printed token (0.40 stays
    # 0.40); a value printed in cm is shown in mm, the printed digits times ten (1.1 cm is 11 mm)
    def asp(x, col):
        v = (x.get(f"{col}_printed") or "").strip()
        return "-" if v in ("-", "–", "—") else v
    def cm_mm(x, col):
        v = asp(x, col)
        try:
            return f"{float(v) * 10:.{max(len(v.split('.')[1]) - 1, 0) if '.' in v else 0}f}"
        except ValueError:
            return v
    nw = lambda s: f"[{s}]{{.nw}}" if s else ""
    def si4(x, col, f=1.0):   # a value printed in customary units, shown in SI to four significant digits
        v = x.get(col, "")
        return f"{float(v) * f:.4g}" if v else ("-" if f"{col}: dash" in (x.get("si_empty") or "") else "")
    if fam == "wheel1":
        tbl = [[nw(x["line"]), x.get("wheel", ""), nw(x["test"] or ("average" if x["row_kind"] == "average" else "")),
                x["pass_no_printed"], x.get("soil", ""), asp(x, "s20_P_W"), asp(x, "s20_M_Wre"), asp(x, "s20_PN"),
                asp(x, "s50_P_W")] for x in rows if x["row_kind"] != "heading"]
        b.append(table(["line", "wheel", "test", "pass", "soil", "P/W at 20% slip", "M/(W r_e) at 20% slip",
                        "PN at 20% slip", "P/W at 50% slip"], tbl))
    elif fam == "wstat1":
        tbl = [[nw(x["line"]), x["wheel"], si4(x, "load_N"), si4(x, "d_m", 1000), si4(x, "re_m", 1000),
                si4(x, "deflection_m", 1000), si4(x, "contact_pressure_Pa", 1e-3)] for x in rows]
        b.append(table(["line", "wheel", "load (N)", "diameter (mm)", "effective radius (mm)", "deflection (mm)",
                        "contact pressure (kPa)"], tbl))
        b.append("")
        b.append("The table is printed in inches, pounds and psi; the values above are converted with exact factors "
                 "(1 in = 0.0254 m, 1 lbf = 4.4482216152605 N) and shown to four significant digits; runs.csv keeps the "
                 "printed values.")
    elif fam == "wheel5":
        kind_word = {"pass": "", "portion": "portion", "pooled-pass": "pooled", "average": "average"}
        tbl = [[nw(x["line"]), nw(x["test"] or ("pooled" if x["row_kind"] == "pooled-pass" else
                                                 "average" if x["row_kind"] == "average" else "?")),
                x["pass_no_printed"], kind_word.get(x["row_kind"], x["row_kind"]), asp(x, "v_m_s"), asp(x, "x1_slip_pct"),
                asp(x, "x1_P_W"), asp(x, "x1_M_Wre"), cm_mm(x, "x1_sink_cm")] for x in rows]
        b.append(table(["line", "test", "pass", "line kind", "speed (m/s)", "slip (%), first block", "P/W", "M/(W r_e)",
                        "sinkage (mm)"], tbl))
    elif fam == "wheel6":
        tbl = [[nw(x["line"]), nw(x["test"] or ("average" if x["row_kind"] == "average" else "?")), x["pass_no_printed"],
                asp(x, "v_m_s"), asp(x, "c1_slip_pct"), asp(x, "c1_P_W"), asp(x, "c1_M_Wre"), cm_mm(x, "c1_sink_cm"),
                nw(x.get("same_run_as", "").replace("wes2-wheel-t5:", "Table 5, line "))] for x in rows]
        b.append(table(["line", "test", "pass", "speed (m/s)", "slip (%), first portion", "P/W", "M/(W r_e)", "sinkage (mm)",
                        "same run as"], tbl))
        b.append("")
        b.append("The table above shows the first constant-slip portion; the second portion of each line is in runs.csv "
                 "(columns c2_*), including lines whose first portion is printed as dashes.")
    elif r["test_type"] == "wheel":
        tbl = [[nw(x["line"]), nw(x["test"] or ("average" if x["row_kind"] == "average" else "?")), x["pass_no_printed"],
                asp(x, "load_N"), asp(x, "v_m_s"), asp(x, "s20_P_W"), asp(x, "s20_M_Wre"), cm_mm(x, "s20_sink_cm"),
                x.get("fender", "")] for x in rows]
        b.append(table(["line", "test", "pass", "load (N)", "speed (m/s)", "P/W at 20% slip", "M/(W r_e) at 20% slip",
                        "sinkage at 20% slip (mm)", "fender"], tbl))
    else:
        tbl = [[nw(x["line"]), x["wheel"], asp(x, "load_N"), cm_mm(x, "d_cm"), cm_mm(x, "re_cm"),
                cm_mm(x, "h_minus_h_loaded_cm"), asp(x, "contact_pressure_kN_m2")] for x in rows]
        b.append(table(["line", "wheel", "load (N)", "diameter (mm)", "effective radius (mm)", "deflection (mm)",
                        "contact pressure (kPa)"], tbl))
    b.append("")
    if r["test_type"] == "wheel":   # what the report fixes and what a user must choose (corpus/wes-m71-10-setup-facts.md)
        b += ["## Setting up a virtual experiment", ""]
        if fam in ("wheel5", "wheel6"):   # Phase I: three slip programs, the sand lanes, a short LSS lane
            b += ["1. Test techniques (the Type of Test column): CPS, classical programmed slip, as in Phase II; RS and MPS "
                  "held the carriage speed constant within a test and raised the wheel speed once the wheel had traveled 1 m "
                  "(3.3 ft) or more on the LSS (RS at 0.19 to 0.36 m/s², slip up about 7 to 9 percent; MPS at 0.25 to 0.78 "
                  "m/s²) (WES M-71-10 Rpt. 2, printed 12 and 13, PDF 25 and 26).",
                  "2. The lanes: a bin of air-dry, dense Yuma sand led into the LSS bin, and in certain Phase I tests a third "
                  "Yuma sand bin followed it (printed 5, PDF 18); \"because of the restricted length of the LSS lane\", "
                  "constant-slip data on LSS exist for only some tests (printed 13, PDF 26).",
                  "3. The wheel GM XIII: Report 2 Table 4 ([wes2-wstat-t4](wes2-wstat-t4.qmd)) and Report 1 Table 4 "
                  "([wes1-wstat-t4](wes1-wstat-t4.qmd)).",
                  "4. Not printed: a formula for slip and the radius that turns wheel rotation into wheel speed, the bins' "
                  "widths and depths, and the slip history of each pass."]
        elif src == "wes-m71-10-rpt2" and fam in ("wheel", ""):
            b += ["1. Test technique, classical programmed slip (CPS): \"The carriage was slowed at a programmed, uniform rate "
                  "(wheel speed was approximately constant during the test)\", from negative slip through the towed point "
                  "(torque zero), zero slip and the self-propelled point (pull zero) up to 90 or 100 percent slip "
                  "(WES M-71-10 Rpt. 2, printed 10, PDF 23). The speed column is printed as v_w or v_a (Constant).",
                  "2. The wheel: its width, diameter, loaded section height, deflection and effective and rolling radii at "
                  "each load are in [wes2-wstat-t4](wes2-wstat-t4.qmd) (Table 4); r_e is computed by the table's footnote "
                  "formula, r_r is listed separately.",
                  f"3. The soil: the condition's before-traffic statistics are on the [soils page](../materials/index.qmd#wes-"
                  f"{(r['soil_no'] or 'lss4').lower()}); the soil data per test and pass (Table 2) are not yet transcribed.",
                  "4. The bed: \"The soil was processed in place before each test by plowing it with a seed fork to a depth "
                  "of 30 cm (12 in.) and applying compaction with a surface vibrator until the desired density was reached\" "
                  "(printed 5, PDF 18). The only test-section length printed is about 7 m (22 ft), in a Phase I sentence (printed 5, "
                  "PDF 18); no Phase II length, width or soil depth is printed.",
                  "5. The fender: in the tests marked CPS*, \"during the first passes ... the right-front fender was attached to "
                  "the wheel, and during the second passes, the right-rear fender\"; in the four-pass tests with the chevrons "
                  "reversed (CPS**), rear, front, rear, front on passes 1 to 4 (printed 13 and 14, PDF 26 and 27).",
                  "6. Not printed: a formula for slip and the radius that turns wheel rotation into wheel speed, the wheel "
                  "and fender geometry beyond Table 4, the axle constraints, and the slip history of each pass (the continuous "
                  "records were sent to NASA's Marshall Space Flight Center, printed 14, PDF 27)."]
        else:
            b += ["1. Report 1's test techniques, wheels, load and bed preparation are in section B of the setup facts below; "
                  "the table prints no load, speed or sinkage.",
                  "2. Not printed: a formula for slip and the radius that turns wheel rotation into wheel speed, the bin's "
                  "dimensions, the wheel geometry beyond Table 4, and the slip history of each pass."]
        b += ["", "Every setup fact the two reports print, each cited and tagged by how many readers stated it, and the list "
              "of what a simulator user must still choose: [WES setup facts](../sources/wes-setup.qmd).", ""]
    notes = [x for x in d.get("wes_notes", []) if x["table"] == fid]
    if notes:
        b += ["## Notes on the printed table", "",
              "Places where the report's printed numbers disagree with each other or with its text, or could not be read. "
              "The values above stay as printed; nothing is corrected.", ""]
        b += [f"{k + 1}. " + (f"Line {x['line'].replace(';', ', ')}: " if x["line"] else "") + f"{x['note']} ({x['found_by']})."
              for k, x in enumerate(notes)]
        b.append("")
    b.append("## Source pages")
    b.append("")
    b.append(f"{wes_cite(d, fid)}, *{esc(d['wes_tables'].get(fid, {}).get('title_as_printed', ''))}*, from "
             f"{wes_source_line(d, src)}. Each sheet is shown upright; click to enlarge.")
    b.append("")
    b.append("::: {layout-ncol=2}")
    for p in wes_sheet_pages(d, fid):
        b.append(wes_thumb(d, src, p))
        b.append("")
    b.append(":::")
    b.append("")
    b.append("## How to cite")
    b.append("")
    b.append(f"Cite the release of this collection used, the record id `{i}`, and the source: {wes_cite(d, fid)}.")
    b.append("")
    b.append(f"<small>How the table was read, compared and identified is on the [provenance page](../review/{i}.qmd).</small>")
    yaml = OrderedDict([("subtitle", f"{fig_label(fid)} of WES Report {WES[src]['n']}; record {i}"), ("record", i),
                        ("kind", r["kind"]), ("test-type", TYPE_NAME.get(r["test_type"], r["test_type"])),
                        ("family", r["soil_family"]), ("state", r["soil_no"]), ("printed-label", r["test_label_printed"]),
                        ("evidence", r["evidence"]), ("setup", SETUP_WORDS.get(r["setup_status"], r["setup_status"])),
                        ("record-status", r["status"]), ("priority", r["priority"]), ("mcc", r["mcc_relevant"])])
    return page(wes_title(d, r),"\n".join(b), [f"data/experiments/{i}/runs.csv", f"data/experiments/{i}/runs.json",
                                             "data/experiments/index.csv", f"corpus/{src}/tables.csv"], extra_yaml=yaml, depth=1)


def page_wes_provenance(d, r):
    i = r["experiment_id"]
    meta = d["runs"].get(i, {}).get("meta", {})
    b = [f"Record [{i}](../experiments/{i}.qmd).", "",
         f"Method: {meta.get('method', '')}.", "",
         f"Lines: {meta.get('lines', 0)} ({', '.join(f'{v} {k}' for k, v in meta.get('by_row_kind', {}).items())}); status: "
         f"{', '.join(f'{v} {k}' for k, v in meta.get('by_status', {}).items())}.", ""]
    if meta.get("identity"):
        b += [f"Identity of the tests: {meta['identity']}.", ""]
    if meta.get("averages"):
        b += [f"Averages: {meta['averages']}.", ""]
    if meta.get("marks"):
        b += ["Marks: " + "; ".join(f"`{k}` {v}" for k, v in meta["marks"].items()) + ".", ""]
    b += [f"Check status: {meta.get('check_status', {}).get('statement', '')}", "",
          f"The two transcriptions, their comparison and the review are in the repository under "
          f"`extractions/claude/{meta.get('batch', '')}/`, `extractions/codex/{meta.get('batch', '')}/` and "
          f"`qa/{meta.get('batch', '')}/` (`review.md`)."]
    return page(f"Provenance of {i}", "\n".join(b), [f"data/experiments/{i}/runs.json"], depth=1)


# ----------------------------------------------------------------------------- main

def generate(out_dir: Path, d, private_paths=()):
    """Write every page under out_dir. private_paths: the public release's exclusions (see PRIVATE)."""
    global PRIVATE
    PRIVATE = tuple(private_paths)
    pages = {"index.qmd": page_index(d), "decisions.qmd": page_decisions(d), "experiments/index.qmd": page_experiments_index(d),
             "figures/index.qmd": page_figures(d), "materials/index.qmd": page_materials(d), "sources/index.qmd": page_sources(d),
             "records/source-search.qmd": page_source_search(d),
             "review/index.qmd": page_review(d), "records/index.qmd": page_records(d), "about/index.qmd": page_about(d),
             "contribute/index.qmd": page_contribute(d), "glossary/index.qmd": page_glossary(d), "simulate/index.qmd": page_simulate(d)}
    for r in d["experiments"]:
        card = r["experiment_id"] == PILOT_RECORD   # the pilot of the card template; the rest after Dan's look
        if r["source_id"] in WES:   # the WES wheel tables have a page of their own (D-057)
            pages[f"experiments/{r['experiment_id']}.qmd"] = page_wes_record(d, r)
            pages[f"review/{r['experiment_id']}.qmd"] = page_wes_provenance(d, r)
            continue
        pages[f"experiments/{r['experiment_id']}.qmd"] = page_experiment_card(d, r) if card else page_experiment(d, r)
        pages[f"review/{r['experiment_id']}.qmd"] = page_record_provenance(d, r)
    pages["insights/index.qmd"] = page_insights_index(d)
    for name in d["insights"]:
        pages[f"insights/{name[:-3]}.qmd"] = page_insight(d, name)
    pages["methods/index.qmd"] = page_methods_index(d)
    pages["methods/data-organization.qmd"] = page_methods_doc(d, "Data organization and conventions", "docs/DATA-ORGANIZATION.md")
    if not private("AGENTS.md"):
        pages["methods/agents.qmd"] = page_methods_doc(d, "Guide for agents", "AGENTS.md")
    if not private("docs/ROADMAP.md"):
        pages["roadmap.qmd"] = page_methods_doc(d, "Roadmap", "docs/ROADMAP.md")
    pages["open-questions.qmd"] = page_methods_doc(d, "Open questions", "docs/OPEN-QUESTIONS.md")
    if (ROOT / WES_SETUP).exists():   # the WES setup facts, each cited and tagged by how many readers stated it (D-057)
        # The facts file is the working list of the AI session that compiled it, and says "I" for that session; this
        # preface says so, with the check status, so a reader does not take the list for a checked document (11-28)
        pages["sources/wes-setup.qmd"] = page(
            "WES wheel tests: setup facts for virtual experiments",
            "::: {.callout-note}\n## Human check pending\nThis list gathers, from the two WES reports (Technical Report "
            "M-71-10, Reports 1 and 2), the facts that a virtual experiment of a WES wheel test needs, each with the page "
            "that prints it. A separate AI session (Claude) compiled the list from the notes of the two AI readings of the "
            "reports and from the scanned pages; where the list says \"I\", it means that session. No human reviewer has "
            "checked these facts yet.\n:::\n\n" + wes_setup_body(), [WES_SETUP])
    pages["downloads/index.qmd"] = page_downloads(d)
    bad = {rel: undefined_terms(pages[rel]) for rel in PILOT_PAGES}
    bad = {rel: codes for rel, codes in bad.items() if codes}
    if bad:
        sys.exit("codes used without a definition on the page (plan v3, A2.3): "
                 + "; ".join(f"{rel}: {', '.join(c)}" for rel, c in bad.items()))
    for rel, text in pages.items():
        p = out_dir / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text.replace("\r\n", "\n") + "\n", encoding="utf-8", newline="\n")
    return pages


def missing_images(d):
    """What the image cache lacks that the pages link (an empty list when it is complete enough to write them). Pages link
    page images, plots and the overlay anchors only when the cache holds them, so pages written without them would silently
    lose those links (Codex's review of the export, 2026-11-23, rounds 2 and 3). Shared by main and by
    tools/make_public_release.py. A checkout of the public repository has no images (they are generated, git ignores them)."""
    need = [n for n, k in (("Volume I page thumbnails", "thumbs"), ("Volume II page thumbnails", "thumbs2"), ("plots", "plots"),
                           ("overlays", "overlays")) if not d[k]]
    need += [f"the overlay {k}" for k in (START_OVERLAY,) if d["overlays"] and k not in d["overlays"]]
    need += [f"the plot of {i}" for i in d["observations"] if d["plots"] and i not in d["plots"]]
    # the sheets of every WES table a record shows (D-057; Codex's review, 2026-11-26: preflight passed without them)
    for r in d["experiments"]:
        if r["source_id"] in WES:
            fid = d["runs"].get(r["experiment_id"], {}).get("meta", {}).get("figure_id", "")
            need += [f"the {WES[r['source_id']]['short']} page image p{p:04d} (tools/render_pages.py --rotate 90)"
                     for p in wes_sheet_pages(d, fid) if f"p{p:04d}" not in d["wes_thumbs"].get(r["source_id"], {})]
    return need


def main(argv):
    d = load()
    missing = missing_images(d)
    if missing and "--allow-missing-images" not in argv:
        sys.exit(f"the image cache under work/site-cache lacks {', '.join(missing[:8])}"
                 + (f" and {len(missing) - 8} more" if len(missing) > 8 else "") + ": render the page images "
                 "(tools/render_pages.py, into work/site-cache/<source>/thumb110/) and the plots and overlays "
                 "(tools/figures/build_plot_cache.py) first, or pass --allow-missing-images to write pages without them")
    if "--check" in argv:
        tmp = Path(tempfile.mkdtemp(prefix="site-check-"))
        try:
            pages = generate(tmp, d)
            bad = []
            for rel in pages:
                a, b = (SITE / rel), (tmp / rel)
                if not a.exists():
                    bad.append(f"missing in site/: {rel}")
                elif a.read_bytes() != b.read_bytes():
                    bad.append(f"differs: {rel}")
            for p in SITE.rglob("*.qmd"):
                rel = p.relative_to(SITE).as_posix()
                if rel not in pages and not rel.startswith("_"):
                    bad.append(f"not generated by this script: {rel}")
            print("\n".join(bad) if bad else f"site/ matches a fresh generation ({len(pages)} pages)")
            return 1 if bad else 0
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    pages = generate(SITE, d)
    copied, missing_thumbs = copy_thumbs(d, SITE)
    print(f"wrote {len(pages)} pages under {SITE.relative_to(ROOT)}; copied {copied} thumbnails; "
          f"{len(missing_thumbs)} thumbnails missing from the cache" + (f": {', '.join(missing_thumbs)}" if missing_thumbs else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
