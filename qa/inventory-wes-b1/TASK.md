# Task: a blind inventory of the tables in two 1971 WES reports, and their page labels

You are one of two independent readers (the other is a different AI agent). Work only from the two PDF files named
below; do not read anything under `extractions/`, `qa/` or `.agent-related/`, and do not look for another reader's
output. Do not edit any file in the repository. US English.

## Sources

1. Report 1: Green and Melzer, "Performance of Boeing LRV wheels in a lunar soil simulant. Report 1: Effect of wheel
   design and soil", WES Technical Report M-71-10, 1971. File `nasa-reports/wes-m71-10-rpt1/19720021195.pdf`
   (86 PDF pages).
2. Report 2: Melzer, "... Report 2: Effects of speed, wheel load, and soil", same series. File
   `nasa-reports/wes-m71-10-rpt2/19730004536.pdf` (97 PDF pages).

Render a page to look at it, for example with Ghostscript:
`gswin64c -q -dNOPAUSE -dBATCH -sDEVICE=pnggray -r150 -dFirstPage=N -dLastPage=N -sOutputFile=out.png <pdf>`
(write images only to a temporary folder outside the repository). The text layer (`pdftotext -f N -l N -layout`) is
OCR and often wrong; use it only to find pages, never as a reading.

## What to produce

**A. Table inventory**, one CSV row per printed sheet of every numbered table, and of any unnumbered table that
describes the wheels, the soils or the test conditions:

`report,table,title,pdf_page,printed_label,sheet,orientation,row_key,columns,data_rows,average_rows,footnotes,legibility,notes`

- `report`: 1 or 2. `table`: as printed ("Table 5"; an unnumbered table as "unnumbered, para 24").
- `title`: verbatim. `printed_label`: the page number printed on the sheet, or `none`.
- `sheet`: as printed ("1 of 4 sheets"), or `1 of 1`.
- `orientation`: `portrait` or `rotated` (landscape printed sideways).
- `row_key`: what identifies a row (for example "Test No. + Pass No.").
- `columns`: every column heading verbatim, with its unit as printed, in order, separated by ` | `; nest a group
  heading with `>` (for example `Data for 20 and 50 Percent Slip > P/W`).
- `data_rows`: the number of data rows on the sheet (count physical rows, not averages). `average_rows`: the number
  of printed average rows ("Avg").
- `footnotes`: verbatim. `legibility`: `good`, `fair` or `poor`, with a few words on what is hard (faint digits,
  hand corrections, underlines).
- `notes`: anything a transcriber must know (dashes for missing values, rows that continue from a previous sheet,
  tests that reappear from the other report, a test labeled differently in two places).

**B. Page labels**, one CSV row for every PDF page of both reports:

`report,pdf_page,printed_label,kind`

`printed_label` as printed (or `none`), and `kind` one of `cover`, `front matter`, `text`, `figure`, `table`,
`plate`, `photo`, `appendix`, `blank`, `other`.

**C. Curves**: a short list of the figures or plates that hold per-test curves (pull, torque or sinkage against
slip), with their pages and how many tests each shows. Inventory only; do not read values.

Return A, B and C as three fenced CSV blocks in your final answer, then a short list of anything you could not
determine. Record what you cannot read as unknown; never guess.
