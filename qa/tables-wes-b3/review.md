# Review of tables-wes-b3: WES M-71-10 Report 1, Tables 5 and 4

Two blind readers, 2026-11-26 (D-057): Claude (a subagent; `extractions/claude/tables-wes-b3/`) and Codex
(gpt-6.2-sol high; `extractions/codex/tables-wes-b3/`), the same brief (`TASK.md`), a source-only packet. Neither saw
the other's output; Claude's reading stayed outside the repository until Codex's was sealed.

## Agreement and settlement

Compared token by token (`tools/diff_tables.py --mark-disputed --literal`): `diff-t5.md`, `diff-t4.md`.

| Table | Lines | Cells compared | Agreed |
|---|---|---|---|
| 5, "Wheel Performance Data" (PDF 68 to 71) | 66 (9 wheel headings, 47 data, 10 averages) | 1,056 | 1,054 |
| 4, "Wheel Data" (PDF 67; inches, pounds, psi) | 6 | 78 | 78 |

The two disputed cells went to two fresh readers (a Claude subagent and a fresh Codex session, gpt-6.2-sol medium),
who saw neither original reading (`settled-t5.csv`; readings in `extractions/{claude,codex}/settle-tables-wes-b3-t5/`):

1. 2-18 `s20_M_Wre` (test 014-6, pass 2): `0 ??` and `0.??` originally; both fresh readers `0 ??` (a leading 0, no
   decimal point printed, the two decimal digits lost; a short stroke only). Settled as `0 ??`: unreadable, its SI
   value empty.
2. 3-02 `s20_M_Wre` (test 015-6, pass 1): `0.13` and `0,13`; both fresh readers `0.13`, noting a comma-shaped decimal
   mark. Settled as `0.13`.

Cells both readers could not read stay unresolved: 2-12 `pn15_PN` (`0.3?`) and 4-02 `s50_PN` (`1.??`).

## Records

- `wes1-wheel-t5`: 47 passes of 24 tests on six versions of the wire-mesh wheel (GM IX to GM XIV, from the centered
  headings) and four soil conditions (LSS1 to LSS4, printed once per group and carried to the group's average line),
  10 printed averages. Test numbers are kept in Report 1's printed form (`018-6`); Report 2 cites the same tests as
  `A70-0xx-6`. Two constant-slip tests (011-6, 013-6, lines 2-13 to 2-15) print a sentence ("Constant Slip Average")
  across the value columns instead of values; both readings leave those cells empty and quote the sentence in their
  notes. `-- No Go --` printed in the PN_15 column of the rubber-tube wheels is kept as printed text (SI empty, reason
  `text`). 1-16 `s50_M_Wre` is printed `0 55` with no decimal point (both readers): SI empty, reason `not-a-number`.
- `wes1-wstat-t4`: 6 wheels at 57 lb, printed in inches, pounds and psi, converted once with exact factors.

## Findings for "how far to trust them" (D-056)

Both readers:

1. Line 1-16 prints PN_50% = 0.11 for a GM X test on LSS2; every other PN_50% is between 0.75 and 1.50, the same
   line's M_50/Wr_e is 0.55, and the block's average (1.09) fits 1.11. Kept as printed.
2. Paragraph 37 (printed 14, PDF 22) names LSS1 and LSS2 for GM XI; Tables 5 and 2 put its tests on LSS1 (014-6) and
   LSS3 (015-6).

Claude's reading (each checked at high magnification; not yet checked by a second reader):

3. Six printed averages differ from the mean of their lines by more than rounding, among them 3-16, where the printed
   slip at PN_sp (7.1) is the sum of its two lines rather than their mean (3.55).
4. Table 4: the printed effective radius r_e of GM X (15.13 in.) and GM XI (14.56 in.) disagrees with the table's own
   footnote formula r_e = d/2 - (h - h')/2 (15.085 and 14.46 from the same lines); the other four agree within 0.01.
5. Paragraph 17 prints the relative density of LSS3 as 5.10 in one tabulation and 51.0 in the one before it.

## Still to do

The index rows of these records (batch `experiments-wes-b2`, Claude's reading running); human checks (January).
