# Blind transcription of printed tables: WES M-71-10 Report 1, Tables 5 and 4 (batch tables-wes-b3)

You are one of two independent readers of printed tables from a 1971 report: A. J. Green and K.-J. Melzer,
"Performance of Boeing LRV wheels in a lunar soil simulant. Report 1: Effect of wheel design and soil", U.S. Army
Engineer Waterways Experiment Station, Technical Report M-71-10, Report 1 (NASA CR-127695). The other reader works
elsewhere; do not look for or use any other reading. Your transcription will be compared with the other cell by cell;
every number must match the page exactly, and disagreements are settled from the page image with credit to whichever
reading was right. Read carefully, and say what you could not read rather than guess. US English; no em-dashes or
en-dashes.

Work only inside this workspace (the folder holding this file); write everything under `out/`. Do not open any other
folder on the machine, in particular no repository, no `extractions/`, `qa/` or `.agent-related/` folder.

## Evidence (folder `packet/`)

- `pages/pNNNN.png`: 300 dpi images of every PDF page of the report (86 pages). The tables are printed **sideways**
  (turn them to read them; the scan is unrotated).
  - Table 5, "Wheel Performance Data": PDF 68, 69, 70 and 71, four sheets ("1 of 4 Sheets" and so on).
  - Table 4, "Wheel Data": PDF 67, one sheet. Its units are inches, pounds and psi: transcribe them as printed.
  - The text describing the wheels (including an unnumbered table of the wheels near paragraph 24, PDF 17), the soil
    conditions and the test techniques is in the body of the report (roughly PDF 10 to 30).
- `page-labels.csv`: the printed page label of every PDF page (agreed by two readers).
- `agreed-sheets.csv`: every sheet of every numbered table, with its PDF page and its number of data rows and of
  printed average rows (agreed by two readers).
- `tools/plot_grid.py crop <image> --box u0 v0 u1 v1 --zoom 3 --out <png>` (in the workspace, not in `packet/`)
  makes a zoomed crop with a pixel grid (run `--help` first). Python: `<local path>`.
  You may also rotate an image (for example with ImageMagick, `magick in.png -rotate 90 out.png`) into `out/scratch/`.

## Part 1: Table 5, `out/t5.csv`

One row per printed line of the table body, every sheet, top to bottom, including the printed average lines and the
centered heading lines that name a wheel (such as `GM IX`), with these columns (the table's columns left to right):

```
line,heading,test_no,pass_no,soil,tow_PT_W,tow_slip_pct,sp_PN,sp_slip_pct,pn15_PN,pn15_slip_pct,s20_P_W,s20_M_Wre,s20_PN,s50_P_W,s50_M_Wre,s50_PN,note
```

`heading`: the text of a centered heading line, as printed (the other columns of that line empty); empty on every other
line. Then: Test No.; Pass No.; Soil Condition; P_T/W and its Slip* (%); PN_sp and its Slip* (%); PN_15 deg and its
Slip* (%); P_20%/W; M_20/Wr_e; PN_20%; P_50%/W; M_50/Wr_e; PN_50%.

`line` is `<sheet>-<n>`: the sheet number (1 to 4) and the physical line number from the top of that sheet's body, two
digits (`1-01`, `1-02`, ...), counting every printed line: heading lines, data lines and average lines.

## Part 2: Table 4, `out/t4.csv`

One row per printed line, top to bottom, with these columns (the table's columns left to right):

```
line,tire_code,print_length_in,print_width_in,contact_area_in2,rr_in,re_in,h_in,h_loaded_in,d_in,load_lb,contact_pressure_psi,deflection_in,deflection_pct,note
```

Tire Code No.; Tire Print: Length (in.), Width (in.); Contact Area (in.^2); Radius (in.): Rolling r_r, Effective r_e;
Section Height: Unloaded h (in.), Loaded h' (in.); Carcass Diameter d (in.); Load (lb); Contact Pressure (psi);
Deflection: Computed (in.), %. `line` is the physical line number from the top of the table body (1, 2, ...). If the
page's columns differ from these lists, follow the page and say so in `out/notes.md`.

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
2. For Table 5: how many tests, which wheel and soil condition each block covers, and the average lines: which lines
   each average summarizes, as far as the layout shows it.
3. **Setup** (quote each statement with its printed page and PDF page; say plainly when the report does not say):
   the six wheels (geometry, construction, tread), the test facility and carriage, how the beds of LSS1 to LSS4 were
   prepared and characterized, the test techniques and how slip was programmed, how pull, torque, slip, PN and the
   coefficients were measured or defined, and what r_e is.
4. Every cell you were unsure of, with its line, column and pixel position on the page image.
5. Anything else a careful reader should know (stray marks, the scan's quality, a number printed differently in two
   places of the report, a test whose soil condition is printed differently in two places).

When you finish, report briefly: lines and columns transcribed per table, the cells you were unsure of, and anything
you could not do.
