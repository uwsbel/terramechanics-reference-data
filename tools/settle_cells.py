"""Settle the cells two blind transcriptions of a printed table disagreed on, by two fresh readers (D-057; the rule of decision 8
of the WES working log, which is not published, from Codex's review of 2026-11-25).

    python tools/settle_cells.py packet tables-wes-b1 --table t8 --claude <claude t8.csv> --codex <codex t8.csv> \
        --sheets 93,94,95 --out <folder>
    python tools/settle_cells.py apply tables-wes-b1 --table t8 --claude <...> --codex <...> \
        --fresh-1 <reading.csv> --fresh-2 <reading.csv> --readers "Claude (fresh subagent);Codex gpt-6.2-sol (fresh session)"

`packet` writes <folder>/cells.csv, one row per disputed cell: `line, column, sheet_pdf_page, line_on_sheet, heading,
test_on_line, pass_on_line, reading` (`reading` empty, for the reader to fill). It names where the cell is and what its
column is, and never what either transcription read. The two fresh readers get the same packet and the page images,
and see neither original reading nor each other's.

`apply` writes qa/<batch>/settled-<table>.csv: for every disputed cell, both original readings, both fresh readings and
the value the rule gives, or no value. The rule: a value counts when at least two of the four readings agree on it
(exactly, as printed), at least one of them fresh, and no other value has as many; otherwise the cell stays unresolved
and its SI value empty. tools/build_wheel_table.py checks every row against the rule again.
"""
import argparse
import csv
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_wheel_table import settle, SETTLED_COLS  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
HEADINGS = {
    "test_no": "Test No.", "test_type": "Type of Test", "pass_no": "Pass No.", "v_m_s": "v_w or v_a (Constant), m/sec",
    "accel_m_s2": "Acceleration, m/sec^2", "load_N": "Load, N", "tow_PT_W": "Towed Point Data: P_T/W",
    "tow_slip_pct": "Towed Point Data: Slip, %", "tow_sink_cm": "Towed Point Data: Sinkage, cm",
    "sp_PN": "Self-Propelled Point Data: PN_sp", "sp_slip_pct": "Self-Propelled Point Data: Slip, %",
    "sp_sink_cm": "Self-Propelled Point Data: Sinkage, cm",
    "wheel": "Wheel", "b_cm": "Unloaded Width b, cm", "d_cm": "Unloaded Diameter d, cm", "re_cm": "Radius: Effective r_e, cm",
    "rr_cm": "Radius: Rolling r_r, cm", "h_cm": "Section Height: Unloaded h, cm", "h_loaded_cm": "Section Height: Loaded h', cm",
    "h_minus_h_loaded_cm": "Deflection: h - h', cm", "delta_pct": "Deflection: delta, %",
    "contact_pressure_kN_m2": "Contact Pressure, kN/m^2",
}
for p, lab in (("x1", "first x-percent slip"), ("x2", "second x-percent slip"), ("c1", "first constant-slip portion"),
               ("c2", "second constant-slip portion")):   # Report 2 Tables 5 and 6
    HEADINGS.update({f"{p}_slip_pct": f"{lab} block: Slip, %", f"{p}_P_W": f"{lab} block: P/W",
                     f"{p}_M_Wre": f"{lab} block: M/Wr_e", f"{p}_PN": f"{lab} block: PN", f"{p}_sink_cm": f"{lab} block: Sinkage, cm"})
for p, lab in (("s20", "20 percent slip"), ("s50", "50 percent slip")):
    HEADINGS.update({f"{p}_slip_pct": f"Data for 20 and 50 Percent Slip, {lab} block: Slip, %",
                     f"{p}_P_W": f"Data for 20 and 50 Percent Slip, {lab} block: P/W",
                     f"{p}_M_Wre": f"Data for 20 and 50 Percent Slip, {lab} block: M/Wr_e",
                     f"{p}_PN": f"Data for 20 and 50 Percent Slip, {lab} block: PN",
                     f"{p}_sink_cm": f"Data for 20 and 50 Percent Slip, {lab} block: Sinkage, cm"})


# Report 1 Table 5 (family wheel1) prints its own headings
HEADINGS_R1 = {
    "heading": "a centered wheel heading", "test_no": "Test No.", "pass_no": "Pass No.", "soil": "Soil Condition",
    "tow_PT_W": "P_T/W", "tow_slip_pct": "Slip* % (at P_T/W)", "sp_PN": "PN_sp", "sp_slip_pct": "Slip* % (at PN_sp)",
    "pn15_PN": "PN_15 deg", "pn15_slip_pct": "Slip* % (at PN_15 deg)", "s20_P_W": "P_20%/W", "s20_M_Wre": "M_20/Wr_e",
    "s20_PN": "PN_20%", "s50_P_W": "P_50%/W", "s50_M_Wre": "M_50/Wr_e", "s50_PN": "PN_50%",
    "tire_code": "Tire Code No.", "print_length_in": "Tire Print: Length, in.", "print_width_in": "Tire Print: Width, in.",
    "contact_area_in2": "Contact Area, in.^2", "rr_in": "Radius, in.: Rolling r_r", "re_in": "Radius, in.: Effective r_e",
    "h_in": "Section Height: Unloaded h, in.", "h_loaded_in": "Section Height: Loaded h', in.",
    "d_in": "Carcass Diameter d, in.", "load_lb": "Load, lb", "contact_pressure_psi": "Contact Pressure, psi",
    "deflection_in": "Deflection: Computed, in.", "deflection_pct": "Deflection: %",
}


def rows_of(p):
    return {r["line"].strip(): r for r in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["packet", "apply"])
    ap.add_argument("batch")
    ap.add_argument("--table", required=True)
    ap.add_argument("--claude", required=True)
    ap.add_argument("--codex", required=True)
    ap.add_argument("--sheets", default="")
    ap.add_argument("--out")
    ap.add_argument("--fresh-1")
    ap.add_argument("--fresh-2")
    ap.add_argument("--readers", default="")
    ap.add_argument("--report", default="2", help="the report whose headings name the columns (1 or 2)")
    a = ap.parse_args()
    q = ROOT / "qa" / a.batch
    agreed = list(csv.DictReader(open(q / f"agreed-{a.table}.csv", encoding="utf-8-sig", newline="")))
    cells = [(r["line"], c) for r in agreed for c in (r["disputed"] or "").split(";") if c]
    A, B = rows_of(a.claude), rows_of(a.codex)
    if a.mode == "packet":
        pages = [p.strip() for p in a.sheets.split(",") if p.strip()]
        out = Path(a.out)
        out.mkdir(parents=True, exist_ok=True)
        with (out / "cells.csv").open("w", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["line", "column", "sheet_pdf_page", "line_on_sheet", "heading", "test_on_line", "pass_on_line", "reading"])
            for line, c in cells:
                sheet, n = (line.split("-") + [""])[:2] if "-" in line else ("1", line)
                ref = A.get(line) or B.get(line) or {}
                same = lambda k: ref.get(k, "") if A.get(line, {}).get(k) == B.get(line, {}).get(k) else "(disputed)"
                w.writerow([line, c, pages[int(sheet) - 1] if pages else "", n, (HEADINGS_R1 if a.report == "1" else HEADINGS).get(c, c),
                            same("test_no") if "test_no" in ref else same("wheel"), same("pass_no") if "pass_no" in ref else "", ""])
        print(f"{len(cells)} disputed cells -> {out / 'cells.csv'}")
        return 0
    F1, F2 = ({(r["line"], r["column"]): r["reading"].strip() for r in csv.DictReader(open(p, encoding="utf-8-sig", newline=""))}
              for p in (a.fresh_1, a.fresh_2))
    out_rows, n = [], 0
    for line, c in cells:
        ra, rb = A.get(line, {}).get(c, "").strip(), B.get(line, {}).get(c, "").strip()
        f1, f2 = F1.get((line, c), ""), F2.get((line, c), "")
        v = settle(ra, rb, f1, f2)
        n += v is not None
        out_rows.append({"line": line, "column": c, "original_a": ra, "original_b": rb, "fresh_1": f1, "fresh_2": f2,
                         "fresh_readers": a.readers, "value": v or "",
                         "rule_note": "settled" if v is not None else "unresolved: no value has two readings including a fresh one, unrivaled"})
    with (q / f"settled-{a.table}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SETTLED_COLS, lineterminator="\n")
        w.writeheader()
        w.writerows(out_rows)
    print(f"{len(cells)} disputed cells: {n} settled, {len(cells) - n} unresolved -> qa/{a.batch}/settled-{a.table}.csv")
    return 0


if __name__ == "__main__":
    sys.exit(main())
