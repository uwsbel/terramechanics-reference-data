# Blind transcription of printed tables: WES M-71-10 Report 2, Tables 7 and 1 (batch tables-wes-b2)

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
  - Table 7: PDF 89, 90, 91 and 92, four sheets ("1 of 4 Sheets" and so on); the flight-type wheel (GM XV) on soil
    condition LSS4. Its footnotes mark tests with a fender (and, if printed, tests with the chevrons reversed): keep
    every mark as printed.
  - Table 1: PDF 68, one sheet: the soil conditions (LSS4, LSS5 and Yuma sand).
  - The text describing the wheels, the soil conditions and the test techniques is in the body of the report
    (roughly PDF 10 to 40). Table 8 (PDF 93 to 95) has the same layout as Table 7 (read it only to understand the
    layout; it is not part of this batch).
- `page-labels.csv`: the printed page label of every PDF page (agreed by two readers).
- `agreed-sheets.csv`: every sheet of every numbered table, with its PDF page and its number of data rows and of
  printed average rows (agreed by two readers).
- `tools/plot_grid.py crop <image> --box u0 v0 u1 v1 --zoom 3 --out <png>` (in the workspace, not in `packet/`)
  makes a zoomed crop with a pixel grid (run `--help` first). Python:
  `<local path>`. You may also rotate an image (for example with ImageMagick,
  `magick in.png -rotate 90 out.png`) into `out/scratch/`.

## Part 1: Table 1, `out/t1.csv`

One row per printed line of the table body, top to bottom, including a line that is only a heading (such as a group
heading in the stub), with these columns:

```
line,property,method,lss4_n,lss4_max,lss4_min,lss4_avg,lss5_n,lss5_max,lss5_min,lss5_avg,yuma_n,yuma_max,yuma_min,yuma_avg,note
```

`property` and `method` are the two stub columns as printed (the property, and the method or parameter, with units as
printed); then for each of LSS4, LSS5 and Yuma Sand: No. of Tests, Maximum, Minimum, Average. `line` is the physical
line number from the top of the table body (1, 2, ...). If the page's columns differ from this list, follow the page
and say so in `out/notes.md`.

## Part 2: Table 7, `out/t7.csv`

One row per printed line of the table body, every sheet, top to bottom, including the printed average lines, with
these columns (the table's columns left to right):

```
line,test_no,test_type,pass_no,v_m_s,accel_m_s2,load_N,tow_PT_W,tow_slip_pct,tow_sink_cm,sp_PN,sp_slip_pct,sp_sink_cm,s20_slip_pct,s20_P_W,s20_M_Wre,s20_PN,s20_sink_cm,s50_slip_pct,s50_P_W,s50_M_Wre,s50_PN,s50_sink_cm,note
```

Test No.; Type of Test; Pass No.; v_w or v_a (Constant) (m/sec); Acceleration (m/sec^2); Load (N); Towed Point Data:
P_T/W, Slip (%), Sinkage (cm); Self-Propelled Point Data: PN_sp, Slip (%), Sinkage (cm); Data for 20 and 50 Percent
Slip: the 20 percent block (Slip %, P/W, M/Wr_e, PN, Sinkage cm) then the 50 percent block (the same five).

`line` is `<sheet>-<n>`: the sheet number (1, 2, 3, 4) and the physical line number from the top of that sheet's body,
two digits (`1-01`, `1-02`, ...), counting every printed line, average lines included.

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
2. For Table 7: how many tests, which are marked (fender or other footnote), and the average lines: which lines each
   average summarizes, as far as the layout shows it.
3. **Setup** (quote each statement with its printed page and PDF page; say plainly when the report does not say):
   the wheel GM XV (geometry, construction, tread, fender, chevrons), the test facility and carriage, how the LSS4 beds were
   prepared and characterized, what the test types in the Type of Test column mean and how slip was programmed, how
   pull, torque, sinkage, slip and the coefficients P/W, M/Wr_e and PN were measured or defined, and what r_e is; what Table 1's properties and methods are (how each was measured).
4. Every cell you were unsure of, with its line, column and pixel position on the page image.
5. Anything else a careful reader should know (stray marks, the scan's quality, a number printed differently in two
   places of the report).

When you finish, report briefly: lines and columns transcribed per table, the cells you were unsure of, and anything
you could not do.
