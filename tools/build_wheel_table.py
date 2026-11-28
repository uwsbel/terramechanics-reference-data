"""Write the record of a printed WES wheel table (kind `run-table`, D-057): data/experiments/<id>/runs.csv and runs.json,
from the cells two blind transcriptions agreed on (qa/<batch>/agreed-<table>.csv, written by
`tools/diff_tables.py --mark-disputed --literal`) and the disputed cells settled by fresh readers
(qa/<batch>/settled-<table>.csv).

    python tools/build_wheel_table.py tables-wes-b1 --table t8 --family wheel --experiment wes2-wheel-t8 \
        --figure W2-T8 --source wes-m71-10-rpt2 --marks "*=fender" --sheets 93,94,95
    python tools/build_wheel_table.py tables-wes-b1 --table t4 --family wstat --experiment wes2-wstat-t4 \
        --figure W2-T4 --source wes-m71-10-rpt2 --sheets 82

A builder of its own, apart from tools/build_run_table.py (the Bendix tables), because the WES tables print blanks,
dashes and average lines, and the design below was reviewed by Codex (2026-11-25; decisions
3 to 9 of the WES working log, which is not published). Every input is validated before anything is written.

1. **Printed and SI apart.** Every transcribed cell is kept as printed in `<column>_printed`; the SI column beside it
   holds a finite number or nothing, and `si_empty` says why a value column is empty (`blank`, `dash`, `unreadable`,
   `unresolved`, `not-a-number`). A dash is printed where no value is given; a blank is blank on the page.
2. **Row kinds.** `pass` (one pass of a wheel test), `load-case` (one load of a wheel in a static table), `average` (a
   printed average line, kept as printed; which lines it summarizes is not inferred), `unknown` (the readers did not
   agree on what the line is). Counts of tests and passes leave averages out.
3. **Test identity only where the page proves it.** `test_no` is the full test number when it is printed on the line
   (basis `printed`); when an abbreviated number is printed (`-064-6`), the prefix of the full number printed at the
   head of its group, the nearest full number above on the same sheet (basis `abbreviation`; agreed with Codex,
   2026-11-26: the ruled groups print one full number and abbreviate the rest); when the line
   is blank and continues the test of the line directly above (same sheet, that line a pass of a known test, the pass
   number one higher) (basis `continued`). Otherwise `unknown`. `identity_anchor` is the line where the full number
   that identifies the test (or gives an abbreviation its prefix) is printed. A static table's wheel is carried the same way within its printed group (basis `continued`).
4. **Marks.** `marks_printed` keeps the asterisks printed on the line; `--marks "*=fender;**=fender, chevrons reversed"`
   gives the footnote's meaning. `fender` is `yes` when a line of the identified test carries a mark that means a
   fender, `no` when the test's number is printed and no line of it is marked, `unknown` otherwise.
5. **Status.** `agreed` (no disputed cell), `resolved` (every disputed cell settled), `pending-review` (a disputed cell
   unsettled or a digit unreadable). A settled cell needs, in settled-<table>.csv, the readings of the two fresh readers;
   the rule: a value counts when at least two of the four readings (the two originals and the two fresh) agree on it,
   at least one of them fresh, and no other value has as many.
6. **Coverage.** `--sheets` gives the PDF page of each sheet in order; the line count of each sheet must equal the
   agreed inventory's data and average rows (qa/inventory-wes-b1/agreed-sheets.csv).
7. **Check status** (D-057): counts over the numeric value cells; `checked` is a cell with any recorded human verdict
   (qa/audits.csv), `confirmed` a cell two people found ok. runs.json carries the sentence every page of the source shows.
"""
import argparse
import csv
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from to_si import FACTORS  # noqa: E402
from ingest_review import pair_outcome  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _slip_block(p, label):
    return [
        (f"{p}_slip_pct", f"{label}: slip", "percent", "none", f"{p}_slip"),
        (f"{p}_P_W", f"{label}: pull coefficient P/W", "none", "none", f"{p}_P_W"),
        (f"{p}_M_Wre", f"{label}: torque coefficient M/(W r_e)", "none", "none", f"{p}_M_Wre"),
        (f"{p}_PN", f"{label}: power number PN", "none", "none", f"{p}_PN"),
        (f"{p}_sink_cm", f"{label}: sinkage", "cm", "m", f"{p}_sinkage_m"),
    ]


FULL_A = re.compile(r"^[A-Z]\d{2}-\d{3}-\d$")   # Report 2's full test number, A71-068-6

# transcription column -> (quantity, printed unit, SI unit, SI column)
WHEEL = [
    ("v_m_s", "wheel or carriage speed v_w or v_a (constant)", "m_s", "m_s", "speed_m_s"),
    ("accel_m_s2", "acceleration", "m_s2", "m_s2", "accel_m_s2"),
    ("load_N", "wheel load W", "N", "N", "load_N"),
    ("tow_PT_W", "towed point: towed pull coefficient P_T/W", "none", "none", "tow_PT_W"),
    ("tow_slip_pct", "towed point: slip", "percent", "none", "tow_slip"),
    ("tow_sink_cm", "towed point: sinkage", "cm", "m", "tow_sinkage_m"),
    ("sp_PN", "self-propelled point: power number PN_sp", "none", "none", "sp_PN"),
    ("sp_slip_pct", "self-propelled point: slip", "percent", "none", "sp_slip"),
    ("sp_sink_cm", "self-propelled point: sinkage", "cm", "m", "sp_sinkage_m"),
] + _slip_block("s20", "20 percent slip") + _slip_block("s50", "50 percent slip")

STATIC = [
    ("load_N", "wheel load", "N", "N", "load_N"),
    ("b_cm", "unloaded width b", "cm", "m", "b_m"),
    ("d_cm", "unloaded diameter d", "cm", "m", "d_m"),
    ("re_cm", "effective radius r_e", "cm", "m", "re_m"),
    ("rr_cm", "rolling radius r_r", "cm", "m", "rr_m"),
    ("h_cm", "unloaded section height h", "cm", "m", "h_m"),
    ("h_loaded_cm", "loaded section height h'", "cm", "m", "h_loaded_m"),
    ("h_minus_h_loaded_cm", "deflection h - h'", "cm", "m", "deflection_m"),
    ("delta_pct", "deflection delta", "percent", "none", "delta"),
    ("contact_pressure_kN_m2", "contact pressure", "kN_m2", "Pa", "contact_pressure_Pa"),
]

# Report 1 (Green and Melzer): Table 5 prints no speed, load or sinkage, and a third characteristic point, PN at 15
# degrees, each point with its slip; Table 4 is printed in inches, pounds and psi
WHEEL1 = [
    ("tow_PT_W", "towed point: towed pull coefficient P_T/W", "none", "none", "tow_PT_W"),
    ("tow_slip_pct", "towed point: slip", "percent", "none", "tow_slip"),
    ("sp_PN", "self-propelled point: power number PN_sp", "none", "none", "sp_PN"),
    ("sp_slip_pct", "self-propelled point: slip", "percent", "none", "sp_slip"),
    ("pn15_PN", "power number PN_15 (the 15-degree point)", "none", "none", "pn15_PN"),
    ("pn15_slip_pct", "slip at PN_15", "percent", "none", "pn15_slip"),
    ("s20_P_W", "20 percent slip: pull coefficient P/W", "none", "none", "s20_P_W"),
    ("s20_M_Wre", "20 percent slip: torque coefficient M/(W r_e)", "none", "none", "s20_M_Wre"),
    ("s20_PN", "20 percent slip: power number PN", "none", "none", "s20_PN"),
    ("s50_P_W", "50 percent slip: pull coefficient P/W", "none", "none", "s50_P_W"),
    ("s50_M_Wre", "50 percent slip: torque coefficient M/(W r_e)", "none", "none", "s50_M_Wre"),
    ("s50_PN", "50 percent slip: power number PN", "none", "none", "s50_PN"),
    # the constant-slip tests print their values as a sentence across the columns ("Constant Slip Average = 25.0
    # P_25%/W = 0.30; ..."); their values come from a supplement batch (tables-wes-b3cs; --supplement)
    ("cs_slip_pct", "constant-slip test: the constant slip", "percent", "none", "cs_slip"),
    ("cs_P_W", "constant-slip test: pull coefficient P/W", "none", "none", "cs_P_W"),
    ("cs_M_Wre", "constant-slip test: torque coefficient M/(W r_e)", "none", "none", "cs_M_Wre"),
    ("cs_PN", "constant-slip test: power number PN", "none", "none", "cs_PN"),
]
STATIC1 = [
    ("print_length_in", "tire print length", "in", "m", "print_length_m"),
    ("print_width_in", "tire print width", "in", "m", "print_width_m"),
    ("contact_area_in2", "contact area", "in2", "m2", "contact_area_m2"),
    ("rr_in", "rolling radius r_r", "in", "m", "rr_m"),
    ("re_in", "effective radius r_e", "in", "m", "re_m"),
    ("h_in", "unloaded section height h", "in", "m", "h_m"),
    ("h_loaded_in", "loaded section height h'", "in", "m", "h_loaded_m"),
    ("d_in", "carcass diameter d", "in", "m", "d_m"),
    ("load_lb", "wheel load", "lbf", "N", "load_N"),
    ("contact_pressure_psi", "contact pressure", "psi", "Pa", "contact_pressure_Pa"),
    ("deflection_in", "deflection, computed", "in", "m", "deflection_m"),
    ("deflection_pct", "deflection", "percent", "none", "delta"),
]

WHEEL5 = [c for c in WHEEL if c[0] in ("v_m_s", "accel_m_s2") or c[0].startswith(("tow_", "sp_"))] \
    + _slip_block("x1", "first x-percent slip block") + _slip_block("x2", "second x-percent slip block")
WHEEL6 = [WHEEL[0]] + _slip_block("c1", "first constant-slip portion") + _slip_block("c2", "second constant-slip portion")

# full: a printed full test number; heading: a column holding centered heading lines (a wheel's name), which name the
# wheel of the lines below on the same sheet; carry: columns printed once per group and carried down the sheet until the
# next printed value, heading or average line
FAMILIES = {
    "wheel": {"ident": "test_no", "text": ["test_no", "test_type", "pass_no"], "cols": WHEEL, "row": "pass",
              "full": FULL_A, "heading": None, "carry": []},
    "wheel1": {"ident": "test_no", "text": ["heading", "test_no", "pass_no", "soil"], "cols": WHEEL1, "row": "pass",
               "full": re.compile(r"^\d{3}-\d$"), "heading": "heading", "carry": ["soil"]},
    "wstat": {"ident": "wheel", "text": ["wheel"], "cols": STATIC, "row": "load-case", "full": None, "heading": None,
              "carry": []},
    "wstat1": {"ident": "tire_code", "text": ["tire_code"], "cols": STATIC1, "row": "load-case", "full": None,
               "heading": None, "carry": []},
    # Report 2 Table 5 (Phase I, GM XIII on LSS4): no load column (253 N in the caption), two "x-Percent Slip" blocks
    "wheel5": {"ident": "test_no", "text": ["test_no", "test_type", "pass_no"], "cols": WHEEL5, "row": "pass",
               "full": FULL_A, "heading": None, "carry": []},
    # Report 2 Table 6 (Phase I, the sand portions): two constant-slip portions
    "wheel6": {"ident": "test_no", "text": ["test_no", "test_type", "pass_no"], "cols": WHEEL6, "row": "pass",
               "full": FULL_A, "heading": None, "carry": []},
}
DASHES = {"-", "–", "—"}
ABBR = re.compile(r"^-\d{3}-\d$")
SETTLED_COLS = ["line", "column", "original_a", "original_b", "fresh_1", "fresh_2", "fresh_readers", "value", "rule_note"]


def marks_of(s):
    m = re.search(r"\*+", s or "")
    return m.group(0) if m else ""


def strip_marks(s):
    return (s or "").replace("*", "").strip()


VALUE_MARK = re.compile(r"\s*([†‡§*]+)$")   # a footnote mark printed after a value: dagger, double dagger, section, star


def value_mark(s):
    m = VALUE_MARK.search((s or "").strip())
    return m.group(1) if m else ""


def number(s):
    """(float or None, reason when None) for a printed token; a footnote mark after the value (5.9†) is not part of it."""
    s = VALUE_MARK.sub("", (s or "").strip())
    if not s:
        return None, "blank"
    if s in DASHES:
        return None, "dash"
    if "?" in s or re.fullmatch(r"-?\d+ \d+", s):   # a lost digit, or digits printed without their decimal point ("0 55")
        return None, "unreadable"
    try:
        x = float(s)
    except ValueError:   # words printed in a value column ("-- No Go --") are text; anything else, a malformed number
        return None, ("text" if re.search(r"[A-Za-z]", s) else "not-a-number")
    return (x, "") if math.isfinite(x) else (None, "not-a-number")


def settle(a, b, f1, f2):
    """The value at least two of the four readings agree on, at least one of them fresh, with no rival as strong."""
    votes = Counter(v for v in (a, b, f1, f2) if v != "")
    if not votes:
        return None
    best = max(votes.values())
    top = [v for v, n in votes.items() if n == best]
    if best >= 2 and len(top) == 1 and top[0] in (f1, f2):
        return top[0]
    return None


def statement(cells, checked, confirmed, unresolved):
    state = "Human check pending" if checked == 0 else "Human checks under way"
    return (f"Two independent AI transcriptions, compared. {state}. People have checked {checked} of {cells} values "
            f"({confirmed} confirmed by two people); {unresolved} {"value" if unresolved == 1 else "values"} unresolved.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batch")
    ap.add_argument("--table", required=True, help="t8 reads qa/<batch>/agreed-t8.csv and settled-t8.csv")
    ap.add_argument("--family", choices=sorted(FAMILIES), required=True)
    ap.add_argument("--experiment", required=True)
    ap.add_argument("--figure", required=True, help="the table's id, e.g. W2-T8")
    ap.add_argument("--source", required=True)
    ap.add_argument("--sheets", required=True, help="PDF page of each sheet, in order, e.g. 93,94,95")
    ap.add_argument("--marks", default="", help='what the footnotes say the marks mean, e.g. "*=fender;**=fender, chevrons reversed"')
    ap.add_argument("--supplement", default="", help="BATCH:TABLE: columns of some lines read in a batch of their own, "
                    "merged by line (Report 1 Table 5's constant-slip sentences, tables-wes-b3cs:t5cs)")
    ap.add_argument("--second-groups", action="store_true", help="blank-numbered passes right after the average that "
                    "closes a single test's group repeat that test's passes: row kind portion (Report 2 Table 5; decision 15)")
    ap.add_argument("--same-run-as", default="", help="a record whose pass lines hold the same physical runs (Table 6's "
                    "sand portions in wes2-wheel-t5): this table's pass lines become portions linked by test and pass")
    ap.add_argument("--pooled", default="", help="first..last line of a block whose pass values a footnote says average "
                                                 "several tests (Report 2 Table 5, 1-01..1-03); agreed with Codex, 2026-11-26")
    ap.add_argument("--out", default="data/experiments")
    ap.add_argument("--audits", default=str(ROOT / "qa" / "audits.csv"))
    a = ap.parse_args()
    fam = FAMILIES[a.family]
    COLS, ident = fam["cols"], fam["ident"]
    q = ROOT / "qa" / a.batch
    marks_meaning = dict(x.split("=", 1) for x in a.marks.split(";") if "=" in x)
    pages = [p.strip() for p in a.sheets.split(",")]

    # ---- inputs, validated before anything is written
    rows = list(csv.DictReader(open(q / f"agreed-{a.table}.csv", encoding="utf-8-sig", newline="")))
    if not rows or "disputed" not in rows[0]:
        sys.exit(f"qa/{a.batch}/agreed-{a.table}.csv: no rows or no `disputed` column (tools/diff_tables.py --mark-disputed --literal)")
    supp_settled = []
    if a.supplement:   # columns of some lines read in a batch of their own, merged by line (Report 1 Table 5's sentences)
        sb, _, st = a.supplement.partition(":")
        sq = ROOT / "qa" / sb
        srows = {r["line"]: r for r in csv.DictReader(open(sq / f"agreed-{st}.csv", encoding="utf-8-sig", newline=""))}
        scols = [c for c in next(iter(srows.values())) if c not in ("line", "disputed", "status")]
        known = {r["line"] for r in rows}
        if set(srows) - known:
            sys.exit(f"--supplement {a.supplement}: lines {sorted(set(srows) - known)} are not in the table")
        for r in rows:
            s = srows.get(r["line"], {})
            for c in scols:
                if (r.get(c) or "").strip():
                    sys.exit(f"--supplement: line {r['line']} column {c} has a value in both")
                r[c] = s.get(c, "")
            extra = [c for c in (s.get("disputed") or "").split(";") if c]
            r["disputed"] = ";".join([c for c in (r["disputed"] or "").split(";") if c] + extra)
        if (sq / f"settled-{st}.csv").exists():
            supp_settled = list(csv.DictReader(open(sq / f"settled-{st}.csv", encoding="utf-8-sig", newline="")))
    else:
        for r in rows:
            for c, *_ in COLS:
                r.setdefault(c, "")
    expected = ["line"] + fam["text"] + [c for c, *_ in COLS]
    missing_cols = [c for c in expected if c not in rows[0]]
    if missing_cols:
        sys.exit(f"agreed-{a.table}.csv lacks columns {missing_cols}")
    printed = [c for c in expected if c != "line"]
    lines = [r["line"] for r in rows]
    if len(set(lines)) != len(lines):
        sys.exit("repeated line keys in agreed csv")
    inv = [r for r in csv.DictReader(open(ROOT / "qa" / "inventory-wes-b1" / "agreed-sheets.csv", encoding="utf-8"))
           if r["report"] == a.source[-1] and r["pdf_page"] in pages]
    if len(inv) != len(pages):
        sys.exit(f"--sheets {a.sheets}: not every page is a sheet of the agreed inventory")
    by_page = {r["pdf_page"]: int(r["data_rows"]) + int(r["average_rows"] or 0) for r in inv}
    hcol = fam["heading"]
    heading_lines = {r["line"] for r in rows if hcol and (r.get(hcol) or "").strip()}
    for i, p in enumerate(pages, 1):   # the inventory counts data and average lines; heading lines are extra
        got = sum(1 for x in lines if (x.split("-")[0] if "-" in x else "1") == str(i) and x not in heading_lines)
        if got != by_page[p]:
            sys.exit(f"sheet {i} (PDF {p}): {got} lines transcribed, the inventory has {by_page[p]}")
    disputed_of = {r["line"]: [c for c in (r["disputed"] or "").split(";") if c] for r in rows}
    pooled_lines = set()
    if a.pooled:
        first, _, last = a.pooled.partition("..")
        if first not in lines or last not in lines or lines.index(first) > lines.index(last):
            sys.exit(f"--pooled {a.pooled}: not a range of lines of the table")
        pooled_lines = set(lines[lines.index(first): lines.index(last) + 1])
    settled = {}
    sp = q / f"settled-{a.table}.csv"
    if sp.exists() or supp_settled:
        srows = (list(csv.DictReader(open(sp, encoding="utf-8-sig", newline=""))) if sp.exists() else []) + supp_settled
        if srows and [c for c in SETTLED_COLS if c not in srows[0]]:
            sys.exit(f"settled-{a.table}.csv lacks columns {[c for c in SETTLED_COLS if c not in srows[0]]}")
        for s in srows:
            k = (s["line"], s["column"])
            if k in settled:
                sys.exit(f"settled-{a.table}.csv repeats {k}")
            if s["column"] not in disputed_of.get(s["line"], []):
                sys.exit(f"settled-{a.table}.csv settles {k}, which is not disputed")
            v = settle(s["original_a"], s["original_b"], s["fresh_1"], s["fresh_2"])
            if (v or "") != s["value"]:
                sys.exit(f"settled-{a.table}.csv {k}: value {s['value']!r} does not follow the rule (gives {v!r})")
            if v is not None:
                settled[k] = s
    meta_p = ROOT / "extractions" / "codex" / a.batch / "meta.json"
    if not meta_p.exists():
        sys.exit(f"{meta_p} missing")
    meta = json.loads(meta_p.read_text(encoding="utf-8-sig"))
    cell_audits = defaultdict(list)
    if Path(a.audits).exists():
        for r in csv.DictReader(open(a.audits, encoding="utf-8-sig", newline="")):
            parts = r["object"].split("/")
            if (r["batch"] == a.batch and r.get("column") == "position+value" and len(parts) == 6
                    and parts[0] == a.figure and parts[1] == "1" and parts[3] == "cell" and parts[4] == "agreed"):
                m = re.search(r"chunk (W\d+-\d+)", r.get("note", ""))
                cell_audits[(parts[5], parts[2])].append((r["auditor"], r["outcome"], m.group(1) if m else ""))

    # ---- values per line
    work = []
    for r in rows:
        line = r["line"]
        vals = {c: r.get(c, "") for c in printed}
        for c in disputed_of[line]:
            vals[c] = settled[(line, c)]["value"] if (line, c) in settled else ""
        unresolved = [c for c in disputed_of[line] if (line, c) not in settled]
        # an unreadable token (a lost digit, or digits printed without their point) leaves its line pending, as a dispute does
        unresolved += [c for c in printed if number(vals[c])[1] == "unreadable" and c not in unresolved]
        kind_cols = [c for c in (ident, "pass_no", hcol) if c and c in fam["text"]]
        kind_cells = [vals.get(c, "") for c in kind_cols]
        if any(c in unresolved for c in kind_cols):
            kind = "unknown"
        elif hcol and (vals.get(hcol) or "").strip():
            kind = "heading"
        elif any(strip_marks(v).lower().startswith("avg") for v in kind_cells):
            kind = "average"
        else:
            kind = fam["row"]
        if line in pooled_lines and kind == fam["row"]:
            kind = "pooled-pass"   # a pass whose values average several tests (a footnote says so; --pooled)
        work.append({"line": line, "vals": vals, "unresolved": unresolved, "kind": kind,
                     "sheet": line.split("-")[0] if "-" in line else "1"})
    # the tests a pooled block averages: the numbers printed down the block, abbreviations completed from its head
    pooled_tests = []
    for w in work:
        if w["line"] in pooled_lines:
            tok = strip_marks(w["vals"].get(ident, ""))
            if fam["full"] and fam["full"].match(tok):
                pooled_tests.append(tok)
            elif ABBR.match(tok) and pooled_tests:
                pooled_tests.append(pooled_tests[0].split("-")[0] + tok)

    # ---- wheel from the heading above, soil carried within its group (Report 1 Table 5)
    cur_wheel, cur_soil = {}, {}   # sheet -> (value, line)
    for w in work:
        sh = w["sheet"]
        w["wheel_from_heading"], w["carried"] = "", {}
        if w["kind"] == "heading":
            h = re.sub(r"\s*\(cont'?d\.?\)\s*$", "", w["vals"][hcol], flags=re.I).strip()
            cur_wheel[sh] = (h, w["line"]) if hcol not in w["unresolved"] else ("", w["line"])
            cur_soil.pop(sh, None)
            continue
        if w["kind"] in ("average", "unknown"):
            cur_soil.pop(sh, None)   # a group ends at its average line
        if hcol:
            w["wheel_from_heading"] = cur_wheel.get(sh, ("", ""))[0]
        for c in fam["carry"]:
            v = strip_marks(w["vals"].get(c, ""))
            if c in w["unresolved"]:
                w["carried"][c] = ("", "unknown")
                cur_soil.pop(sh, None)
            elif v:
                w["carried"][c] = (v, "printed")
                cur_soil[sh] = (v, w["line"])
            elif w["kind"] == fam["row"] and sh in cur_soil:
                w["carried"][c] = (cur_soil[sh][0], "continued")
            else:
                w["carried"][c] = ("", "unknown" if w["kind"] == fam["row"] else "")

    # ---- identity (decision 3)
    FULL = fam["full"]
    prev = None
    last_full = {}   # sheet -> (full number, its line)
    group_tests, closed = {}, None   # (test, anchor) of the lines since the last average line; those of the group it closed
    in_second = False
    for w in work:
        tok, w["test"], w["basis"], w["anchor"] = strip_marks(w["vals"][ident]), "", "unknown", ""
        if w["kind"] in ("average", "unknown", "heading", "pooled-pass") or w["line"] in pooled_lines:
            w["basis"] = "unknown" if w["kind"] == "unknown" else ""
            prev = None   # a test never continues across a printed average line, a heading or a pooled block
            if w["kind"] == "average" and group_tests:
                closed = (w["sheet"], dict(group_tests))
            if w["kind"] != "average" or group_tests:
                group_tests = {}
            if w["kind"] != "average":
                closed = None
            continue
        if ident in w["unresolved"]:
            prev, closed = None, None
            continue
        if (a.second_groups and ident == "test_no" and not tok and prev is None and closed
                and closed[0] == w["sheet"] and len(closed[1]) == 1):
            # a second group (decision 15, agreed with Codex): blank-numbered passes right after the average closing a
            # single test's group repeat that test's passes (constant-slip portions, or the lowest and highest slips)
            t, anc = next(iter(closed[1].items()))
            w["test"], w["basis"], w["anchor"], w["kind"] = t, "second-group", anc, "portion"
            in_second = True
            prev = w
            continue
        if ident == "test_no":
            if FULL.match(tok):
                w["test"], w["basis"], w["anchor"] = tok, "printed", w["line"]
                last_full[w["sheet"]] = (tok, w["line"])
            elif ABBR.match(tok) and w["sheet"] in last_full:
                head, head_line = last_full[w["sheet"]]
                w["test"], w["basis"], w["anchor"] = head.split("-")[0] + tok, "abbreviation", head_line
            elif not tok and prev and prev["sheet"] == w["sheet"] and prev["test"]:
                p0, p1 = number(prev["vals"].get("pass_no"))[0], number(w["vals"].get("pass_no"))[0]
                if p0 is not None and p1 is not None and p1 == p0 + 1:
                    w["test"], w["basis"], w["anchor"] = prev["test"], "continued", prev["anchor"]
                    if prev["kind"] == "portion":   # the next pass of a second group is a portion too
                        w["kind"] = "portion"
        else:   # a static table: the wheel printed once for its group of load cases
            if tok:
                w["test"], w["basis"], w["anchor"] = tok, "printed", w["line"]
            elif prev and prev["sheet"] == w["sheet"] and prev["test"]:
                w["test"], w["basis"], w["anchor"] = prev["test"], "continued", prev["anchor"]
        if w["test"] and w["kind"] != "portion":
            group_tests[w["test"]] = w["anchor"]
        prev = w

    # ---- the same physical runs in another record (Table 6's sand portions of Table 5's runs; decision 16)
    if a.same_run_as:
        other = list(csv.DictReader(open(ROOT / a.out / a.same_run_as / "runs.csv", encoding="utf-8", newline="")))
        first = {}
        for x in other:
            if x["row_kind"] == "pass" and x.get("test"):
                first.setdefault((x["test"], x["pass_no_printed"].strip()), x["line"])
        for w in work:
            if w["kind"] == fam["row"] and w["test"]:
                hit = first.get((w["test"], strip_marks(w["vals"].get("pass_no", ""))))
                if not hit:
                    sys.exit(f"line {w['line']}: no pass line of {w['test']} pass {w['vals'].get('pass_no')} in {a.same_run_as}")
                w["kind"], w["same_run"] = "portion", f"{a.same_run_as}:{hit}"

    # ---- marks and fender (decision 4)
    fender_marks = {m for m, meaning in marks_meaning.items() if "fender" in meaning}
    test_marks = defaultdict(set)
    test_printed_unmarked = set()
    for w in work:
        w["marks"] = "".join(marks_of(w["vals"].get(c, "")) for c in fam["text"])
        if w["test"]:
            if w["marks"]:
                test_marks[w["test"]].add(w["marks"])
            elif w["basis"] in ("printed", "abbreviation") and (
                    "test_type" not in fam["text"] or strip_marks(w["vals"].get("test_type", ""))):
                # evidence of no fender: the test's line prints its type without the mark; a test whose type is printed
                # on none of its lines (A71-102-6 in Table 7) stays unknown
                test_printed_unmarked.add(w["test"])

    # ---- output rows
    si_cols = [si for *_, si in COLS]
    extra = (["wheel"] if hcol else []) + [x for c in fam["carry"] for x in (c, f"{c}_basis")]
    out_cols = (["experiment_id", "line", "sheet_pdf_page", "row_kind", "test" if ident == "test_no" else "wheel",
                 "identity_basis", "identity_anchor"] + extra + ["marks_printed", "value_marks"]
                + (["marks_meaning"] if marks_meaning else []) + (["pooled_tests"] if pooled_lines else [])
                + (["same_run_as"] if a.same_run_as else [])
                + (["fender"] if fender_marks else []) + si_cols + ["si_empty"]
                + [f"{c}_printed" for c in printed] + ["status", "unresolved", "human_check", "audit", "record_check_status"])
    out_rows, n_cells, n_unres, checked, confirmed = [], 0, 0, 0, 0
    for w in work:
        o = {"experiment_id": a.experiment, "line": w["line"], "sheet_pdf_page": pages[int(w["sheet"]) - 1],
             "row_kind": w["kind"], ("test" if ident == "test_no" else "wheel"): w["test"],
             "identity_basis": w["basis"], "identity_anchor": w["anchor"], "marks_printed": w["marks"]}
        if hcol:
            o["wheel"] = w["wheel_from_heading"]
        for c in fam["carry"]:
            o[c], o[f"{c}_basis"] = w["carried"].get(c, ("", ""))
        # marks printed after values (5.9†): `<column><mark>` per marked cell
        vmarks = [(c, value_mark(w["vals"].get(c, ""))) for c, *_ in COLS if value_mark(w["vals"].get(c, ""))]
        o["value_marks"] = "; ".join(f"{c}{m}" for c, m in vmarks)
        if marks_meaning:   # the footnote's meaning of each mark printed on the line, so a flag travels with its values
            text_m = [marks_meaning[m] for m in (marks_of(w["vals"].get(c, "")) for c in fam["text"]) if m in marks_meaning]
            val_m = [f"{c}: {marks_meaning[m]}" for c, m in vmarks if m in marks_meaning]
            o["marks_meaning"] = "; ".join(text_m + val_m)
        if pooled_lines:
            o["pooled_tests"] = ";".join(pooled_tests) if w["line"] in pooled_lines else ""
        if a.same_run_as:
            o["same_run_as"] = w.get("same_run", "")
        if fender_marks:
            if w["kind"] == "average":
                o["fender"] = ""
            elif not w["test"]:
                o["fender"] = "unknown"
            elif test_marks[w["test"]] & fender_marks:
                o["fender"] = "yes"
            elif w["test"] in test_printed_unmarked:
                o["fender"] = "no"
            else:
                o["fender"] = "unknown"
        empties = []
        for c, _, fu, tu, si in COLS:
            v = w["vals"].get(c, "")
            x, why = number(v)
            if c in w["unresolved"]:
                x, why = None, "unresolved"
            o[si] = "" if x is None else (f"{x:g}" if fu == tu else f"{x * FACTORS[(fu, tu)]:.6g}")
            if x is None and why != "blank":
                empties.append(f"{si}: {why}")
            if x is not None or why == "unresolved" or why == "unreadable":
                n_cells += 1
                n_unres += why in ("unresolved", "unreadable")
                if x is not None and (w["line"], c) in cell_audits:
                    ra = list({u: (u, vv, ch) for u, vv, ch in cell_audits[(w["line"], c)]}.values())
                    oc = pair_outcome([vv for _, vv, _ in ra])
                    checked += 1
                    confirmed += oc == "confirmed"
                    w.setdefault("audit", []).append(f"{c} {oc} by " + ", ".join(
                        dict.fromkeys(f"{u} ({ch})" if ch else u for u, _, ch in ra)))
        o["si_empty"] = "; ".join(empties)
        for c in printed:
            o[f"{c}_printed"] = w["vals"].get(c, "")
        o["status"] = "pending-review" if w["unresolved"] else ("resolved" if disputed_of[w["line"]] else "agreed")
        o["unresolved"] = ";".join(w["unresolved"])
        o["audit"] = "; ".join(w.get("audit", []))
        # D-057: every line says whether a person has checked it, beside the transcription status (`status`)
        o["human_check"] = "checked (see audit)" if o["audit"] else "pending"
        out_rows.append(o)

    kinds = Counter(o["row_kind"] for o in out_rows)
    tests = sorted({o.get("test", "") for o in out_rows if o.get("test")}) if ident == "test_no" else []
    n_disputed = sum(len(v) for v in disputed_of.values())
    settle_text = (f"{n_disputed} disputed cells were read again by two fresh readers who saw neither original reading and "
                   f"settled by the rule in qa/{a.batch}/settled-{a.table}.csv, or left unresolved with their SI value empty"
                   if n_disputed else "no cell was disputed")
    side = {
        "experiment_id": a.experiment, "source": a.source, "figure_id": a.figure, "batch": a.batch, "kind": "run-table",
        "family": a.family, "sheets_pdf_pages": pages,
        "method": (f"two independent transcriptions of the printed table from the scan (Claude; Codex {meta.get('model', '?')} "
                   f"{meta.get('reasoning_effort', '')}), compared token by token (tools/diff_tables.py --literal); {settle_text}"),
        "status_meaning": ("`status` is the transcription status of a line: agreed (the two transcriptions agree on every cell), "
                           "resolved (its disputed cells were settled by fresh readers), pending-review (a cell is unresolved or "
                           "unreadable). It is not a human check; `human_check` says whether a person has checked the line"),
        "lines": len(out_rows), "by_row_kind": dict(sorted(kinds.items())),
        "by_status": dict(sorted(Counter(o["status"] for o in out_rows).items())),
        "columns": [{"printed": c, "quantity": qn, "unit_printed": fu, "unit_si": tu, "column_si": si,
                     "factor": FACTORS.get((fu, tu), 1.0)} for c, qn, fu, tu, si in COLS],
        "identity": ("`identity_basis` printed (the full number is on the line), abbreviation (an abbreviated number such as "
                     "`-064-6`, completed with the prefix of the full number printed at the head of its group, the nearest full "
                     "number above on the same sheet), continued (a blank line directly below a pass of the same test, the pass "
                     "number one higher; a static table: within the printed group); empty test otherwise. `identity_anchor` is "
                     "the line of the full number that identifies the test or gives the abbreviation its prefix"),
        "averages": "lines of kind `average` are the report's printed averages, as printed; which lines each summarizes is not inferred",
        "precision": "each value carries the precision of its printing (half a unit of its last printed digit)",
        "check_status": {"scope": "numeric value cells (blanks, dashes and identifiers excluded; unresolved cells included)",
                         "cells": n_cells, "cells_checked_by_people": checked, "cells_confirmed": confirmed,
                         "cells_unresolved": n_unres, "statement": statement(n_cells, checked, confirmed, n_unres)},
    }
    if ident == "test_no":
        side["tests_identified"] = len(tests)
        side["passes"] = kinds.get("pass", 0)
    if marks_meaning:
        side["marks"] = {m: f"per the table's footnote: {meaning}" for m, meaning in marks_meaning.items()}

    for o in out_rows:   # D-057: the counted sentence travels with the CSV even when it is downloaded alone
        o["record_check_status"] = side["check_status"]["statement"]
    d = ROOT / a.out / a.experiment
    d.mkdir(parents=True, exist_ok=True)
    with (d / "runs.csv").open("w", encoding="utf-8", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=out_cols, lineterminator="\n", extrasaction="ignore")
        wr.writeheader()
        wr.writerows(out_rows)
    (d / "runs.json").write_text(json.dumps(side, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{a.experiment}: {len(out_rows)} lines {side['by_row_kind']}, {side['by_status']}; "
          f"{side['check_status']['statement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
