"""Write data/materials/wes-soil-conditions.csv from the two blind transcriptions of WES M-71-10 Report 2 Table 1, the
soil conditions before traffic (D-057; decision 11 of the WES working log, agreed with Codex, 2026-11-26; the log is not published).

    python tools/build_wes_soils.py tables-wes-b2 --table t1 --source wes-m71-10-rpt2 --figure W2-T1 --pdf 68 \
        --footnotes "*=5.8 kN/m2;**=7.32 kN/m2"

Input: qa/<batch>/agreed-<table>.csv (tools/diff_tables.py --mark-disputed --literal) and, when present,
settled-<table>.csv (tools/settle_cells.py). One output row per soil condition and printed property line: Table 1 gives,
for LSS4, LSS5 and Yuma sand, the number of measurements and their maximum, minimum and average, with the method. These
are statistics of many soil measurements, not one test, so they live in data/materials/, outside the experiment index;
a wheel record names its condition (`soil_no`) and the site links the two.

Rules:
1. A property line with a blank property continues the property above (the table prints it once per group); a line
   with a property and no values is a heading (`Shear Strength`) and gives no row.
2. The unit is the one printed after the property (`Dry Density, g/cm³`), converted once with the factors below.
   A friction angle stays in degrees (as for the Bendix soils). Percent becomes a fraction.
3. A printed dash is no value (SI empty). An approximation mark (`≈0.0`) is kept in `qualifier_printed` and the SI
   value is the printed number. A disputed cell left unresolved is empty in SI and named in `unresolved`.
4. A footnote mark on the method (`φ_s*`) gives the normal stress of that test, from --footnotes, in Pa.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UNITS = {   # printed unit -> (SI unit, factor)
    "MN/m³": ("N/m3", 1.0e6), "MN/m3": ("N/m3", 1.0e6),
    "g/cm³": ("kg/m3", 1.0e3), "g/cm3": ("kg/m3", 1.0e3),
    "%": ("1", 1.0e-2),
    "deg": ("deg", 1.0),
    "kN/m²": ("Pa", 1.0e3), "kN/m2": ("Pa", 1.0e3),
}
CONDS = [("lss4", "LSS4"), ("lss5", "LSS5"), ("yuma", "Yuma sand")]
STATS = ["n", "max", "min", "avg"]
OUT = ["source_id", "soil_no", "soil_no_printed", "quantity", "method_or_location_printed", "n", "min_si", "max_si",
       "avg_si", "unit_si", "n_printed", "min_printed", "max_printed", "avg_printed", "unit_printed", "qualifier_printed",
       "normal_stress_Pa", "footnote_printed", "source_locator", "status", "unresolved", "human_check", "audit",
       "record_check_status"]


def num(s):
    s = (s or "").strip().lstrip("≈~").strip()
    if not s or s in ("-", "–", "—") or "?" in s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("batch")
    ap.add_argument("--table", default="t1")
    ap.add_argument("--source", required=True)
    ap.add_argument("--figure", required=True)
    ap.add_argument("--pdf", required=True)
    ap.add_argument("--footnotes", default="", help='"*=5.8 kN/m2;**=7.32 kN/m2": the normal stress a mark stands for')
    ap.add_argument("--out", default="data/materials/wes-soil-conditions.csv")
    a = ap.parse_args()
    q = ROOT / "qa" / a.batch
    rows = list(csv.DictReader(open(q / f"agreed-{a.table}.csv", encoding="utf-8-sig", newline="")))
    if not rows or "disputed" not in rows[0]:
        sys.exit(f"qa/{a.batch}/agreed-{a.table}.csv: no `disputed` column (tools/diff_tables.py --mark-disputed --literal)")
    settled = {}
    sp = q / f"settled-{a.table}.csv"
    if sp.exists():
        for s in csv.DictReader(open(sp, encoding="utf-8-sig", newline="")):
            if s["value"]:
                settled[(s["line"], s["column"])] = s["value"]
    notes = {}
    for x in a.footnotes.split(";"):
        if "=" in x:
            mark, val = x.split("=", 1)
            v, u = val.strip().split(None, 1)
            notes[mark.strip()] = (float(v) * UNITS[u.strip()][1], val.strip())
    out, prop = [], ""
    for r in rows:
        disputed = [c for c in (r["disputed"] or "").split(";") if c]
        vals = {c: settled.get((r["line"], c), "" if c in disputed else r.get(c, "")) for c in r}
        unresolved_line = [c for c in disputed if (r["line"], c) not in settled]
        p, meth = (vals.get("property") or "").strip(), (vals.get("method") or "").strip()
        has_values = any((vals.get(f"{c}_{s}") or "").strip() for c, _ in CONDS for s in STATS)
        if p and not has_values:
            prop = p   # a heading line (Shear Strength): no row
            continue
        if p:
            prop = p
        if not prop:
            sys.exit(f"line {r['line']}: no property")
        name, _, unit = prop.rpartition(",")
        name, unit = (name.strip(), unit.strip()) if name else (prop, "")
        if unit not in UNITS:
            sys.exit(f"line {r['line']}: unit {unit!r} of {prop!r} not in UNITS")
        unit_si, f = UNITS[unit]
        mark = re.search(r"\*+$", meth)
        for c, cond in CONDS:
            cells = {s: vals.get(f"{c}_{s}", "") for s in STATS}
            if not any(x.strip() for x in cells.values()):
                continue
            unres = [f"{c}_{s}" for s in STATS if f"{c}_{s}" in unresolved_line]
            qual = "".join(sorted({ch for x in cells.values() for ch in "≈~" if ch in x}))
            si = {s: (None if f"{c}_{s}" in unres else num(cells[s])) for s in STATS}
            out.append({
                "source_id": a.source, "soil_no": cond.split()[0].upper() if cond.startswith("LSS") else "YUMA",
                "soil_no_printed": cond, "quantity": name, "method_or_location_printed": meth,
                "n": "" if si["n"] is None else f"{si['n']:g}",
                **{f"{s}_si": "" if si[s] is None else f"{si[s] * f:.6g}" for s in ("min", "max", "avg")},
                "unit_si": unit_si, **{f"{s}_printed": cells[s] for s in STATS}, "unit_printed": unit,
                "qualifier_printed": qual,
                "normal_stress_Pa": f"{notes[mark.group(0)][0]:.6g}" if mark and mark.group(0) in notes else "",
                "footnote_printed": notes[mark.group(0)][1] if mark and mark.group(0) in notes else "",
                "source_locator": f"{a.figure}, line {r['line']}, PDF {a.pdf}",
                "status": "pending-review" if unres else ("resolved" if disputed else "agreed"),
                "unresolved": ";".join(unres), "human_check": "pending", "audit": ""})
    p = ROOT / a.out
    p.parent.mkdir(parents=True, exist_ok=True)
    # the sidecar carries the D-057 sentence with its counts (numeric cells; a dash is no value)
    cells = sum(1 for o in out for s_ in ("n", "min", "max", "avg") if num(o[f"{s_}_printed"]) is not None)
    unres = sum(len(o["unresolved"].split(";")) for o in out if o["unresolved"])
    checked = sum(1 for o in out if o["audit"])
    side = {"file": a.out, "source": a.source, "figure_id": a.figure, "batch": a.batch,
            "method": ("two independent transcriptions of the printed table from the scan, compared token by token "
                       "(tools/diff_tables.py --literal); written by tools/build_wes_soils.py"),
            "status_meaning": ("`status` is the transcription status (agreed, resolved, pending-review); `human_check` says "
                               "whether a person has checked the row"),
            "check_status": {"cells": cells, "cells_checked_by_people": checked, "cells_confirmed": 0, "cells_unresolved": unres,
                             "statement": (f"Two independent AI transcriptions, compared. Human check pending. People have "
                                           f"checked {checked} of {cells} values (0 confirmed by two people); {unres} values "
                                           "unresolved.")}}
    for o in out:   # D-057: the counted sentence travels with the CSV even when it is downloaded alone
        o["record_check_status"] = side["check_status"]["statement"]
    with p.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=OUT, lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    import json
    p.with_suffix(".json").write_text(json.dumps(side, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{a.out}: {len(out)} rows; {side['check_status']['statement']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
