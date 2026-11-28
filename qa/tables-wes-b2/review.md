# Review of tables-wes-b2: WES M-71-10 Report 2, Tables 7 and 1

Two blind readers, 2026-11-26 (D-057): Claude (a subagent; `extractions/claude/tables-wes-b2/`) and Codex
(gpt-6.2-sol high; `extractions/codex/tables-wes-b2/`), the same brief (`TASK.md`), a source-only packet. Neither saw
the other's output; Claude's reading stayed outside the repository until Codex's was sealed.

## Agreement

Compared token by token (`tools/diff_tables.py --mark-disputed --literal`): `diff-t1.md`, `diff-t7.md`.

| Table | Lines | Cells compared | Agreed |
|---|---|---|---|
| 1, soil conditions before traffic (PDF 68) | 11 (10 data lines, one heading) | 154 | 154 |
| 7, flight-type wheel GM XV on LSS4 (PDF 89 to 92) | 114 (29, 32, 30, 23 per sheet) | 2,508 | 2,508 |

Table 1's three unit labels were written `m^3` by one reader and `m³` by the other; the literal comparison now treats
a superscript 2 or 3 and its caret form as one glyph (typography, `tools/diff_tables.py`), and writes the agreed token
in the superscript form. No cell is disputed. One cell both readers could not read: Table 7 line 1-14 `s50_PN`,
`1.0?` (an overstruck blot); it stays unresolved, its SI value empty.

## Records

- `wes2-wheel-t7`: 114 lines, 70 passes, 44 printed average lines; 28 tests identified (21 two-pass, 7 four-pass with
  the chevrons reversed). Marks: `*` tests with fender, `**` tests with fender and reversed chevron (footnotes of
  sheets 1 and 3, both readings). Fender: yes for 20 tests (54 passes), no for 7 tests printed `CPS` without a mark (14
  passes), unknown for A71-102-6, whose type is printed on none of its lines (both readers; it is grouped with the
  fender test A71-082-6). The builder's rule was tightened for this case: `no` needs the test's type printed
  without the mark.
- `data/materials/wes-soil-conditions.csv` (decision 11): 30 rows, LSS4, LSS5 and Yuma sand by property and method,
  SI and printed; the friction angles carry the normal stress of their footnote (5.8 and 7.32 kN/m^2); the Yuma
  cohesion keeps its printed `≈0.0`.

## Findings for "how far to trust them" (D-056)

1. The text and the table disagree on the tests without a fender: paragraph 24 (printed 13, PDF 26) says "Seven (six
   on LSS4 and one on LSS5)" ran without it; Table 7 prints seven LSS4 tests `CPS` without the mark, and A71-102-6
   with no type at all (both readers).
2. Table 7 prints a carriage deceleration of -0.03 m/s^2 for A71-055-6; the text's range ends at -0.06 (both readers).
3. Printed averages that differ from the lines they summarize (Claude's reading, each checked at 4 to 6 times
   magnification; not yet checked by a second reader): line 1-10 `s50_M_Wre` 0.45 (lines give 0.48); 1-22 `s50_M_Wre`
   0.51 (0.49); 2-16 acceleration -0.36 (-0.26); 3-29 `s20_sink` 1.9 (1.77) and `s50_P_W` 0.45 (0.475); and line 4-11
   `s20_PN` 0.40 beside M/Wr_e 0.36, where PN = (M/Wr_e)/(1 - slip) gives 0.45 and every other line agrees within
   about 0.02.

## Still to do

The index rows (batch `experiments-wes-b2`, running); human checks of a sample (January, D-057).
