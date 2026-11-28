# Unresolved items and reading conventions (Claude's blind reading, WES TR M-71-10 Reports 1 and 2)

Sources read: `nasa-reports/wes-m71-10-rpt1/19720021195.pdf` (86 PDF pages) and
`nasa-reports/wes-m71-10-rpt2/19730004536.pdf` (97 PDF pages). Every table sheet was read from a page image
(200 or 300 dpi, rotated where needed). Page labels came from bottom-strip crops of all 183 pages plus full-page views
where a label was not in the strip. The text layer was used only to locate pages.

## Conventions used in the CSVs

1. Subscripts are written with `_` (P_T/W, PN_sp, M_20/Wr_e, LSS_4, γ_d, D_r, k_φ, φ_pℓ, c_tr, σ_n); superscripts with
   `^` (g/cm^3, in.^(1+n), MN/m^3). Greek letters are Unicode.
2. Column headings: words hyphenated across lines in the print ("Con-dition", "Sink-age", "Accele-ration") are joined.
   Row-stub headings of Table 1 (both reports) are listed in `notes`, not in `columns`.
3. `title` repeats the table's main title on every sheet; the sheet's own caption ("Table 2 (Continued)",
   "(Concluded)") is mentioned in `notes` where it differs from expectation.
4. `data_rows` counts physical rows holding values for one test (or test-pass), including rows that are all dashes;
   Avg rows are counted only in `average_rows`. Centered group headings (GM IX, GM X (Cont'd), "Shear Strength") are not
   counted. Report 1 Table 5 sheet 2: the three "Constant Slip Average = ..." text rows are counted as data rows.
   Report 2 Table 5 sheet 1: the A70-026-6/-027-6/-028-6 block has 2 data rows (pass 1, pass 2; each an average of three
   tests per the footnote) + 1 Avg.
5. Appendix A tabulation (Report 1, PDF 72): `data_rows` = 7 Control entries (17 printed lines).
6. Page `kind`: `appendix` is used only for the Appendix A text page (Report 1 PDF 72); the appendix figures (PDF 73-84)
   are classed `figure` or `photo` by content. Title pages are `front matter`; the DD Form 1473 pages are `other`.
   Text pages that carry an in-text table stay `text`.

## Scope decisions on unnumbered tables (please compare with the other reader)

7. Included in A (they record wheel, soil or test-condition properties): Report 1 para 17 (φ_s, PDF 14), para 17 (φ_pℓ,
   PDF 15), para 24 (wheels, PDF 17), para 34 "Soil | G | m" (PDF 20), para 36 (CS/PS comparison with test type, PDF 21),
   para 39 (cover %, PDF 22), Appendix A para 2 (Control/Measurement, PDF 72); Report 2 para 33 (soil, G, wheel speed,
   PDF 36).
8. Excluded from A as pure analysis results (listed so the comparison can align):
   Report 1 PDF 20 (printed 12) para 34 regression table "Conditions | m (Slope) | b (Intercept) | Standard Error of
   Estimate | Correlation Coefficient" (5 rows incl. Composite); PDF 20 para 35 "Soil Conditions | Coefficient of
   Determination > y = mx + b | y = be^mx* | y = bx^m | y = m/x + b | y = 1/b + mx | y = x/b + mx" (4 rows,
   footnote "* e is base of Naperian logarithm."); PDF 21 (printed 13) para 35 exponential constants "Soil Conditions |
   m (Exponent Term) | b (Coefficient Term) | Standard Error of Estimate | Correlation Coefficient" (5 rows);
   Report 2 PDF 48 (printed 35) para 41 comparison of GM XIII and GM XV at the self-propelled and 20 percent slip
   conditions (2 rows; header partly read only).
   Also not tables: the displayed regression equations with standard error and correlation on Report 1 PDF 19 and 22,
   and the Report 2 PDF 27 pass list ("Pass 1: Rear fender ...").
9. Judgment calls inside the included set: para 34 "Soil | G | m" and para 39 are partly analysis results; para 36 and
   Report 2 para 33 mix test conditions with results.

## Page labels not printed or uncertain

10. Report 1 PDF 9 (first text page, sequence implies 1) and Report 2 PDF 14 (first text page, implies 1): no number
    printed; recorded `none`.
11. Report 2 PDF 22 (Fig. 3 photo; sequence implies 9): no number visible on the scan; recorded `none`.
12. All figure pages of Report 1 (PDF 27-53, 73-84) and all table sheets of both reports carry no page number; recorded
    `none`. Report 1 front matter labels jump v, vii, ix, x, xi, xiii (blank versos apparently not filmed; at least one
    page carries a "PRECEDING PAGE BLANK NOT FILMED" stamp, seen only at thumbnail size).
13. Report 2 PDF 4, 6, 8, 12 are blank (no label).

## Cells or headings that could not be read with confidence (values were not transcribed; these affect a transcriber)

14. Report 1 Table 3 (PDF 66): whole sheet is line-printer output; many digits ambiguous (2/7/9/8, 3/5). Row count (45)
    is certain; values need a careful double reading.
15. Report 1 Table 5 sheet 2 (PDF 69): LSS_3 Avg PN_15° "0.3." (second digit missing); 011-6 pass 2 PN_24 faint
    (the para 36 in-text table on PDF 21 prints 0.50 for the same case); 014-6 pass 2 M_20/Wr_e mostly missing.
16. Report 1 Table 5 sheet 4 (PDF 71): 026-6 pass 2 PN_50% digits missing. Sheet 1 (PDF 68): 010-6 pass 1 M_50/Wr_e
    "0 55" and PN_50% "0.11" as printed (the latter out of pattern; verify).
17. Report 1 Table 2 sheet 1 (PDF 58): faint digits listed in `legibility`; sheet 4 (PDF 61): second pass number of
    013-6 faint (presumed 3 from the pattern), 026-6 pass 0 Average faint.
18. Report 1 para 39 table (PDF 22): Cover % of wheel XIV unreadable.
19. Report 2 Table 5 (PDF 83-86): small heavy bold print; 0/8 and 3/5 often ambiguous; A71-020-6 Avg acceleration
    illegible.
20. Report 2 Table 2 sheet 10 (PDF 78): A71-098-6 G Avg for passes 0* and 2 faint. Table 3 (PDF 80-81): several broken
    glyphs listed in `legibility`.
21. Report 2 Table 8 sheet 2 (PDF 94): A71-098-6 pass 2 towed-point sinkage first digit faint.
22. Report 1 Fig. 18 (PDF 44): first test number in the legend unreadable ("1?"); Table 5's GM IX tests are 018-6 and
    019-6, but the figure itself was not read as 18.
23. Report 1 Fig. A12 (PDF 84): test, wheel and soil not identified on the figure.

## Interpretations a reviewer should confirm

24. Report 1 Table 2 sheets 7 and 8: the shear columns are headed "s_b / 1.1", "psi / 2.2", "psi / 3.4" (and s_c 1.6,
    3.3, 4.9). Reading them as shear strength in psi at those normal stresses is an interpretation; the normal-stress
    meaning is not printed.
25. Report 2 Table 2: the Dry Density and Moisture Content group underlines span only the two Reading columns; whether
    each "Avg" column belongs to the group is not shown by the print.
26. Report 1 test 012-6: LSS_2 on Table 2 sheets 2, 4, 5, in Table 5 and in Fig. 12; LSS_1 on Table 2 sheets 6, 7, 8.
    Which is correct is not determined.
27. Report 2 Table 3 test numbers (A71-005 ... A71-020, no "-6") versus A71-005-6 ... in Tables 2, 5, 6: treated as the
    same tests run across sand and LSS sections (Fig. 4, PDF 24, shows sand-transition-LSS-transition-sand); this is
    inferred from the layout, not stated in the tables.
28. Report 2 Table 5 rows A70-026-6/-027-6/-028-6 identified with Report 1 tests 026-6/027-6/028-6 (GM XIII, LSS_4) from
    the footnote citing Green and Melzer (1971b), which Report 2's Literature Cited lists as TR M-71-10 Report 1; a spot
    check of P_T/W (Report 1: 0.13, 0.06, 0.06 for pass 1, mean 0.08; Report 2 prints 0.08) agrees.
29. Report 1 Table 1 sheet 4 and Report 2 Table 1 both use the label LSS_4 (Report 1 average G 3.7 pci; Report 2 average
    G 1.01 MN/m^3, about 3.7 pci). Whether they are the same prepared soil condition is not stated in the tables.

## Curves (C)

30. Per-test slip curves exist only in Report 1 (Figs. 10, 12, 14, 16, 18, 20, 22, 24, 26: scatter points per test and
    pass, no fitted curves; Fig. A12 one unidentified data set). Report 2 slip figures (Figs. 5, 10a, 10b, 12, 19, 24)
    show averages, except that Fig. 10a/10b include one identified GM VIII test curve (No. 70-003, from Green and Melzer
    1971a) and speed-grouped constant-slip points; they are listed with `per_test` = no or partly.
31. Not listed in curves.csv because they are not against slip: Report 1 odd-numbered Figs. 11-27 (power number vs pull
    coefficient and slope, per-test points); Report 2 Figs. 6, 7-9, 13-18, 20-23, 25-27 (performance parameters vs speed,
    load, pull coefficient, torque coefficient or G) and Fig. 11 (qualitative scheme).
