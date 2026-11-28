# Review of tables-wes-b1: WES M-71-10 Report 2, Tables 4 and 8

Two blind readers, 2026-11-25/26 (D-057): Claude (a subagent; `extractions/claude/tables-wes-b1/`) and Codex
(gpt-6.2-sol high; `extractions/codex/tables-wes-b1/`), the same brief (`TASK.md`), a source-only packet (the 300 dpi
page images of the report, the agreed page labels and sheet inventory of `inventory-wes-b1`). Neither saw the other's
output. Claude's reading stayed outside the repository until Codex's was sealed.

## Agreement

Compared token by token (`tools/diff_tables.py --mark-disputed --literal`): `diff-t4.md`, `diff-t8.md`.

| Table | Lines | Cells compared | Agreed |
|---|---|---|---|
| 4, "Wheel Data" (PDF 82) | 6 | 66 | 66 |
| 8, flight-type wheel GM XV on LSS5 (PDF 93 to 95) | 50 (19, 25, 6 per sheet) | 1,100 | 1,100 |

No cell is disputed, so nothing was settled (`settled-*.csv` absent). Both readers marked the same cells as hard to
read (broken or faint glyphs) and still read the same value in every one.

## Records

- `wes2-wheel-t8` (`tools/build_wheel_table.py --family wheel --marks "*=fender"`): 50 lines, 32 passes and 18 printed
  average lines; all 16 tests identified. Of the 32 pass lines, 10 print the test's full number, 6 are blank and
  continue the test of the line above (pass 2 directly below pass 1), and 16 print an abbreviation (`-096-6`),
  completed with the prefix of the full number at the head of its printed group (rule agreed with Codex on
  2026-11-26, recorded in the WES working log, which is not published). Fender: 15 tests marked (30 passes), one
  test, A71-068-6, printed without the mark (2 passes). Check status: 852 numeric values, none checked by people yet,
  none unresolved.
- `wes2-wstat-t4` (`--family wstat`): 6 load cases (GM XIII at one load; GM XV at five), 55 numeric values.

## Findings for "how far to trust them" (D-056)

Both readers report, independently, printed numbers that do not agree with other printed numbers. They are kept as
printed; the record does not correct them.

1. Three printed averages differ from the mean of the lines above them: line 1-18 `s20_P_W` 0.44 (the two pass lines
   give 0.46); line 2-18 `s50_PN` 1.17 (the lines give 1.20, as does twice M/Wr_e); line 2-25 `s20_M_Wre` 0.48 against a
   mean of 0.4725, within rounding.
2. Table 8 prints carriage accelerations of -1.85 and -1.91 m/s^2 (A71-063-6, lines 2-19 and 2-22) and -0.05; the
   text gives the Phase II acceleration range as down to -1.60 m/s^2 (paragraph 24, printed 13, PDF 26).
3. Table 4, GM XIII: the printed deflection delta 13.0 percent; the footnote's formula with the printed h, h' and d
   gives 12.9 (Claude's reading).

## Still to do

1. Codex's "should" (2026-11-26): cross-check the 16 test numbers against Table 2 (soil data per test), in particular
   the six completed from abbreviations (A71-094-6, -096-6, -098-6, -099-6, -065-6, -069-6). Running.
2. The index rows (batch `experiments-wes-b1`) and the site pages.
3. Human checks of a sample of cells (January, D-057).
