# Notes for batch tables-wes-b4 (WES TR M-71-10 Report 2, Tables 5 and 6)

Reader: Claude, blind (no other reading consulted). Source: `packet/pages/p0083.png` to `p0088.png` (Tables 5 and 6),
plus body pages PDF 9 to 32, 36, 68 and 82 for the setup. All Table 5 and 6 pages are printed sideways; they were
rotated 90 degrees clockwise for reading (`out/scratch/r83.png` and so on). Pixel positions below are given twice:
on the rotated image (x', y') and on the unrotated page image (u, v), with u = y' and v = (page height - 1) - x'.

Conventions used in `t5.csv` and `t6.csv`:

1. The dagger is written as the Unicode character U+2020 (`†`), the double dagger mark as two of them (`††`), exactly
   as printed; asterisks as `*` and `**`.
2. Test numbers are written without the space that sometimes separates them from their asterisks on the page
   (`A70-026-6 *` is written `A70-026-6*`); the space is mentioned in `note`.
3. The average label is printed `Avg` (the g often looks like `r` or `p` in this scan); it is written `Avg`.
4. Cells printed blank are empty; printed dashes are `-`. On the "second group" lines of MPS tests (for example
   Table 5 lines 2-21 to 2-23) the columns from v to the self-propelled sinkage are printed blank, not dashed.
5. Values are as printed, including `+` signs on accelerations and on some coefficients (`+0.07`), and `0` without
   decimals where printed so (`0`, slip 0).

## 1. Captions, headings and footnotes as printed

### Table 5 (PDF 83 to 86, no printed page labels)

Caption (sheet 1, PDF 83): "Table 5" / "Summary of Performance Parameters for GM XIII Wheel on LSS4; Wheel Load = 253N"
(the 4 is a subscript; "253N" is printed without a space). Sheets 2 and 3 (PDF 84, 85): "Table 5 (Continued)".
Sheet 4 (PDF 86): "Table 5 (Concluded)".

Column headings, left to right (identical on all four sheets):

1. "Test No."
2. "Type of Test"
3. "Pass No."
4. "v_w or v_a (Constant) m/sec" (v with subscripts w and a)
5. "Accele-ration m/sec^2"
6. Group "Towed Point Data": "P_T/W" (T subscript), "Slip %", "Sink-age cm"
7. Group "Self-Propelled Point Data": "PN_sp" (sp subscript), "Slip %", "Sink-age cm"
8. Group "Data for x-Percent Slip": "Slip %", "P/W", "M/Wr_e" (e subscript), "PN", "Sink-age cm", then a second
   block "Slip %", "P/W", "M/Wr_e", "PN", "Sink-age cm". The x-percent groups have no separate sub-headings; the
   first block holds the lower slip (20.0, or the lowest slip of an MPS test), the second the higher slip (50.0,
   or the highest slip).

Footnotes and sheet labels:

1. Sheet 1: "* From A. J. Green and K.-J. Melzer (1971b); values for pass 1 and pass 2 are averages from these three
   tests." and "**Pass 2 probably erroneous." Bottom: "(Continued)" and "(1 of 4 Sheets)" (the s of Sheets is a blot).
2. Sheet 2: "† From constant-slip portion of the test." Bottom: "(Continued)", "(2 of 4 Sheets)".
3. Sheet 3: "†† Extrapolated." Bottom: "(Continued)", "(3 of 4 Sheets)". The single dagger used on sheet 3 lines
   3-04 and 3-05 is not re-explained on sheet 3.
4. Sheet 4: no footnote; only "(4 of 4 Sheets)". Daggers appear on lines 4-04 and 4-05 without a footnote on that
   sheet (the explanation is on sheet 2).

### Table 6 (PDF 87 and 88, no printed page labels)

Caption (sheet 1, PDF 87): "Table 6" / "Summary of Performance Parameters for Tests with GM XIII Wheel on Sand;
Wheel Load = 253 N". Sheet 2 (PDF 88): "Table 6 (Concluded)".

Column headings, left to right: "Test No.", "Type of Test", "Pass No.", "v_w or v_a (Constant) m/sec"; group "First
Constant-Slip Portion*": "Slip %", "P/W", "M/Wr_e", "PN", "Sink-age cm"; group "Second Constant-Slip Portion*": "Slip
%", "P/W", "M/Wr_e", "PN", "Sink-age cm". The columns match the list in TASK.md. On sheet 2 the two group headings
are printed without the asterisk.

Footnotes and sheet labels: sheet 1 "*See figs. 4b and 4c.", "(Continued)", "(1 of 2 Sheets)"; sheet 2 "(2 of 2
Sheets)". Table 6 is typed in a different, much cleaner typeface than Table 5, on a slightly smaller page image.

## 2. Tests, marks and average lines

### Table 5

74 printed lines: sheet 1 18 (11 data, 7 Avg), sheet 2 23 (16 data, 7 Avg), sheet 3 21 (14 data, 7 Avg), sheet 4
12 (8 data, 4 Avg); these counts match `packet/agreed-sheets.csv`.

Tests (23 test numbers): the three Report 1 tests A70-026-6, -027-6, -028-6 (reprinted, averaged), and the 20 Phase I
tests A71-001-6 to A71-020-6:

1. CPS (5 tests): A71-001-6, -012-6, -002-6, -004-6, -003-6 (sheet 1).
2. RS (7 tests): A71-005-6 to A71-011-6 (sheet 2).
3. MPS (8 tests): A71-013-6 (sheet 2), A71-014-6 to A71-018-6 (sheet 3), A71-019-6 and A71-020-6 (sheet 4).

These counts agree with the text (paragraphs 20, 21, 22: five CPS, seven RS, eight MPS tests).

Rows that reprint Report 1: lines 1-01 to 1-03. Line 1-01 carries A70-026-6 with the asterisk and pass 1; line 1-02
carries -027-6 and pass 2; line 1-03 carries -028-6 and Avg. Per the footnote, the pass 1 and pass 2 lines are each
the average of the three tests, so the test numbers are a list of the three tests, not a one-to-one row label.

Marked rows and cells:

1. `*` on A70-026-6 (line 1-01): Report 1 reprint (footnote above).
2. `**` on -001-6 and -012-6 (lines 1-07, 1-08): "Pass 2 probably erroneous." These two pass-2 lines and their average
   (1-09) feed the grand average 1-10.
3. `†` on x-percent slip values: "From constant-slip portion of the test." Used on all RS tests where the constant-slip
   portions were recorded (both blocks on lines 2-01, 2-02, 2-04 to 2-07, 2-15, 2-16; second block only on 2-09,
   2-10, 2-12, 2-13) and on the MPS constant-slip lines (2-21, 2-22 both blocks; 3-04, 3-05 first block only; 4-04,
   4-05 both blocks). Average lines never carry the dagger. This matches paragraph 22: first constant-slip portion
   on LSS recorded for three MPS tests (A71-013-6, -014-6, -019-6), second portion for two (A71-013-6, -019-6).
4. `††` on PN_sp 0.14 of A71-016-6 pass 2 (line 3-11): "Extrapolated."

Average lines, as far as the layout shows (and as checked against the printed numbers):

1. Line 1-03: average of lines 1-01 and 1-02 (pass 1 and pass 2 of the Report 1 tests).
2. Line 1-06: average of lines 1-04 and 1-05, which are pass 1 of two different tests (A71-001-6 and A71-012-6).
   Line 1-09: average of lines 1-07 and 1-08 (pass 2 of the same two tests). Line 1-10 (an Avg line printed alone
   above the rule): the mean of the two Avg lines 1-06 and 1-09 in every column (it is not the mean of the four pass
   lines; for example v: (1.50 + 1.51)/2 gives 1.51, the four passes give 1.50).
3. Lines 1-13, 1-16, 1-17: the same structure for A71-002-6 and A71-004-6 (1-13 = pass 1 of both tests, 1-16 = pass 2
   of both tests, 1-17 = mean of 1-13 and 1-16).
4. A71-003-6 (line 1-18): one pass only, no average.
5. Sheets 2 to 4: every Avg line averages the two lines directly above it (pass 1 and pass 2 of the same test, or
   pass 1 and pass 2 of the second x-percent group of an MPS test). A71-006-6 and A71-007-6 have only one pass and
   no Avg line.

### Table 6

31 printed lines: sheet 1 23 (16 data, 7 Avg), sheet 2 8 (6 data, 2 Avg); these counts match
`packet/agreed-sheets.csv`.

Tests (13): RS A71-005-6 to A71-011-6 (7 tests), MPS A71-013-6, -014-6 (sheet 1), A71-015-6, -017-6, -018-6, -019-6
(sheet 2). A71-016-6 and A71-020-6 do not appear in Table 6. No row or cell marks other than the heading asterisk.
Every Avg line averages the pass 1 and pass 2 lines directly above it; A71-006-6, -007-6, -015-6 and -018-6 have
one pass only and no Avg line. Every Table 6 average checks against its two pass values within rounding.

## 3. Setup (from the report body; quotes with printed page and PDF page)

Pages read for this section: Notation (printed ix, x; PDF 9, 10), Contents (printed vii; PDF 7), Parts I and II
(printed 1 to 18; PDF 14 to 31), paragraph 33 (printed 23; PDF 36), Table 1 (PDF 68) and Table 4 (PDF 82). Statements
not found in these pages are reported as "not stated in the pages read".

### The wheel GM XIII

1. "Two nearly identical wire-mesh wheels were tested: the 82.2-cm (32.4-in.)-diam GM XIII during phase I, and the
   81.5-cm (32.1-in.)-diam GM XV during phase II. Both wheels had a 50 percent chevron-tread cover. The GM XIII was
   slightly more flexible than the GM XV under the same static loading conditions on a hard surface. Wheel data are
   given in table 4." (paragraph 18, printed 10, PDF 23)
2. "...several versions of the basic 81-cm (32-in.)-diam wire-mesh wheels, which were fabricated by General Motors
   Corporation (GMC) under contract with the Boeing Company." (paragraph 1, printed 1, PDF 14)
3. "During phase I, 20 two-pass, single-wheel tests were conducted with a 50 percent chevron-covered wheel (GM XIII*)
   without a fender, which had been tested during an earlier study (Green and Melzer, 1971b)." (paragraph 3, printed
   1 to 2, PDF 14 to 15). Footnote: "* Numbers indicate the number and sequence of the Boeing-GM wheels tested during
   the last 2-1/2 years at the WES. The GM XIII had been used in an earlier program, but was replaced by the GM XV
   during this program at the request of NASA." (printed 2, PDF 15)
4. Table 4 "Wheel Data" (PDF 82, not part of this batch, read once for context), GM XIII row: load 253 N; unloaded
   width b "-"; unloaded diameter d 82.2 cm; effective radius r_e 38.4 cm; rolling radius r_r 33.9 cm; unloaded
   section height h 18.6 cm; loaded section height h' 13.3 cm; deflection h-h' 5.3 cm; delta 13.0 %; contact
   pressure "-".
5. Mesh construction, chevron dimensions, chevron angle and spacing are not stated in the pages read. The wheel is
   shown (with a fender) in the photo Fig. 3 (PDF 22, a photo page without a printed label).

### Test facility and carriage

1. "The dynamometer system used in these tests (fig. 3) can accommodate loads from approximately 67 N (15 lb) to
   900 N (200 lb), and wheels ranging from about 45 cm (18 in.) to 114 cm (45 in.) in diameter. The system is
   equipped with instrumentation for continuous measurements of wheel load, pull, torque, sinkage (hub movement),
   carriage speed, and wheel speed. For more detailed description see Report 1 in this series (Green and Melzer,
   1971b)." (paragraph 15, printed 8, PDF 21)
2. Fig. 3 "LRV wheel mounted in dynamometer system" (PDF 22, photo page without a printed label) names, among others:
   Sinkage Sensor, Wheel Drive System, Drive Chains, Horizontal Acceleration Sensor, Horizontal Force (Pull) Sensor,
   Torque Sensor Mount, Vertical Force (Load) Sensor, Rotary Position Marker, Wheel Support Structure, Support Frame
   (Carriage Drive System, partly cut off in the photo), Fender, Wheel.
3. Recording: "The primary data recording system was an on-line digital computer. ... The estimated accuracy of the
   system is 3 to 4 percent." A secondary oscillograph is "estimated to be accurate within 6 to 8 percent. Only results
   obtained from the primary recording system were used in the analysis." (paragraphs 16 and 17, printed 8, PDF 21)
4. Test lane lengths: G was "determined at three points along the center line of an LSS test section (length
   [approximately] 7 m; [approximately] 22 ft) prior to testing" (paragraph 9, printed 5, PDF 18; both approximation
   signs are printed, the first one smudged). "During the tests in phase I in which Yuma sand was placed about 3.0 m
   (10 ft) before and after the LSS lane, four penetrations were conducted in the sand before traffic (tables 1 and
   3), after completion of the first pass, and after traffic." (paragraph 10, printed 6, PDF 19)
5. Carriage drive details (drive type, speed control) beyond Fig. 3 are not stated in the pages read; the report
   refers to Report 1.

### Preparation and characterization of the LSS4 beds and the sand

1. "The LSS was the same material as that used in previous studies (Green and Melzer, 1971b). The dune sand used in
   some of the phase I tests was a fine sand from the desert near Yuma, Arizona; ... Gradation and classification data,
   along with density and void ratio values, are given in fig. 1." (paragraph 5, printed 3, PDF 16)
2. Fig. 1 (printed 4, PDF 17), table under the gradation plot: LSS: C_u 33.00, d_50 0.11 mm, e_max 1.116, e_min
   0.360, D' 2.10, gamma_s 2.85 g/cm^3; Yuma sand: C_u 1.5, d_50 0.12 mm, e_max 0.919, e_min 0.608, D' 0.51,
   gamma_s 2.67 g/cm^3.
3. "Both soil conditions, LSS4 and LSS5, were prepared with wet LSS at average moisture contents of 1.8 percent
   (+/-0.2 percent) and 1.9 percent (+/-0.3 percent), respectively. The soil was thoroughly mixed in the test bins with
   water to produce a soil with a nearly uniform distribution of moisture. The moisture content was held constant by
   covering the test bins when not in use and occasionally spraying the surface slightly with water to compensate for
   evaporation. The soil was processed in place before each test by plowing it with a seed fork to a depth of 30 cm
   (12 in.) and applying compaction with a surface vibrator until the desired density was reached. During the testing
   cycles, the uniformity of the soil conditions was ensured by frequent determination of moisture content and density
   and by measurements with the WES cone penetrometer." (paragraph 7, printed 3 and 5, PDF 16 and 18)
4. "A soil bin with air-dry, dense Yuma sand (moisture content = 0.5 percent) was used as an approach to the test bin
   of LSS. During certain tests in phase I of this program, a third soil bin containing Yuma sand was placed at the
   other end of the LSS4 bin. During these tests,* the wheel encountered the following sequence of soils: Yuma
   sand--LSS4--Yuma sand. It was not intended to create exactly the same strength level for the sand as for LSS4;
   however, by screeding the sand and vibrating it twice with a surface vibrator, it was possible to attain a sand
   strength level (in terms of penetration resistance) that came close to that of LSS4." Footnote: "* These tests
   served to check whether certain influences observed in tests on LSS were also present in tests on sand (paragraph
   33)." (paragraph 8, printed 5, PDF 18)
5. Characterization: cone penetration resistance gradient G with the standard WES cone penetrometer (paragraph 9);
   G versus dry density calibration (Fig. 2, printed 7, PDF 20) used "to determine the dry density and the relative
   density of the test lanes" (paragraph 11, printed 6, PDF 19); surface moisture content before and after traffic,
   occasional density-box measurements (paragraph 12); friction angles from vacuum triaxial and in situ plate shear
   tests from earlier studies (paragraph 13); cohesion from trenching tests (paragraph 14, printed 6 to 8, PDF 19 to
   21).
6. Table 1 (PDF 68, not part of this batch, read once at reduced resolution for context, to be checked against its
   own transcription): LSS4 average G 1.01 MN/m^3 (200 tests, 0.72 to 1.34), dry density from G 1.516 g/cm^3,
   relative density from G 31.0 %, surface moisture 1.8 %, phi_s 38.5 deg, phi_pl 34.0 deg, c_tr 0.76 kN/m^2; Yuma
   sand average G 1.30 MN/m^3 (64 tests, 0.99 to 1.72), dry density 1.542 g/cm^3, relative density 60.0 %, phi_s
   39.2 deg, phi_pl 32.0 deg, c_tr approximately 0.0. Paragraph 33's comparison table (printed 23, PDF 36) gives G
   1.0 MN/m^3 for LSS4 and 1.3 MN/m^3 for sand.

### Test types and how slip was programmed

1. "Three different test techniques were used during this phase of the program: a. Classical programmed-slip (CPS),
   identical to the programmed-slip technique used in the earlier studies; b. Ramped-slip (RS); c. Modified
   programmed-slip (MPS). ... The test condition simulating the relative motion of an actual vehicle wheel would be
   between the CPS and the MPS modes." (paragraph 19, printed 10, PDF 23)
2. CPS: "The test was started with the wheel in the negative slip range (fig. 4a), i.e. the translational speed of the
   carriage (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a programmed, uniform rate
   (wheel speed was approximately constant during the test) to cause the wheel to pass through the towed condition
   (torque M = 0), the zero percent slip condition (carriage speed = wheel speed), the self-propelled condition (pull
   P = 0), etc., as slip progressively increased up to 90 percent, and in some instances to 100 percent (carriage
   speed = 0). ... Wheel acceleration was zero (omega was constant), and carriage acceleration varied from test to
   test between -0.07 m/sec^2 (0.23 ft/sec^2) and -1.14 m/sec^2 (3.74 ft/sec^2)* (table 5). Wheel load was constant
   (253 N; 57 lb) in all tests during phase I. Also included in the analysis were the average data from three CPS
   tests conducted in an earlier program (Green and Melzer, 1971b) on LSS4 at wheel speeds of 0.75 m/sec (2.5
   ft/sec) (table 5)." Footnote: "* The test lane was relatively short, especially for the tests at high speeds, which
   resulted in the relatively large range of deceleration." (paragraph 20, printed 10 and 12, PDF 23 and 25)
3. RS: "A test was started in the sand test lane with wheel and carriage speed held constant (first constant-slip
   portion of the test, fig. 4b). After the wheel had entered the LSS test lane and had traveled for 1 m (3.3 ft) or
   more, the wheel speed was increased at a relatively small rate ("ramped slip"), which led to a slight increase in
   slip (about 7 to 9 percent). After this, the wheel speed was kept constant, with the wheel traveling on LSS and
   subsequently on sand (second constant-slip portion of the test). Slip during the RS tests ranged from -17 to +15
   percent. The carriage speed, which was held constant during a specific test, was changed from test to test within a
   range from 1.50 m/sec (4.9 ft/sec) to 3.45 m/sec (11.3 ft/sec) (tables 5 and 6). The wheel speed was varied over a
   total range from 1.56 m/sec (5.1 ft/sec) to 3.14 m/sec (10.3 ft/sec), with accelerations between 0.19 m/sec^2 (0.62
   ft/sec^2) and 0.36 m/sec^2 (1.18 ft/sec^2).**" Footnote: "** This was the largest acceleration that could be recorded
   in this specific test series because of time-setting limits of the speed control system." (paragraph 21, printed
   12, PDF 25)
4. MPS: "the emphasis in the MPS tests (fig. 4c) was on the acceleration of the wheel over a larger range of slip. As
   in the case of the RS tests, a test was started at constant slip in the sand test lane. Constant slip was maintained
   thereafter until the wheel had traveled for 1 m (3.3 ft) or more on the LSS (first constant-slip portion of the
   test). Thereafter, the wheel speed was increased (carriage speed was held constant) in a fashion that resulted in a
   considerable increase in slip (minimum absolute increase of slip was 20 percent; maximum absolute increase was 88
   percent). After the maximum wheel slip was attained for a given test, the wheel speed was kept constant, with the
   wheel traveling on LSS and subsequently on sand (second constant-slip portion of the test). Because of the
   restricted length of the LSS lane, constant-slip data on LSS could be recorded for only the first constant-slip
   portion of three tests and for the second constant-slip portion of two tests (table 5)." (paragraph 22, printed 12
   to 13, PDF 25 to 26). "The total slip range covered in the MPS tests was from -24 to +69 percent. The carriage
   speed ... within a range from 0.89 m/sec (2.9 ft/sec) to 3.14 m/sec (10.3 ft/sec) (table 5). Wheel speeds ranged
   from 0.76 m/sec (2.5 ft/sec) to 3.14 m/sec (10.3 ft/sec), with accelerations between 0.25 m/sec^2 (0.82 ft/sec^2)
   and 0.78 m/sec^2 (2.56 ft/sec^2)." (paragraph 23, printed 13, PDF 26)
5. Fig. 4 (printed 11, PDF 24), "Speed-time relations for different test techniques": a. CPS, wheel speed constant,
   carriage speed falling; b. RS and c. MPS, carriage speed constant, wheel speed ramped up (slightly for RS, strongly
   for MPS); the lane sequence on all three is Sand, Transition, LSS, Transition, Sand.
6. Reading of the "v_w or v_a (Constant)" and "Acceleration" columns (an inference from paragraphs 20 to 23, not a
   statement of the report): for CPS lines the constant speed is the wheel speed and the (negative) acceleration is
   the carriage's; for RS and MPS lines the constant speed is the carriage speed and the (positive) acceleration is
   the wheel's.
7. What the Table 5 and 6 cells hold: "Average values of pull and torque coefficients, together with power numbers and
   values of sinkage and slip, were recorded for both constant-slip portions of the tests (see paragraphs 21 and 22)
   whenever they were included (tables 5 and 6). Each of these averages was calculated from at least 20 data points,
   one for each 5-cm (2-in.) length of test lane. Signals collected within the transition zones from sand to LSS (figs.
   4b and 4c) were not included in the averages. If one of the constant-slip portions was not included, which was the
   case in most of the MPS tests (paragraph 22), the performance parameters for the lowest and highest slips during
   the test were recorded. In addition, performance parameters for the towed and the self-propelled conditions and for
   20 and 50 percent slips were included (table 5) whenever the wheel passed through one or more of these points."
   (paragraph 29, printed 18, PDF 31)

### Measurement and definitions of pull, torque, sinkage, slip, P/W, M/Wr_e, PN and r_e

1. Notation (printed ix and x, PDF 9 and 10): M "Wheel torque, m-N (ft-lb)"; M/Wr_e "Torque coefficient,
   dimensionless"; P "Pull (drawbar pull), N (lb)"; P/W "Pull coefficient, dimensionless"; P_T/W "Value of P/W when
   torque = 0"; PN "Power number M omega/W v_a, dimensionless"; PN_sp "Value of PN at self-propelled point (P/W = 0)";
   r_e "Effective wheel radius, cm (in.)"; r_r "Rolling radius of the wheel, cm (in.)"; v_a "Translational (carriage)
   speed, m/sec (ft/sec)"; v_w "Translational (wheel) speed, m/sec (ft/sec)"; W "Wheel load; weight, N (lb)"; z
   "Sinkage, cm (in.)"; z_sp "Sinkage at self-propelled point"; omega "Rotational velocity of the wheel, radians/sec".
2. r_e: Table 4 footnote "* r_e = d/2 - (h-h')/2" (PDF 82), with d the unloaded diameter, h and h' the unloaded and
   loaded section heights; for the GM XIII at 253 N, r_e = 38.4 cm (Table 4).
3. Pull, torque, load: measured continuously by the dynamometer (paragraph 15, PDF 21); Fig. 3 labels a Horizontal
   Force (Pull) Sensor, a Vertical Force (Load) Sensor and a Torque Sensor Mount (PDF 22).
4. Sinkage: "sinkage (hub movement)" (paragraph 15, printed 8, PDF 21); "the wheel hub movement, which is a measure of
   the wheel sinkage into the soil, was recorded" (paragraph 27, printed 15, PDF 28). The zero reference of sinkage is
   not stated in the pages read.
5. Slip: no formula is given in the pages read. Paragraph 20 fixes the scale implicitly: zero slip when carriage
   speed equals wheel speed, negative slip when the carriage is faster than the wheel, 100 percent when the carriage
   speed is 0. How v_w is obtained from omega (for example with r_r) is not stated in the pages read.
6. Towed point: torque M = 0 (paragraph 20); self-propelled point: pull P = 0 (paragraphs 20 and 28).

## 4. Cells I was unsure of

Positions: (x', y') on the rotated image in `out/scratch/`, then (u, v) on the unrotated `packet/pages/` image.

| Line | Column | Written | Doubt | Rotated (x', y') | Page (u, v) |
|---|---|---|---|---|---|
| 1-01 | sp_PN | 0.12 | 2 without bottom stroke; looks like 7 at low zoom; read 2 from its hooked top | (1447, 1074) r83 | (1074, 2157) p0083 |
| 2-05 | accel_m_s2 | +0.19 | last digit broken; pattern matches a broken 9; 3 or 8 not fully excluded | (1006, 1138) r84 | (1138, 2603) p0084 |
| 2-06 | v_m_s | 2.19 | last digit broken (upper loop fragments only); 9 or 0 | (823, 1204) r84 | (1204, 2786) p0084 |
| 2-06 | test_no | A71-008-6 | third digit faint, read 8 from loop fragments | (390, 1208) r84 | (1208, 3219) p0084 |
| 2-06 | x1_M_Wre | -0.06 | last digit broken; matches the 6 of -0.16 beside it (4 considered) | (2086, 1205) r84 | (1205, 1523) p0084 |
| 2-07 | x2_P_W | 0.09 | no sign printed; 9 broken | (2530, 1235) r84 | (1235, 1079) p0084 |
| 2-17 | x1_P_W | 0.08 | 8 versus 3; both loops closed, read 8 | (1968, 1664) r84 | (1664, 1641) p0084 |
| 3-10 | x1_sink_cm | 1.? | second digit almost entirely missing; NOT READ | (2263, 1356) r85 | (1356, 1338) p0085 |
| 3-11 | x1_sink_cm | 1.2 | 2 without bottom stroke (7 considered, top is hooked) | (2262, 1390) r85 | (1390, 1339) p0085 |
| 3-13 | accel_m_s2 | +0.29 | 9 broken (left loop arc and tail) | (985, 1489) r85 | (1489, 2616) p0085 |
| 3-16 | x2_PN | 0.60 | final 0 open at lower right | (2738, 1609) r85 | (1609, 863) p0085 |
| 3-17 | x2_PN | 0.7? | last digit in three fragments; 2 or 4; NOT READ | (2738, 1640) r85 | (1640, 863) p0085 |
| 4-09 | accel_m_s2 | +0.77 | decimal point missing, only the tops of both final digits printed; tops are 7-shaped | (996, 1263) r86 | (1263, 2613) p0086 |

Less doubtful but noted in the CSV: 1-10 x1_PN 0.48 (broken 4), 1-17 x1_P_W 0.34 (half of the 0), 3-09 tow_slip -7.3
(partly broken 3), 4-01 tow_PT_W 0.08 (8 open at the bottom), the broken M of every MPS on Table 5 (read MPS; the
text, paragraph 19, names only CPS, RS and MPS), and the faint or broken 2s and 8s of lines 2-06 to 2-08.

## 5. Other observations

### Printed numbers that disagree with other printed numbers

1. Table 5 line 1-09, x1_P_W: printed 0.46; the pass-2 lines above it give 0.46 and 0.41 (mean 0.435). The grand
   average 1-10 (0.41) equals the mean of 1-06 (0.36) and 1-09 (0.46), so the printed 0.46 was used downstream.
2. Table 5 line 3-09, x1_slip: printed -16.0; the pass values are -24.0 and -10.0 (mean -17.0).
3. Table 5 line 3-12, sp_slip: printed 1.3; the pass values are 2.5 and 1.0 (mean 1.75).
4. Table 5 line 4-03, x2_M_Wre: printed 0.49; the pass values are 0.57 and 0.58 (mean 0.575).
5. Small differences of 0.01 (possibly averages of unrounded values): 2-08 x1_M_Wre -0.03 versus -0.04 (from -0.06
   and -0.02; depends on my reading of -0.06), 2-11 x2_M_Wre +0.03 versus 0.04, 2-17 x2_P_W 0.24 versus 0.23, 3-15
   x1_P_W 0.30 versus 0.29. Slip averages of whole-percent values are rounded to whole percent: 2-23 (-16.0 from -15.5;
   69.0 from 68.5), 3-18 (35.0 from 34.5), 4-06 (69.0 from 68.5).
6. Text versus table: paragraph 21 gives RS wheel accelerations "between 0.19 m/sec^2 ... and 0.36 m/sec^2"; Table 5
   prints +0.18 for A71-005-6 pass 2 (line 2-02). Paragraphs 3 and 23 give 0.78 m/sec^2 as the largest wheel
   acceleration; Table 5 prints +0.79 for A71-019-6 pass 2 (line 4-02).
7. Paragraph 3 calls all 20 phase I tests "two-pass", but Table 5 prints only pass 1 for A71-003-6, A71-006-6 and
   A71-007-6, and Table 6 only pass 1 for A71-006-6, -007-6, -015-6 and -018-6.
8. Line 3-12: the second x-block of the A71-016-6 average line is printed as dashes although both passes (3-10,
   3-11) have values there (+5.0 and -1.0 slip).
9. Table 6 line 2-05, c2_sink, is printed with two decimals (1.21); every other sinkage value in Tables 5 and 6 has one.
10. The speeds of the same tests agree between Tables 5 and 6 on every line (for example A71-008-6 2.19, 2.16, 2.18 in
    both). The Table 5 LSS values and the Table 6 sand values of the same tests differ, as expected for different
    soils, but A71-009-6 pass 1 has the same first-block slip (-16.9) and P/W (-0.28) in both tables (M/Wr_e differs:
    -0.09 on LSS, -0.17 on sand); the Table 5 value carries no dagger. This may be a coincidence or a copying slip;
    the page does not say.

### Marks and scan quality

1. Table 5 is a poor bilevel scan of a typewritten original: many digits are broken (2s without their bottom stroke,
   8s and 9s in fragments, 0s missing an arc), with sheet 2 lines 2-06 to 2-08 the faintest. Every such cell was read
   at pixel level and compared with clean glyphs of the same digit on the same sheet.
2. Stray marks (none changes a value): dot after pass 1 on 1-01; dot in the left margin at 1-03; tick on the 0 of
   accel -0.20 (1-06); mark on sp_PN 0.10 (1-13); tick after x2_P_W 0.39 (1-13); dot after sp_sink 1.5 (1-16); mark
   above the decimal point of v 2.96 (1-18); ink blot inside the final 0 of x1_slip -14.0 (2-12); short dash in the left
   margin at the rule below 3-06; dot before tow_PT_W 0.08 (4-08); small dots in the left margins of sheet 4. "Test No."
   on sheet 4 has a stray mark ("Test'No.") and "Towed Point Data" prints as "Towed Foint Data".
3. Table 6 sheet 2: a thin vertical line runs down the first-portion sinkage column from the heading ("Sink-age cm")
   through the last line, crossing 0.3 (2-01) and 1.0 (2-06) between the decimal point and the last digit, and the
   dashes of 2-02 to 2-05. It does not hide any digit. A stray dot sits left of c2_M_Wre 0.62 (2-02) and above the
   decimal point of c1_M_Wre -0.19 (2-06).
4. The Table 5 caption prints "253N" without a space; Table 6 prints "253 N".
