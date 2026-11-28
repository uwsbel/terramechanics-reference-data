# Notes: WES TR M-71-10 Report 1, Tables 5 and 4 (batch tables-wes-b3, blind reading by Claude)

Source: A. J. Green and K.-J. Melzer, "Performance of Boeing LRV wheels in a lunar soil simulant. Report 1:
Effect of wheel design and soil", WES Technical Report M-71-10, Report 1 (NASA CR-127695).
Evidence: `packet/pages/p0067.png` to `p0071.png` (tables, printed sideways) and the body text, PDF 5 to 26 and 72.

Conventions used in `t5.csv` and `t4.csv`:

1. Subscripts are written inline: `LSS1` is LSS with subscript 1. In notes, `P_T/W`, `PN_sp`, `M_20/Wr_e` and so on.
2. Every value is as printed (units native: Table 4 in in., lb, psi; Table 5 dimensionless or percent). No unit
   conversion was made in this batch.
3. A printed dash is `-`. `-- No Go --` is printed once, centered across the PN_15 deg and Slip columns; it is
   written in `pn15_PN` and `pn15_slip_pct` is left empty (the note says so on each such line).
4. Pixel positions are on the unrotated packet images, (u, v) = (column, row) from the top-left corner, as
   `tools/plot_grid.py` uses them. The page images do not all have the same size: p0068 is 2496 x 3542, p0069
   2538 x 3571, p0070 2496 x 3604, p0071 2546 x 3617, p0067 2496 x 3542. For a page turned 90 deg clockwise
   (`magick -rotate 90`), x' = H - 1 - v and y' = u.

## 1. Captions, headings and footnotes as printed

### Table 5 (PDF 68 to 71; no printed page labels)

1. Captions: sheet 1 (PDF 68) "Table 5" over "Wheel Performance Data" (underlined); sheets 2 and 3 (PDF 69, 70)
   "Table 5 (Continued)"; sheet 4 (PDF 71) "Table 5 (Concluded)". Sheet markers at the bottom right:
   "(1 of 4 Sheets)" to "(4 of 4 Sheets)". Sheet 1 also prints "(Continued)" centered under the last line.
2. Column headings, left to right (all underlined):
   1. "Test No."
   2. "Pass No."
   3. "Soil Condition"
   4. "P_T/W"
   5. "Slip* %" (sheet 1); "Slip %" without asterisk on sheets 2, 3, 4 (the S is broken on sheet 2)
   6. "PN_sp"
   7. "Slip* %" (sheet 1, printed "Sl:p*" with a broken i); "Slip %" on sheets 2, 3, 4
   8. "PN_15°" (subscript 15 with a degree sign)
   9. "Slip* %" (sheet 1); "Slip %" on sheets 2, 3, 4
   10. "P_20%/W"
   11. "M_20 over Wr_e" (stacked fraction, M with subscript 20 over W r with subscript e)
   12. "PN_20%"
   13. "P_50%/W"
   14. "M_50 over Wr_e" (stacked fraction)
   15. "PN_50%" (the N is broken on sheet 2)
3. Footnote, sheet 1 only: "*Slip at which P_T/W, PN_sp, and PN_15°, respectively, occurred."
   Sheets 2 to 4 have no footnote, and their Slip headings have no asterisk.
4. Centered, underlined wheel headings inside the body: "GM IX", "GM X", "GM X (Cont'd)", "GM XI",
   "GM XI (Cont'd)", "GM XII", "GM XIII", "GM XIII (Cont'd)", "GM XIV".

### Table 4 (PDF 67; no printed page label)

1. Caption: "Table 4" over "Wheel Data" (underlined).
2. Column headings, left to right:
   1. "Tire Code No."
   2. "Tire Print" spanning "Length in." and "Width in."
   3. "Contact Area in.^2" (superscript 2)
   4. "Radius, in." spanning "Rolling r_r" and "Effective r_e*"
   5. "Section Height" (the t is broken) spanning "Unloaded h , in." and "Loaded h', in."
   6. "Carcass Diameter d, in."
   7. "Load lb"
   8. "Contact Pressure psi"
   9. "Deflection" spanning "Computed in." and "%"
3. Footnote: "*r_e = d/2 - (h-h')/2" (printed as two stacked fractions).
4. The columns match the task's list; nothing differs.

## 2. Table 5: content and structure

Lines transcribed: 66 in total (sheet 1: 17, sheet 2: 19, sheet 3: 19, sheet 4: 11), of which 9 are heading
lines, 47 data lines and 10 average lines. Data and average counts per sheet (13+2, 14+3, 13+3, 7+2) match
`packet/agreed-sheets.csv`.

Tests: 24 distinct test numbers (003-6 to 021-6 and 024-6 to 028-6; there is no 001, 002, 022 or 023), with
44 programmed-slip test-pass lines and 3 constant-slip lines.

| Wheel | Soil | Tests (passes 1 and 2 unless stated) | Lines | Average line |
|---|---|---|---|---|
| GM IX | LSS1 | 018-6, 019-6 | 1-02 to 1-05 | 1-06 |
| GM X | LSS1 | 003-6, 006-6, 008-6 | 1-08 to 1-13 | 1-14 |
| GM X | LSS2 | 005-6, 010-6, 012-6 (pass 1 on sheet 1, pass 2 on sheet 2) | 1-15 to 1-17, 2-02 to 2-04 | 2-05 |
| GM X | LSS3 | 004-6, 007-6, 009-6 | 2-06 to 2-11 | 2-12 |
| GM X | LSS2 | 011-6 constant slip, passes 1 and 2 | 2-13, 2-14 | none |
| GM X | LSS1 | 013-6 constant slip, pass 1 only | 2-15 | none |
| GM XI | LSS1 | 014-6 | 2-17, 2-18 | 2-19 |
| GM XI | LSS3 | 015-6 | 3-02, 3-03 | 3-04 |
| GM XII | LSS1 | 016-6, 017-6 | 3-06 to 3-09 | 3-10 |
| GM XIII | LSS1 | 020-6, 021-6 | 3-12 to 3-15 | 3-16 |
| GM XIII | LSS4 | 026-6, 027-6, 028-6 (pass 1 on sheet 3, pass 2 on sheet 4) | 3-17 to 3-19, 4-02 to 4-04 | 4-05 |
| GM XIV | LSS1 | 024-6, 025-6 | 4-07 to 4-10 | 4-11 |

Each average line follows a block of one wheel in one soil condition, and pass 1 and pass 2 of the same tests
are averaged together (blocks that cross a sheet break are averaged across it; the column means confirm this for
2-05 and 4-05). The layout shows no average for the constant-slip lines.

The soil condition is printed once per block, on the first line; the test number is printed once per test on
lines 2-13/2-14 (011-6) and 3-02/3-03 (015-6), and left blank on the second line, as printed.

The three constant-slip lines (2-13 to 2-15) are not in the column grid: after Test No., Pass No. and Soil
Condition, a sentence runs across the data columns. Those cells are left empty in `t5.csv` and the sentence is
given verbatim in `note`.

The soil condition of every test number in Table 5 agrees with Table 2 (PDF 58 to 60, "Soil Properties and
Parameters for Single-Wheel Tests"), checked for all 24 test numbers.

## 3. Setup, as the report states it

### The six wheels

1. "Six 32-in.-diam metal-elastic wheels were tested," (paragraph 24, printed 9, PDF 17), followed by an
   unnumbered table "Name / Surface":
   1. GM IX: "75% chevron-tread cover*" (the % is broken in the scan and looks like "757")
   2. GM X: "50% chevron-tread cover*"
   3. GM XI: "GM IX covered with inner tube*"
   4. GM XII: "GM XI with rubber grousers added*"
   5. GM XIII: "50% chevron-tread cover*"
   6. GM XIV: "Open mesh (GM X with chevron-tread removed)"
   Footnote: "* Over the portion of the wheel normally in contact with the ground." Then: "The GM IX and GM X
   wheels are shown in fig. 8; the GM X is shown in the soil bin in fig. 9."
2. "The GM X and GM XIII were essentially alike. The GM XI was formed by covering the 75 percent
   chevron-covered version with a 9.00-14 inner tube. Because air pore pressure development was suspected,
   aggressive grousers were glued to the rubber surface of the GM XI wheel to form the GM XII. The grousers were
   V-belts, approximately 3/4 in. high and 3/4 in. wide at the base, mounted perpendicular to the direction of
   travel. Deflections, contact pressures, and other wheel data are given in table 4." (paragraph 25, printed 9,
   PDF 17)
3. "The chevron tread was removed from the GM X wheel to produce an open-mesh version (GM XIV) without treads or
   cover of any type." (paragraph 38, printed 14, PDF 22)
4. "For convenience, the Boeing-GMC wheels are called "GM wheels" in this report." (footnote, printed 2, PDF 10);
   the GM wheel is the "GM LRV wire-mesh wheel" (paragraph 3, printed 2, PDF 10).
5. Geometry beyond the 32-in. diameter is given only in Table 4 (radii, section heights, carcass diameter,
   deflections at 57 lb; tire print only for GM X). The text does not give the wheel width, the mesh, the chevron
   geometry or the number of chevrons. The report does not say.

### Load

"Three programmed-slip tests were conducted with the 50 percent chevron-covered (GM X) wheel at the design load
of 57 lb on each of the four soil conditions. Two programmed-slip tests usually were conducted with the other
wheels on each soil condition." (paragraph 3, printed 2, PDF 10). Table 4 gives a load of 57 lb for all six
wheels. Fig. 10 (PDF 36) prints "WHEEL LOAD: 57 lb", "WHEEL rpm: 19.2", "WHEEL EFFECTIVE RADIUS: 15.1 in." for
GM X on LSS1 (G = 0.8 pci, air dry).

### Test facility and carriage

1. "The dynamometer system (see Appendix A) used in these tests can accommodate loads from approximately 15 to
   slightly more than 200 lb, and wheels ranging from 18 in. to 45 in. in diameter. Vertical load, horizontal
   force (drawbar pull), torque, sinkage, carriage speed, and wheel speed were continuously measured during
   testing by instrumentation on the dynamometer carriage (fig. 6). The load cell used to measure torque was
   manufactured by the Baldwin-Lima-Hamilton Corporation and has a maximum rated capacity of 200 lb. The two
   vertical sensor bars and two horizontal sensor bars have a maximum capacity of approximately 150 lb each.
   These were machined and gaged by the WES. Each bar has a full Wheatstone bridge with two active arms. The
   average translational speed of the wheel at zero percent slip was approximately 2.5 fps; the angular velocity
   was held constant and it, too, was roughly 2.5 fps. A schema of the system is shown in fig. 7."
   (paragraph 21, printed 7 to 8, PDF 15 to 16)
2. "The WES single-wheel dynamometer system is housed in the mobility test facility shown in fig. A1."
   (Appendix A, paragraph 1, printed A1, PDF 72). Appendix A paragraph 2 tabulates controls and measurements:
   vertical force on wheel (measured: load, sinkage); horizontal wheel velocity (measured: velocity,
   acceleration, position, force (pull)); angular wheel velocity (measured: angular velocity, angular position,
   torque); vertical acceleration of the wheel drive frame and horizontal acceleration of the sinkage frame.
3. Recording: an in-line digital computer is primary, with output on an IBM 35 teletypewriter; a 36-channel
   light-beam oscillograph is secondary, and "only one test (test 28) of the group in this report was analyzed
   from the oscillograph record." (paragraphs 22 and 23, printed 8, PDF 16)
4. Fig. 7 (PDF 33) labels the dynamometer parts: support frame and carriage drive system, wheel drive system,
   drive chains, wheel, wheel support structure, sinkage sensor, torque sensor, horizontal force-pull sensor,
   horizontal acceleration sensor, wheel tachometer, vertical force (load) sensor.
5. The soil bin dimensions are not given in the pages read. The report does not say.

### Soil beds LSS1 to LSS4

1. Material: "The soil used in this study was crushed basalt purchased from the Basalt Rock Company, Napa,
   California. Gradation and classification data and density and void ratio values are given in fig. 1. This
   soil is granular with angular to subangular grains, but it exhibits a small amount of cohesion when moist
   and/or compacted." (paragraph 4, printed 3, PDF 11)
2. Air-dry beds (LSS1, LSS2, LSS3): "The test bins were filled, and the soil was plowed with a seed fork to a
   depth of 12 in. For loose conditions, no compaction was necessary, so the surface of the plowed section was
   screeded level; for the denser conditions, the soil was compacted with a vibrator applied at the surface
   before screeding." (paragraph 5, printed 3, PDF 11)
3. Wet bed (LSS4): water added "to raise the moisture content to 1.4%", mixed in the bin, repeated, "yielding a
   material with a very nearly uniform moisture content with an average value of 1.8% (±0.1%)", held by covering
   and light spraying; "The wet soil was processed in place before each test." Uniformity "was ensured by
   frequent determination of moisture content and density and by measurements with the cone penetrometer."
   (paragraph 6, printed 3, PDF 11)
4. Characterization: ranges and averages of soil properties per condition in table 1 (paragraph 7, printed 3,
   PDF 11); per test in table 2. Cone index gradient G measured with the WES mechanical cone penetrometer "at five
   points on the center line of a test section prior to testing", plus two more 10 in. left and right of the
   center line (paragraph 12, printed 4 to 5, PDF 12 to 13). Density by "density box", with Dr and dry density
   also obtained from G through calibration (paragraphs 11, 13, 20); the G-based values "are considered to be more
   representative" (paragraph 20, printed 7, PDF 15). Regressions (paragraph 13, printed 5, PDF 13):
   gamma_d = 1.531 + 0.152 log G for w = 0.8 percent; gamma_d = 1.420 + 0.176 log G for w = 1.8 percent
   (gamma_d in g/cm3, G in pci).
5. Average G per condition (paragraph 34 tabulation, printed 12, PDF 20): LSS1 0.8, LSS2 2.2, LSS3 6.5, LSS4 3.7
   (pci). Relative density Dr: 29.0, 40.0, 51.0, 32.0 % (paragraph 17, printed 6, PDF 14).
6. Strength: secant friction angle phi_s from vacuum triaxial tests, at sigma_n = 0.85 psi: 38.5, 39.0, 40.0,
   38.6 deg; at 1.65 psi: 37.0, 37.5, 38.3, 37.1 deg (paragraph 17, printed 6, PDF 14). Plate-shear angles
   phi_pl at sigma_n = 0.16 psi: 37.5, 38.5, 39.0, 37.5 deg; at 1.06 psi: 34.0, 35.0, 35.5, 34.0 deg
   (printed 7, PDF 15). Apparent cohesion from trenching c_tr: 0.03, 0.05, 0.08, 0.11 psi (paragraph 18, printed
   7, PDF 15). All in LSS1, LSS2, LSS3, LSS4 order.

### Test technique and programmed slip

1. "A programmed-slip technique was used in all the single-wheel tests. The test was started when the wheel was
   in the negative slip range, i.e. the translational speed of the carriage was greater than that of the wheel.
   The carriage was decelerated at a programmed, uniform rate (wheel speed was approximately constant) to cause
   the wheel to pass through the zero-torque point, the 0% slip point, the self-propelled point, etc., as slip
   progressively increased to 100%. Wheel performance data are shown in table 5." (paragraph 26, printed 9,
   PDF 17)
2. Constant-slip tests: "Constant-slip tests were conducted with the GM X wheel at 25% slip on soil condition
   LSS2 and at 50% slip on LSS1 to evaluate the reliability of the programmed-slip techniques and the inertia
   correction system for the horizontal force measurement (pull)." (paragraph 36, printed 13, PDF 21)
3. Passes: Table 5 has passes 1 and 2; Table 2 also lists pass 0, 0* ("Offset center line") and 3 for its soil
   measurements. "In a three-pass test, data were also taken at four points along the center line upon the
   completion of the first and third passes." (paragraph 12, printed 5, PDF 13)

### Definitions of the measured quantities

1. Notation (printed ix and x, PDF 5 and 6): M "Wheel torque, ft-lb"; M/Wr_e "Torque coefficient,
   dimensionless"; M_x/Wr_e "Value of M/Wr_e at a given percentage of wheel slip x (e.g. 20 or 50 percent)";
   P "Pull (drawbar pull), lb"; P/W "Pull coefficient, dimensionless"; P_T/W "Value of P/W when torque = 0";
   P_x/W "Value of P/W at a given percentage of wheel slip x"; PN "Power number Mω/Wv_a, dimensionless";
   PN_sp "Value of PN at self-propelled point (P/W = 0)"; PN_15° "Value of PN when P/W = 0.27 (corresponds to
   15-deg slope)"; PN_20% and PN_50% "Value of PN at 20 (50) percent slip"; v_a "Translational (carriage) speed,
   fps"; W "Wheel load; weight, lb"; ω "Angular velocity of the wheel, radians/sec".
2. "The motion resistance (P_T/W)" (paragraph 39, printed 15, PDF 23).
3. "data for comparing performance of the wheels were read at 20% and 50% slips" (paragraph 27, printed 10,
   PDF 18). The pull coefficient is assumed "roughly equivalent to the tangent of the angle of the slope that a
   vehicle equipped with similar wheels can climb" (paragraph 30, printed 10, PDF 18).
4. r_e: defined only by the Table 4 footnote, r_e = d/2 - (h-h')/2, with d the carcass diameter, h and h' the
   unloaded and loaded section heights. Fig. 10 prints 15.1 in. for GM X.
5. Slip: the report does not give a formula for slip, nor say which radius (r_r or r_e) it uses, in any page
   read (PDF 5 to 26, 72). The report does not say.
6. Retained soil: "little, if any, of the weight of retained soil was sensed by the vertical load-measuring
   device in the test program reported herein, and the weight of this material was not considered in computing
   the various performance parameters." (paragraph 41, printed 15 to 16, PDF 23 to 24)

## 4. Cells I was unsure of

| Line | Column | What is printed | Written | Page, pixel (u, v) |
|---|---|---|---|---|
| 1-16 | s50_M_Wre | "0 55": no decimal point, a gap in its place | `0 55` | p0068, cell center (1950, 903) |
| 2-12 | pn15_PN | "0.3" then a speck at the baseline; second decimal missing | `0.3?` | p0069, cell center (1327, 2018); speck at (1330, 1980) |
| 2-14 | note (PN_24 in the constant-slip sentence) | "0.?0": middle digit reduced to two short bars | `0.?0` in note | p0069, broken digit at (1474, 1120) |
| 2-18 | s20_M_Wre | a leading 0, then only a slanted speck | `0 ??` | p0069, cell center (1785, 1430); speck at (1774, 1391) |
| 4-02 | s50_PN | "1." then a blank, then a tick and a speck | `1.??` | p0071, cell center (709, 790); fragments at (700, 752) and (721, 745) |

Read with confidence but worth a look (decimal mark shape): 3-02, s20_P_W `-0.03` and s20_M_Wre `0.13` are printed
with comma-shaped decimal points (tails below the baseline); I read them as decimal points. p0070, decimal marks
at about (828, 1612) and (828, 1452). Other broken but legible characters are described in the `note` of their
lines (1-03, 1-08, 1-10, 1-15, 2-06, 2-08, 2-09, 2-10, 2-17, 3-12, 3-13, 3-14, 3-18, 4-04, 4-05, 4-07).

Table 4: no unsure cells.

## 5. Other things a careful reader should know

### Printed values that disagree with other printed values

1. Line 1-16 (010-6 pass 1, GM X, LSS2), PN_50% is printed 0.11, against 0.75 to 1.50 everywhere else; its own
   M_50/Wr_e is 0.55, and the GM X LSS2 average (line 2-05) is 1.09, which a value of 1.11 would fit (mean 1.08)
   and 0.11 does not (mean 0.92). Transcribed as printed.
2. Average lines whose printed value differs from the mean of the lines they summarize by more than rounding
   (means computed from the printed lines):
   1. 1-06 (GM IX, LSS1): tow Slip 3.4 printed, mean 3.95; PN_50% 0.95 printed, mean 0.96.
   2. 1-14 (GM X, LSS1): PN_15° 0.42 printed, mean 0.403; P_20%/W 0.33 printed, mean 0.317.
   3. 2-12 (GM X, LSS3): tow Slip 1.3 printed, mean 1.17; M_20/Wr_e 0.38 printed, mean 0.373.
   4. 3-16 (GM XIII, LSS1): PN_sp Slip 7.1 printed, mean 3.55 (7.1 is the sum over 2); PN_15° 0.44 printed,
      mean 0.535; M_50/Wr_e 0.54 printed, mean 0.5625.
   5. 4-05 (GM XIII, LSS4): P_20%/W 0.38 printed, mean 0.36; M_20/Wr_e 0.48 printed, mean 0.463.
   6. 4-11 (GM XIV, LSS1): P_T/W 0.13 printed, mean 0.1025; PN_sp Slip 4.0 printed, mean 2.05 (sum over 2 is 4.1).
   The other average cells agree with their means after rounding. The paragraph 39 tabulation (printed 14,
   PDF 22) repeats the Table 5 average values (for example XIV P_T/W 0.13, IX PN_15 0.90; X and XIII is the mean of
   the GM X LSS1 and GM XIII LSS1 averages), so it does not resolve these differences.
3. Table 4 r_e versus its own footnote formula: GM X prints 15.13, the formula gives 15.085 from the same line;
   GM XI prints 14.56, the formula gives 14.46. The other four lines agree within 0.01. The Deflection % column
   equals Computed deflection divided by d/2 on all six lines (my check; the report does not state the base), and
   Computed deflection equals h - h' on all six lines. GM X prints the deflection as 1.93 (two decimals; the
   others have three).
4. Constant-slip lines versus the paragraph 36 tabulation (printed 13, PDF 21): 011-6 pass 1 (25%, P/W 0.30,
   M/Wr_e 0.41, PN 0.56) and 013-6 (50%, 0.35, 0.68, 1.38) agree. For 011-6 pass 2, paragraph 36 prints PN 0.50;
   the Table 5 digit is broken (written `0.?0`). In Table 5 the 25% line labels PN with "25°" where the other
   lines use plain subscripts.
5. Paragraph 17's phi_pl tabulation (printed 7, PDF 15) prints Dr for LSS3 as "5.10" where the phi_s tabulation
   on the previous page prints 51.0.

### Soil condition printed differently in two places

Paragraph 37 (printed 13 to 14, PDF 21 to 22) says the GM XI's performance "was very poor in soil conditions LSS1
and LSS2"; Table 5 (lines 2-17, 2-18, 3-02, 3-03) and Table 2 put the GM XI tests on LSS1 (014-6) and LSS3
(015-6). No GM XI test on LSS2 appears in either table. Paragraph 3 says GM X was tested on each of the four soil
conditions; Table 5 has GM X on LSS1, LSS2 and LSS3 only, and the LSS4 tests (026-6 to 028-6) are under GM XIII,
which paragraph 25 calls essentially alike and paragraph 34 combines with GM X.

### Scan and print

1. Typewritten tables, clean 300 dpi scan, mostly sharp. Typewriter misalignment lowers some digits in test
   numbers (003-6, 008-6 on sheet 1; the 1 of 014-6 on line 2-18 is raised). These do not affect the reading.
2. Sheet 3 has a vertical row of stray dots through the Soil Condition column near line 3-02; sheet 4 has a dark
   smudge over the g of "Avg" on line 4-05; line 3-13 has a stray dot under the 0 of 0.67.
3. Decimal points on sheet 3 (lines 3-02 to 3-04) and elsewhere sometimes print with small tails; only -0.03 and
   0.13 on line 3-02 look like commas.
4. Minus signs (3-02: -0.03 and -0.02) are printed as short hyphens.
5. Table 2 sheet 2 (PDF 59) has a handwritten mark "c-2" at the lower left (outside the tables of this batch).
