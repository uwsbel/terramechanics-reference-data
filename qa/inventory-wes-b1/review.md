# Review of inventory-wes-b1: page labels and table inventory of WES M-71-10 Reports 1 and 2

Two blind readers, 2026-11-25: Claude (a subagent; `extractions/claude/inventory-wes-b1/`) and Codex (gpt-6.2-sol,
medium; `extractions/codex/inventory-wes-b1/`), the same brief (`TASK.md`), source-only: the two PDFs. Neither saw
the other's output. No earlier notes existed for these reports.

## Agreement

1. Page labels: 183 of 183 PDF pages agree on the printed label and on the page kind. The labels the OCR layer could
   not find are applied through `corpus/wes-m71-10-rpt{1,2}/page-map-corrections.csv`; `tools/page_map.py` now
   labels every page of both reports.
2. Numbered tables: both readers list the same 46 sheets (Report 1 Tables 1 to 5: 4, 8, 1, 1, 4 sheets; Report 2
   Tables 1 to 8: 1, 11, 2, 1, 4, 2, 4, 3), with identical data-row counts, printed-average counts and orientation on
   every sheet. `agreed-sheets.csv` holds that list.
3. The only difference: Table 1 of each report has two unlabeled stub columns (property and method), which Claude
   counted as columns and Codex described in its notes. The stubs are on the page; both are kept.

## Scope differences (not disagreements)

The unnumbered tables in the text were inventoried with different scope (Claude listed seven in Report 1 and one in
Report 2, and excluded four regression-result tabulations; Codex listed them). They are reconciled when one is
transcribed.

## Findings both readers recorded (for the transcriptions)

1. Report 2 Table 5 reprints Report 1 tests 026-6, 027-6 and 028-6 as A70-026-6 to -028-6, each pass row an average
   of the three tests (footnote); link, never count twice.
2. Report 1 test 012-6 is LSS2 in some places (Table 2 sheets 2, 4, 5; Table 5; Fig. 12) and LSS1 in others (Table
   2 sheets 6 to 8): recorded as printed, unresolved.
3. Report 1 Table 5 prints no sinkage; Report 2 Tables 5, 7 and 8 do.
4. Per-test curves against slip exist only in Report 1 (Figs. 10 to 26, 1 to 3 tests each); Report 2's figures show
   averages (Claude's count; Codex lists 12 figures, Claude 16: reconcile before any curve work).
