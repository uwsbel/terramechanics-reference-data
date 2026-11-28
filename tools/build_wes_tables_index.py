"""Write corpus/wes-m71-10-rpt{1,2}/tables.csv, the index of the numbered tables of the WES wheel reports (D-057), from
the two blind inventories of batch inventory-wes-b1 and the agreed sheet list (qa/inventory-wes-b1/agreed-sheets.csv).

    python tools/build_wes_tables_index.py

One row per numbered table: `id` (`W<report>-T<n>`), `kind` (table), `title_as_printed`, `printed_page` (the printed
page labels of its sheets; the tables are unnumbered sheets, `none`), `pdf_page` (first sheet), `pdf_pages` (all
sheets, `a to b`), `sheets`, `status` (`agreed` when the two readers' titles are the same after typography: a subscript
written `LSS_4` or `LSS₄` is `LSS4`; `checked` when they differ and the title was read on the page, the reading in
TITLE_CHECKED with its note), `notes`.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUB = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
# titles the two readers wrote differently (beyond typography), as read on the page by Claude, 2026-11-26
TITLE_CHECKED = {
    ("2", "8"): ("Summary of Performance Parameters for Tests With the GM XV Wheel on LSS5",
                 "\"With\" is capitalized on the scan (PDF 93); one reading had \"with\""),
}


def tidy(s):
    s = (s or "").translate(SUB)
    s = re.sub(r"LSS_\{?(\d)\}?", r"LSS\1", s)
    return re.sub(r"\s+", " ", s).strip()


def main():
    inv = {}
    for who in ("claude", "codex"):
        for r in csv.DictReader(open(ROOT / "extractions" / who / "inventory-wes-b1" / "inventory-tables.csv", encoding="utf-8-sig")):
            if not r["table"].lower().startswith("table"):
                continue
            n = re.sub(r"\s*\((continued|concluded)\)", "", r["table"], flags=re.I).split()[-1]
            inv.setdefault((r["report"], n), {}).setdefault(who, tidy(r["title"]))
    sheets = {}
    for r in csv.DictReader(open(ROOT / "qa" / "inventory-wes-b1" / "agreed-sheets.csv", encoding="utf-8")):
        sheets.setdefault((r["report"], r["table"].split()[-1]), []).append(r)
    for rep in ("1", "2"):
        out = []
        for (rp, n), s in sorted(sheets.items(), key=lambda kv: int(kv[0][1])):
            if rp != rep:
                continue
            t = inv.get((rp, n), {})
            a, b = t.get("claude", ""), t.get("codex", "")
            if (rp, n) in TITLE_CHECKED:
                title, status, note = TITLE_CHECKED[(rp, n)][0], "checked", TITLE_CHECKED[(rp, n)][1]
            elif a and a == b:
                title, status, note = a, "agreed", ""
            else:
                sys.exit(f"Report {rp} Table {n}: the titles differ ({a!r} / {b!r}); read the page and add it to TITLE_CHECKED")
            pages = [int(x["pdf_page"]) for x in s]
            out.append({"id": f"W{rp}-T{n}", "kind": "table", "title_as_printed": title,
                        "printed_page": ";".join(sorted({x["printed_label"] for x in s})), "pdf_page": min(pages),
                        "pdf_pages": f"{min(pages)} to {max(pages)}" if len(pages) > 1 else str(pages[0]),
                        "sheets": len(pages), "status": status, "notes": note})
        p = ROOT / "corpus" / f"wes-m71-10-rpt{rep}" / "tables.csv"
        with p.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(out)
        print(f"{p.relative_to(ROOT)}: {len(out)} tables")
    return 0


if __name__ == "__main__":
    sys.exit(main())
