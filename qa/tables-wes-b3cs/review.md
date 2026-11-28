# tables-wes-b3cs: the constant-slip values of WES M-71-10 Report 1 Table 5 (lines 2-13 to 2-15)

Report 1 Table 5 prints the two constant-slip tests (011-6, passes 1 and 2; 013-6, pass 1) as a sentence across the
value columns ("Constant Slip Average = 25.0 P_25%/W = 0.30; M_25/Wr = 0.41; PN_25° = 0.56") instead of values in the
columns. Both readers of batch tables-wes-b3 left those cells empty and quoted the sentence in their notes. Codex's
review of 2026-11-27 asked that the values be kept as measurements (must item).

Each reader's quoted values were taken verbatim from their sealed notes into `extractions/{claude,codex}/tables-wes-b3cs/t5cs.csv`
(a change of form, no new reading; `SOURCE.md` in each folder), then compared token by token (`diff-t5cs.md`): 11 of 12
cells agree. The PN of 2-14 (`0.?0` against `0.50`, Codex's reading supported by paragraph 36's separate tabulation)
went to two fresh readers, who both read `0.?0` (the middle digit's stroke did not print): settled as `0.?0`,
unreadable, its SI value empty (`settled-t5cs.csv`). Paragraph 36 prints 0.50 for that pass (Rpt. 1, printed 13, PDF
21): a second printing, recorded in the table notes, not used to fill the cell.

The values enter `wes1-wheel-t5` as the columns `cs_slip`, `cs_P_W`, `cs_M_Wre`, `cs_PN` through
`tools/build_wheel_table.py --supplement tables-wes-b3cs:t5cs`.
