# Review of tables-wes-b4: WES M-71-10 Report 2, Tables 5 and 6 (Phase I)

Two blind readers, 2026-11-26/27 (D-057): Claude (a subagent; `extractions/claude/tables-wes-b4/`) and Codex
(gpt-6.2-sol high; `extractions/codex/tables-wes-b4/`), the same brief (`TASK.md`), a source-only packet. Neither saw
the other's output; Claude's reading stayed outside the repository until Codex's was sealed. The scan of Table 5 is
poor.

## Agreement and settlement

| Table | Lines | Cells compared | Agreed |
|---|---|---|---|
| 5, GM XIII on LSS4, 253 N (PDF 83 to 86) | 74 | 1,554 | 1,552 |
| 6, the sand portions (PDF 87 to 88) | 31 | 434 | 434 |

The two disputed cells of Table 5 went to two fresh readers (`settled-t5.csv`; readings in
`extractions/{claude,codex}/settle-tables-wes-b4-t5/`): 3-17 `x2_PN`, `0.7?` and `0.72` originally, both fresh readers
`0.72`: settled. 2-06 `x1_M_Wre`, `-0.06` and `-0.04` originally, the fresh readers split the same way (Claude `-0.04`,
Codex `-0.06`): no value has two readings unrivaled, so it stays unresolved, its SI value empty.

## Records (decisions 13, 15, 16 with Codex)

- `wes2-wheel-t5`: 74 lines; 37 passes; 2 pooled passes (1-01, 1-02: the footnote says they average Report 1 tests
  026-6 to 028-6; `pooled_tests`); 10 portions (the second groups of A71-013, -014, -017, -019 and -020: the dagger marks
  the constant-slip portions, paragraph 22; the unmarked pairs give the lowest and highest slips, paragraph 29); 25
  printed averages, some of them over two different tests (1-06, 1-10: both readers). Marks: `*` pooled, `**` pass 2
  probably erroneous, `†` from the constant-slip portion, `††` extrapolated (3-11 PN_sp).
- `wes2-wheel-t6`: 31 lines, 22 portions (the sand portions of Table 5's runs, each with `same_run_as` naming its
  Table 5 line), 9 averages.

## Findings

In `corpus/wes-m71-10-rpt2/table-notes.csv` (tables W2-T5, W2-T6), each with who found it; shown on the record pages.
