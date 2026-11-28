# Blind transcription of printed tables: WES M-71-10 Report 2, Tables 5 and 6 (batch tables-wes-b4)

You are one of two independent readers of printed tables from a 1971 report: K.-J. Melzer, "Performance of the Boeing
LRV wheels in a lunar soil simulant. Report 2: Effects of speed, wheel load, and soil", U.S. Army Engineer Waterways
Experiment Station, Technical Report M-71-10, Report 2 (NASA CR-129612). The other reader works elsewhere; do not look
for or use any other reading. Your transcription will be compared with the other cell by cell; every number must match
the page exactly, and disagreements are settled from the page image with credit to whichever reading was right. Read
carefully, and say what you could not read rather than guess. US English; no em-dashes or en-dashes.

Work only inside this workspace (the folder holding this file); write everything under `out/`. Do not open any other
folder on the machine, in particular no repository, no `extractions/`, `qa/` or `.agent-related/` folder.

## Evidence (folder `packet/`)

- `pages/pNNNN.png`: 300 dpi images of every PDF page of the report (97 pages). The tables are printed **sideways**
  (turn them to read them; the scan is unrotated).
  - Table 5: PDF 83, 84, 85 and 86, four sheets; the GM XIII wheel on LSS4, wheel load 253 N (Phase I). Its first
    rows reprint averaged tests of the earlier Report 1 (footnote); a second-pass row may be marked as probably
    erroneous (footnote). Keep every mark as printed.
  - Table 6: PDF 87 and 88, two sheets; the sand (Yuma) portions of Phase I tests, in two constant-slip portions.
  - The text describing the wheels, the soil conditions and the test techniques (classical programmed slip, ramped
    slip, modified programmed slip) is in the body of the report (roughly PDF 10 to 40). Table 7 (PDF 89 to 92) has a
    layout like Table 5's (read it only to understand the layout; it is not part of this batch).
- `page-labels.csv`: the printed page label of every PDF page (agreed by two readers).
- `agreed-sheets.csv`: every sheet of every numbered table, with its PDF page and its number of data rows and of
  printed average rows (agreed by two readers).
- `tools/plot_grid.py crop <image> --box u0 v0 u1 v1 --zoom 3 --out <png>` (in the workspace, not in `packet/`)
  makes a zoomed crop with a pixel grid (run `--help` first). Python:
  `<local path>`. You may also rotate an image (for example with ImageMagick,
  `magick in.png -rotate 90 out.png`) into `out/scratch/`.

## Part 1: Table 5, `out/t5.csv`

One row per printed line of the table body, every sheet, top to bottom, including the printed average lines, with
these columns (the table's columns left to right):

```
line,test_no,test_type,pass_no,v_m_s,accel_m_s2,tow_PT_W,tow_slip_pct,tow_sink_cm,sp_PN,sp_slip_pct,sp_sink_cm,x1_slip_pct,x1_P_W,x1_M_Wre,x1_PN,x1_sink_cm,x2_slip_pct,x2_P_W,x2_M_Wre,x2_PN,x2_sink_cm,note
```

Test No.; Type of Test; Pass No.; v_w or v_a (Constant) (m/sec); Acceleration (m/sec^2); Towed Point Data: P_T/W, Slip
(%), Sinkage (cm); Self-Propelled Point Data: PN_sp, Slip (%), Sinkage (cm); Data for x-Percent Slip: the first block
(Slip %, P/W, M/Wr_e, PN, Sinkage cm) as `x1_*`, then the second block (the same five) as `x2_*`.

`line` is `<sheet>-<n>`: the sheet number (1 to 4) and the physical line number from the top of that sheet's body, two
digits (`1-01`, `1-02`, ...), counting every printed line, average lines included.

## Part 2: Table 6, `out/t6.csv`

One row per printed line of the table body, both sheets, top to bottom, including any printed average lines, with
these columns (the table's columns left to right):

```
line,test_no,test_type,pass_no,v_m_s,c1_slip_pct,c1_P_W,c1_M_Wre,c1_PN,c1_sink_cm,c2_slip_pct,c2_P_W,c2_M_Wre,c2_PN,c2_sink_cm,note
```

Test No.; Type of Test; Pass No.; v_w or v_a (Constant) (m/sec); First Constant-Slip Portion: Slip (%), P/W, M/Wr_e, PN,
Sinkage (cm) as `c1_*`; Second Constant-Slip Portion: the same five as `c2_*`. `line` is `<sheet>-<n>` as for Table 5
(sheets 1 and 2). If the page's columns differ from these lists, follow the page and say so in `out/notes.md`.

## Rules for cells (both tables)

1. Every value **exactly as printed**: keep the sign, the decimals and any leading zero or its absence; test numbers
   with their prefix and suffix ("A71-068-6"); a printed asterisk or other mark is kept where it is printed (for
   example `CPS*` or `A71-082-6*`).
2. A cell printed blank is left empty: a test number printed once for several lines is written only on the line where
   it is printed, never carried down. A printed dash is written `-`. An average line has `Avg` (as printed) in the
   column where the word is printed.
3. A blurred or broken digit you can still read with confidence: write the digit and say in `note` which cell and
   why. A digit you cannot read: write `?` in its place (for example `0.4?`) and explain in `note`. Never guess.
4. Hand corrections, overwritten digits, underlines and other marks: transcribe what the final printed value is, and
   describe the mark in `note`.
5. `note`: anything about that line; empty otherwise. Quote every field that contains a comma.

## Part 3: `out/notes.md`

1. Each table's caption, headings and footnotes as printed, column by column (units and symbols as you read them).
2. For each table: how many tests, which are marked (and what each footnote says), and the average lines: which
   lines each average summarizes, as far as the layout shows it; for Table 5, which rows reprint Report 1's tests.
3. **Setup** (quote each statement with its printed page and PDF page; say plainly when the report does not say):
   the wheel GM XIII (geometry, construction, tread), the test facility and carriage, how the LSS4 beds and the sand were
   prepared and characterized, what the test types in the Type of Test column mean and how slip was programmed, how
   pull, torque, sinkage, slip and the coefficients P/W, M/Wr_e and PN were measured or defined, and what r_e is.
4. Every cell you were unsure of, with its line, column and pixel position on the page image.
5. Anything else a careful reader should know (stray marks, the scan's quality, a number printed differently in two
   places of the report).

When you finish, report briefly: lines and columns transcribed per table, the cells you were unsure of, and anything
you could not do.
