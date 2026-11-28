# Notes: WES M-71-10 Report 2, Tables 1 and 7 (batch tables-wes-b2), Claude's blind reading

Source: K.-J. Melzer, WES Technical Report M-71-10, Report 2 (NASA CR-129612). Every page image was read from
`packet/pages/` only. Tables were rotated 90 degrees clockwise (`magick -rotate 90`) and read in enlarged strips
(200 percent, four column groups), then re-checked line by line against a second set of crops (150 percent, three
different column groups). Positions below are given on the unrotated page image as (u, v) pixels, u to the right and v
downward, origin top left. For a rotated-image point (x', y'), u = y' and v = H - 1 - x', where H is the page image
height (p0068: 3449; p0089: 3208; p0090: 3253; p0091: 3255; p0092: 3242).

CSV conventions: `^` marks a superscript (m^3), `_` marks a subscript (φ_s, c_tr, M/Wr_e in notes). Greek letters and
the approximately-equal sign are written as printed (φ, ℓ, ≈). A printed dash is `-`; a blank cell is empty; `Avg` is
written in the Pass No. column, where it is printed.

## 1. Captions, headings and footnotes

### Table 1 (PDF 68, no printed page label, printed sideways)

Caption: "Table 1" / "Soil Properties and Parameters for Single-Wheel Tests; Before-Traffic Data".

Column headings: two unlabeled stub columns (property; method or parameter), then three groups with spanning heads
"LSS_4", "LSS_5", "Yuma Sand"; under each: "No. of Tests", "Maximum", "Minimum", "Average". The page's columns match
the CSV layout requested in TASK.md; no deviation.

Stub as printed, top to bottom: "Penetration Resistance" over "Gradient, MN/m^3" (one row, values printed between the
two text lines); "Dry Density, g/cm^3" with methods "Gradient G", "Gravimetric"; "Moisture Content, %" with "Soil Bin",
"Surface"; "Relative Density, %" with "Gradient G", "Gravimetric"; group heading "Shear Strength" with indented rows
"Friction Angle, deg" (φ_s*), "Friction Angle, deg" (φ_pℓ**), "Cohesion, kN/m^2" (c_tr). Horizontal rules separate
the property groups.

Footnotes: "*σ_n = 5.8 kN/m^2" and "**σ_n = 7.32 kN/m^2".

Body: 11 printed lines = 10 data rows (matches `agreed-sheets.csv`) plus the heading-only line "Shear Strength".

### Table 7 (PDF 89 to 92, no printed page labels, printed sideways)

Captions: sheet 1 "Table 7" / "Summary of Performance Parameters for Tests with the GM XV Wheel on LSS_4" (the V of XV
and the e of Wheel are partly broken in the scan); sheets 2 and 3 "Table 7 (Continued)"; sheet 4 "Table 7 (Concluded)".

Column headings, left to right (same on all four sheets):

1. "Test No."
2. "Type of Test"
3. "Pass No."
4. "v_w or v_a (Constant) m/sec"
5. "Accele- ration m/sec^2"
6. "Load N"
7. to 9. spanning head "Towed Point Data": "P_T/W", "Slip %", "Sink- age cm"
10. to 12. spanning head "Self-Propelled Point Data" (printed "Self Propelled", without the hyphen, on sheet 3 only):
    "PN_sp", "Slip %", "Sink- age cm"
13. to 22. spanning head "Data for 20 and 50 Percent Slip": "Slip %", "P/W", "M/Wr_e", "PN", "Sink- age cm", then
    "Slip %", "P/W", "M/Wr_e", "PN", "Sink- age cm"

Footnotes: sheet 1 "*Tests with fender."; sheet 3 "**Tests with fender and reversed chevron."; sheets 2 and 4 carry no
footnote. Sheet markers: "(1 of 4 Sheets)", "(2 of 4 Sheets)", "(3 of 4 Sheets)", "(4 of 4 Sheets)"; "(Continued)"
below sheets 1 to 3.

Line counts (data + average): sheet 1 29 (18 + 11), sheet 2 32 (20 + 12), sheet 3 30 (18 + 12), sheet 4 23 (14 + 9);
all match `agreed-sheets.csv`. Total 114 lines, 24 columns (23 data columns plus note).

## 2. Table 7: tests, marks and average lines

Tests: 28 distinct test numbers. 21 are two-pass tests (sheets 1, 2 and the first seven lines of sheet 3) and 7 are
four-pass tests with reversed chevron (sheets 3 and 4). This matches the text: "37 two-pass tests (21 tests on LSS_4,
table 7; 16 tests on LSS_5, table 8)" (paragraph 24, printed 13, PDF 26) and "seven four-pass tests on LSS_4 were
conducted with reversed chevron direction" (paragraph 4, printed 2, PDF 15).

Type of Test marks as printed:

1. `CPS*` (fender), 13 tests: A71-082-6, A71-101-6, A71-083-6, A71-056-6, A71-057-6, A71-058-6, A71-059-6,
   A71-054-6, A71-105-6, A71-103-6, A71-078-6, A71-077-6, A71-104-6.
2. `CPS**` (fender and reversed chevron), 7 tests: A71-088-6, A71-091-6, A71-087-6, A71-090-6, A71-092-6,
   A71-089-6, A71-093-6.
3. `CPS` without a mark, 7 tests: A71-055-6, A71-049-6, A71-079-6, A71-050-6, A71-051-6, A71-052-6, A71-053-6.
4. No type printed on any of its lines, 1 test: A71-102-6 (grouped with A71-082-6 at 178 N; line 1-24).

The type is printed only on a test's first line (pass 1), with one exception: A71-049-6 has `CPS` printed again on its
pass-2 line (1-07). The mark is written only where printed and never carried down.

Loads: 253 N (sheet 1 lines 1-01 to 1-22; sheet 2 lines 2-08 to 2-22; reversed-chevron tests A71-087/090/092),
178 N (A71-082/102, A71-101/083, A71-088/091), 289 N (A71-105-6 only), 377 N (A71-103/078, A71-077/104,
A71-089/093).

Average lines (which lines each summarizes, from the grouping by rules and blank lines; the arithmetic agrees with these
groupings except where noted in section 5):

1. Single-test, two-pass groups: the `Avg` line is the mean of passes 1 and 2 of that test. Lines 1-03 (1-01, 1-02),
   1-13, 1-16, 1-19, 1-22, 2-10, 2-13, 2-16, 2-19, 2-22, 2-25 (each over the two lines above).
2. Two-test, two-pass groups: an `Avg` after the pass-1 lines (mean of pass 1 of both tests), an `Avg` after the pass-2
   lines, and a final `Avg` separated by a blank line and closed by a rule (mean over both tests and both passes):
   1-06 (1-04, 1-05), 1-09 (1-07, 1-08), 1-10 (1-04, 1-05, 1-07, 1-08); 1-25 (1-23, 1-24), 1-28 (1-26, 1-27),
   1-29 (1-23, 1-24, 1-26, 1-27); 2-03 (2-01, 2-02), 2-06 (2-04, 2-05), 2-07 (2-01, 2-02, 2-04, 2-05); 2-28 (2-26,
   2-27), 2-31 (2-29, 2-30), 2-32 (2-26, 2-27, 2-29, 2-30); 3-03 (3-01, 3-02), 3-06 (3-04, 3-05), 3-07 (3-01, 3-02,
   3-04, 3-05).
3. Four-pass reversed-chevron groups: an `Avg` per pass, and an overall `Avg` for passes 1 and 2 and for passes 3 and 4.
   A71-088/091 (178 N): 3-10 (pass 1), 3-13 (pass 2), 3-14 (passes 1 and 2), 3-17 (pass 3), 3-20 (pass 4), 3-21
   (passes 3 and 4). A71-087/090/092 (253 N): 3-25 (pass 1), 3-29 (pass 2), 3-30 (passes 1 and 2), 4-04 (pass 3),
   4-08 (pass 4), 4-09 (passes 3 and 4). A71-089/093 (377 N): 4-12 (pass 1), 4-15 (pass 2), 4-16 (passes 1 and 2),
   4-19 (pass 3), 4-22 (pass 4), 4-23 (passes 3 and 4). The text says passes 1 and 2 "represented the performance of
   the LRV backing into undisturbed soil" and passes 3 and 4 "the LRV backing in its own ruts" (paragraph 25, printed
   14, PDF 27).

Where a line inside a group is all dashes, the group average simply repeats the line that has data (for example 1-28,
2-06, 2-19, 3-17, 4-15, 4-22). The overall averages agree within rounding with either the mean of all pass lines or
the mean of the two group averages; the table does not say which was used.

## 3. Setup (quoted from the report)

### Wheel GM XV

1. "Two nearly identical wire-mesh wheels were tested: the 82.2-cm (32.4-in.)-diam GM XIII during phase I, and the
   81.5-cm (32.1-in.)-diam GM XV during phase II. Both wheels had a 50 percent chevron-tread cover. The GM XIII was
   slightly more flexible than the GM XV under the same static loading conditions on a hard surface. Wheel data are
   given in table 4." (paragraph 18, printed 10, PDF 23)
2. "During phase II of the program, 37 two-pass, single-wheel, "classical" programmed-slip tests were conducted, also
   with a 50 percent chevron-covered wheel (GM XV*), which had basically the same overall dimensions as the GM XIII
   wheel, but was slightly stiffer." Footnote: "* Numbers indicate the number and sequence of the Boeing-GM wheels
   tested during the last 2-1/2 years at the WES. The GM XIII had been used in an earlier program, but was replaced by
   the GM XV during this program at the request of NASA." (paragraph 4, printed 2, PDF 15)
3. Origin: "...several versions of the basic 81-cm (32-in.)-diam wire-mesh wheels, which were fabricated by General
   Motors Corporation (GMC) under contract with the Boeing Company. ... After the flight wheel (50 percent
   chevron-covered) was selected, the MSFC requested the WES to evaluate its performance in terms of parameters not
   previously tested." (paragraph 1, no printed label (page 1), PDF 14)
4. Geometry, Table 4 "Wheel Data" (PDF 82, no printed label; read once by me from the page image for context, not part
   of this batch and not double-read): GM XV unloaded width b 23.2 cm, unloaded diameter d 81.5 cm, unloaded section
   height h 18.6 cm at every load. By load 178 / 253 / 271 / 289 / 377 N: effective radius r_e 38.9 / 38.5 / 38.4 /
   38.2 / 37.9 cm; rolling radius r_r 35.8 / 34.5 / 34.3 / 34.1 / 33.1 cm; loaded section height h' 15.0 / 14.1 / 13.8
   / 13.5 / 13.0 cm; deflection h-h' 3.6 / 4.5 / 4.8 / 5.1 / 5.6 cm and δ 8.8 / 11.0 / 11.8 / 12.5 / 13.7 %; contact
   pressure 5.58 kN/m^2 at 253 N and 5.71 kN/m^2 at 289 N, dashes at the other loads. Footnotes:
   "* r_e = d/2 - (h-h')/2" and "** δ = 2(h-h')/d x 100". (GM XIII at 253 N: width "-", d 82.2, r_e 38.4, r_r 33.9.)
5. Tread and chevrons: only "50 percent chevron-tread cover" / "50 percent chevron-covered" is stated. Chevron height,
   number, material, spacing, and the wire-mesh construction are not described in the pages read (PDF 9 to 52); the
   text refers to Report 1 (Green and Melzer, 1971b) for earlier descriptions.
6. Fender: Fig. 3 (PDF 22, no printed label) shows the wheel with a fender (label "Fender"). "Seven (six on LSS_4 and
   one on LSS_5) of these 37 tests were conducted without the fender. During the first passes of the other 30 tests,
   the right-front fender was attached to the wheel, and during the second passes, the right-rear fender was attached
   to the wheel, thus simulating the right-path performance of the LRV." (paragraph 24, printed 13 to 14, PDF 26 to 27).
   The fender's geometry, clearance and material are not stated in the pages read.
7. Reversed chevrons: "In seven additional four-pass tests on LSS_4, the wheel with fender was tested with reversed
   chevron direction to simulate backing-off and crater-extrication maneuvers. In these tests the fender sequence was
   as follows: a. Pass 1: Rear fender b. Pass 2: Front fender c. Pass 3: Rear fender d. Pass 4: Front fender ...
   Wheel loads during these tests were 178 N (40 lb), 253 N (57 lb), and 377 N (85 lb). The average wheel speed during
   these tests was 0.75 m/sec (2.5 ft/sec)." (paragraph 25, printed 14, PDF 27)

### Test facility and carriage

1. "The dynamometer system used in these tests (fig. 3) can accommodate loads from approximately 67 N (15 lb) to
   900 N (200 lb), and wheels ranging from about 45 cm (18 in.) to 114 cm (45 in.) in diameter. The system is equipped
   with instrumentation for continuous measurements of wheel load, pull, torque, sinkage (hub movement), carriage
   speed, and wheel speed. For more detailed description see Report 1 in this series (Green and Melzer, 1971b)."
   (paragraph 15, printed 8, PDF 21)
2. "The primary data recording system was an on-line digital computer. ... Alternatively, the analog signals can be
   recorded on tape and digitized later. This alternative was used in phase II of the program. The estimated accuracy
   of the system is 3 to 4 percent." (paragraph 16, printed 8, PDF 21). A secondary 36-channel oscillograph was used
   for quick looks; "Only results obtained from the primary recording system were used in the analysis."
   (paragraph 17, same page)
3. Fig. 3 "LRV wheel mounted in dynamometer system" (PDF 22) labels: Sinkage Sensor, Wheel Drive System, Torque Sensor
   Mount, Support Frame (Carriage Drive System) (left edge of this label is cut off in the photo), Horizontal Force
   (Pull) Sensor, Horizontal Acceleration Sensor, Drive Chains, Rotary Position Marker, Vertical Force (Load) Sensor,
   Fender, Wheel, Wheel Support Structure.
4. Test lane: G was measured "along the center line of an LSS test section (length ≈7 m; ≈22 ft)" (paragraph 9,
   printed 5, PDF 18; the first approximately sign is partly broken in the scan). "A soil bin with air-dry, dense Yuma
   sand (moisture content = 0.5 percent) was used as an approach to the test bin of LSS." (paragraph 8, printed 5,
   PDF 18). Fig. 4 (printed 11, PDF 24) shows the lane sequence "Sand, Transition, LSS, Transition, Sand". Bin width and
   depth are not stated in the pages read.

### LSS_4 beds: material, preparation, characterization

1. "The LSS was the same material as that used in previous studies (Green and Melzer, 1971b). ... Gradation and
   classification data, along with density and void ratio values, are given in fig. 1." (paragraph 5, printed 3,
   PDF 16). Fig. 1 (printed 4, PDF 17): LSS C_u 33.00, d_50 0.11 mm, e_max 1.116, e_min 0.360, D' 2.10, γ_s 2.85
   g/cm^3; Yuma sand 1.5, 0.12, 0.919, 0.608, 0.51, 2.67.
2. "LSS_4 appeared to have the predominant strength condition of the lunar soil." The tested levels were "LSS_1, LSS_2,
   LSS_3, and LSS_4; very loose to medium dense" and the new "LSS_5 (medium dense to dense, with essentially higher
   cohesion)". (paragraph 6, printed 3, PDF 16)
3. "Both soil conditions, LSS_4 and LSS_5, were prepared with wet LSS at average moisture contents of 1.8 percent
   (±0.2 percent) and 1.9 percent (±0.3 percent), respectively. The soil was thoroughly mixed in the test bins with
   water to produce a soil with a nearly uniform distribution of moisture. The moisture content was held constant by
   covering the test bins when not in use and occasionally spraying the surface slightly with water to compensate for
   evaporation. The soil was processed in place before each test by plowing it with a seed fork to a depth of 30 cm
   (12 in.) and applying compaction with a surface vibrator until the desired density was reached. During the testing
   cycles, the uniformity of the soil conditions was ensured by frequent determination of moisture content and density
   and by measurements with the WES cone penetrometer. The ranges of LSS_4 and LSS_5 soil properties of interest in
   this study are given in table 1." (paragraph 7, printed 3 to 5, PDF 16 to 18)
4. Number of vibrator passes, lift thickness and target G for LSS_4 are not stated in the pages read.

### Test types and slip programming

1. Phase I techniques: "a. Classical programmed-slip (CPS), identical to the programmed-slip technique used in the
   earlier studies b. Ramped-slip (RS) c. Modified programmed-slip (MPS)" (paragraph 19, printed 10, PDF 23).
2. CPS: "The test was started with the wheel in the negative slip range (fig. 4a), i.e. the translational speed of the
   carriage (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a programmed, uniform rate
   (wheel speed was approximately constant during the test) to cause the wheel to pass through the towed condition
   (torque M = 0), the zero percent slip condition (carriage speed = wheel speed), the self-propelled condition (pull
   P = 0), etc., as slip progressively increased up to 90 percent, and in some instances to 100 percent (carriage
   speed = 0)." ... "Wheel acceleration was zero (ω was constant), and carriage acceleration varied from test to test"
   (paragraph 20, printed 10 to 12, PDF 23 to 25).
3. Phase II (Table 7): "The CPS technique (paragraph 20) was used during 44 tests of this phase of the program.
   Thirty-seven of these tests were conducted as two-pass tests (21 tests on LSS_4, table 7; 16 tests on LSS_5, table
   8). The speed ranged from 0.44 m/sec (1.4 ft/sec) to 3.12 m/sec (10.2 ft/sec),* with wheel acceleration zero and
   carriage acceleration ranging from -0.06 m/sec^2 (0.20 ft/sec^2) to -1.60 m/sec^2 (5.25 ft/sec^2). Wheel loads
   ranged from 178 N (40 lb) to 377 N (85 lb), embracing the minimum and maximum LRV wheel load to be anticipated on the
   lunar surface due to load transfer, including the final nominal load of 289 N (65 lb).**" Footnotes: "* This range
   covered the speeds at which the LRV was to travel during the Apollo 15 mission." "** The nominal load had to be
   changed during the program from 253 N (57 lb) to 271 N (63 lb), and finally to 289 N (65 lb) because of changes in
   the payload of the LRV." (paragraph 24, printed 13, PDF 26). "Because of the results of phase I ... only the CPS
   test technique was used during phase II." (footnote, printed 29, PDF 42)
4. So in Table 7 the "v_w or v_a (Constant)" column is, for these CPS tests, the constant wheel speed, and the
   "Acceleration" column is the carriage acceleration (negative: the carriage slows). This reading follows from
   paragraphs 20 and 24; the table itself does not say which of v_w or v_a applies per line.
5. RS and MPS (phase I only, not in Table 7): paragraphs 21 to 23 (printed 12 to 13, PDF 25 to 26).

### Measurements and definitions

1. Measured quantities: "wheel load, pull, torque, sinkage (hub movement), carriage speed, and wheel speed"
   (paragraph 15, PDF 21). "In addition to these parameters, the wheel hub movement, which is a measure of the wheel
   sinkage into the soil, was recorded." (paragraph 27, printed 15, PDF 28)
2. Characteristic points: "a. Towed condition (P_T ; slip) b. Self-propelled condition (PN_sp ; slip) c. 20 percent
   slip (P_20/W ; M_20/Wr_e ; PN_20) d. 50 percent slip (P_50/W ; M_50/Wr_e ; PN_50)" (paragraph 27, printed 15,
   PDF 28).
3. Notation (printed ix and x, PDF 9 and 10): "M Wheel torque, m-N (ft-lb)"; "M/Wr_e Torque coefficient,
   dimensionless"; "P Pull (drawbar pull), N (lb)"; "PN Power number Mω/Wv_a, dimensionless"; "PN_sp Value of PN at
   self-propelled point (P/W = 0)"; "P/W Pull coefficient, dimensionless"; "P_T/W Value of P/W when torque = 0";
   "r_e Effective wheel radius, cm (in.)"; "r_r Rolling radius of the wheel, cm (in.)"; "v_a Translational (carriage)
   speed, m/sec (ft/sec)"; "v_w Translational (wheel) speed, m/sec (ft/sec)"; "W Wheel load; weight, N (lb)";
   "z Sinkage, cm (in.)"; "z_sp Sinkage at self-propelled point, cm (in.)"; "z_x Sinkage at a given slip x (e.g. 20 or 50%), cm (in.)"; "ω Rotational
   velocity of the wheel, radians/sec"; "η Efficiency Pv_a/Mω, dimensionless".
4. r_e: Table 4 footnote "r_e = d/2 - (h-h')/2" (PDF 82), d unloaded diameter, h and h' unloaded and loaded section
   heights.
5. Slip: no formula is printed in the pages read. Paragraph 20 fixes the end points (0 percent when carriage speed =
   wheel speed, 100 percent when carriage speed = 0, negative when the carriage is faster than the wheel), which is
   consistent with slip = (v_w - v_a)/v_w x 100, but that formula is my inference, not a quotation. How v_w is
   obtained from ω (with r_e or r_r) is not stated in the pages read. Observation from the table (not from the text):
   nearly every data line satisfies PN = (M/Wr_e)/(1 - s) at s = 0.20 and 0.50 within 0.01 to 0.02, which is what
   PN = Mω/(W v_a) gives if v_w = ω r_e and s = 1 - v_a/v_w.
6. How pull and torque were reduced to the towed, self-propelled, 20 and 50 percent points of a CPS run (interpolation,
   smoothing, sampling interval) is not stated in the pages read. Paragraph 29 (printed 18, PDF 31) gives averaging of
   at least 20 points, one per 5 cm of lane, but for the RS and MPS constant-slip portions only.
7. Use of PN: "The PN versus P/W relation is especially important, because it expresses the energy consumed per unit
   of distance of travel per unit wheel load or vehicle weight in relation to pull or slope-climbing ability."
   (paragraph 26, printed 15, PDF 28)

### Table 1 properties and methods

1. Penetration resistance gradient G, MN/m^3: "The standard WES mechanical cone penetrometer was used throughout this
   study to measure the penetration resistance gradient G (Freitag, Green, and Melzer, 1970a). During the single-wheel
   tests in phase I, G was usually determined at three points along the center line of an LSS test section ... prior to
   testing (tables 1 and 2). Three additional penetrations were made 25 cm (10 in.) to the left and 25 cm to the right
   of the center line. ... In phase II, the number of the above-mentioned penetrations was increased from three to
   five." (paragraph 9, printed 5 to 6, PDF 18 to 19). Table 1 is labeled "Before-Traffic Data".
2. Dry density, "Gradient G": "relations between gradient G and dry density γ_d were established and used as
   calibration diagrams to determine the dry density and the relative density of the test lanes. The relation between
   G and γ_d for LSS at a moisture content of 0.8 percent (fig. 2) had already been determined; whereas the relation
   for a moisture content of 1.8 percent, which originally covered only a density range of 1.48 g/cm^3 (92.5 lb/ft^3)
   to 1.57 g/cm^3 (98.0 lb/ft^3), was extended to 1.78 g/cm^3 (111.0 lb/ft^3) (fig. 2). Existing relations were used
   to determine density and relative density of the Yuma sand test lanes." (paragraph 11, printed 6, PDF 19)
3. Dry density, "Gravimetric", and moisture "Soil Bin" / "Surface": "The surface moisture content of the LSS was
   determined in all tests before and after traffic, except in a few cases. In addition, density and bulk moisture
   content were occasionally determined by means of a density box. Usually, one or two measurements were made before
   and after traffic." (paragraph 12, printed 6, PDF 19). The word "gravimetric" and the label "Soil Bin" do not appear
   in the text I read; matching "Gravimetric" to the density box and "Soil Bin" to its bulk moisture is my inference
   (the counts agree: 10 for LSS_4 and 7 for LSS_5 in both rows).
4. Relative density, %: "D_r Relative density, % = 100 (e_max - e)/(e_max - e_min)" (Notation, printed ix, PDF 9),
   with e_max and e_min from Fig. 1. Check (mine): with γ_s = 2.85 and e = γ_s/γ_d - 1, the printed LSS_4 and LSS_5
   dry densities reproduce every printed relative density in Table 1 within 0.5 percentage point (for example 1.516
   g/cm^3 gives 31.2, printed 31.0); Yuma sand with γ_s = 2.67 likewise (1.542 gives 60.3, printed 60.0).
5. Friction angles: "Angles of internal friction based on vacuum triaxial and in situ plate shear tests were determined
   for LSS and Yuma sand conditions from results of the earlier studies. Average values for the various soil
   conditions are given in table 1." (paragraph 13, printed 6, PDF 19). Notation: "φ_s Secant friction angle
   determined from triaxial tests, deg"; "φ_pℓ Angle of internal friction determined from in situ plate tests, deg"
   (printed x, PDF 10). Normal stresses from the Table 1 footnotes: 5.8 kN/m^2 (φ_s) and 7.32 kN/m^2 (φ_pℓ).
6. Cohesion c_tr: "Cohesion, based on trenching tests, was determined as in the previous test programs. A few trenching
   tests were conducted for soil condition LSS_5, which had not been tested before. Average cohesion values for the
   various soil conditions are given in table 1." (paragraph 14, printed 6 to 8, PDF 19 to 21). Notation: "c_tr
   Cohesion determined from trenching tests, kN/m^2 (psi)" (printed ix, PDF 9).
7. "No. of Tests" is not defined in the text; for G it presumably counts penetrations, but the report does not say.

## 4. Cells I was unsure of

1. Table 7 line 1-14, column s50_PN, printed `1.0` followed by a solid overstruck blot: written `1.0?`. The last digit
   is unreadable (a digit typed over another). Page image p0089 u 1387 to 1412, v 344 to 364 (rotated image x 2843 to
   2863, y 1387 to 1412). For information only: M/Wr_e = 0.50 at 50 percent slip would give 1.00, and the average line
   1-16 (1.01, with 1.02 on line 1-15) is consistent with 1.00; this is not a reading.

Cells read with confidence despite a mark (no `?`):

1. 1-16 s50_slip `50`: the 5 is heavier, as if overstruck (p0089 u 1465 to 1490, v 2697 to 2711).
2. 2-07 s50_P_W `0.46`: the 0 is heavier (p0090 u 932 to 957, v 630 to 705).
3. 3-29 s20_sink_cm `1.9`: the 9 is partly broken but has the 9's tail and no lower loop (p0091 u 1962 to 1987, v 829
   to 883).
4. 4-03 v `0.70`: the 7 and 0 touch.
5. Table 1 Yuma relative density minimum `51.0`: the 5 and 1 touch (p0068 u 1467 to 1494, v 674 to 708).
6. Table 1 Yuma cohesion `≈0.0`: the sign is two stacked tildes, read as the approximately-equal sign (p0068 u 1766 to
   1787, v 518 to 540).

## 5. Printed values that disagree with other printed numbers

1. Line 1-10, s50_M_Wre printed 0.45; the lines it averages (1-04, 1-07, 1-08) give 0.48, the group averages 1-06 and
   1-09 give 0.47, and the printed s50_PN 0.97 corresponds to about 0.48 (p0089 u 1228 to 1253, v 2460 to 2535).
2. Line 1-22, s50_M_Wre printed 0.51; mean of 0.46 (1-20) and 0.52 (1-21) is 0.49 (p0089 u 1700 to 1722, v 2462 to
   2537).
3. Line 2-16, acceleration printed -0.36; mean of -0.21 (2-14) and -0.31 (2-15) is -0.26 (p0090 u 1285 to 1312, v
   2205 to 2300).
4. Line 3-29, s20_sink_cm printed 1.9; mean of 1.6, 2.3, 1.4 is 1.77. Same line, s50_P_W printed 0.45; mean of 0.41 and
   0.54 (3-27 is a dash) is 0.475 (p0091 u 1962 to 1985, v 597 to 670).
5. Line 4-11, s20_PN printed 0.40 with s20_M_Wre 0.36: PN = (M/Wr_e)/(1 - 0.2) would be 0.45; every other data line
   agrees with this relation within about 0.02. The average line 4-12 (0.46) uses 0.40 as printed (p0092 u 1230 to
   1252, v 920 to 995).
6. Minor (0.01 to 0.02): line 1-04 s20_PN 0.41 against 0.34/0.8 = 0.425, and s50_PN 0.90 against 0.44/0.5 = 0.88;
   line 4-23 s50_PN 1.10 against 1.11 from either averaging.
7. Text against Table 7: paragraph 24 (printed 13, PDF 26) gives the phase II carriage acceleration range as -0.06 to
   -1.60 m/sec^2, but Table 7 prints -0.03 for A71-055-6 (lines 1-01 to 1-03).
8. Text against Table 7: paragraph 24 (printed 13 to 14, PDF 26 to 27) says six of the 21 two-pass tests on LSS_4 were
   run without the fender (so 15 with it). Table 7 prints plain `CPS` (no fender mark) for seven tests (A71-055, 049,
   079, 050, 051, 052, 053) and `CPS*` for 13; A71-102-6 has no type printed. The counts differ by at least one test.

## 6. Other remarks for a careful reader

1. Scan: bilevel (black and white only) 300 dpi. Sheet 1 is crisp; sheets 2 to 4 are lighter, with broken type in
   places. Several decimal points on sheets 2 and 3 and in Table 1 look like commas (for example `1,561`, `0,76`,
   `2,90`, `62,0`); they are typewriter periods and are transcribed as `.`.
2. Stray marks, none part of a value: a tick between lines 1-09 and 1-10 near the self-propelled columns (p0089 u 1215,
   v 1415); a tick before PN_sp 0.17 on 3-01; a dot above v 2.14 on 3-02; a speck inside 0.38 (s20_M_Wre) on 3-03; a
   speck right of 0.52 (s20_PN) on 2-27; a dot right of the towed sinkage dash on 4-06; a dot above 0.53 (s50_P_W) on
   4-09; a small dot left of 7.27 (LSS_5 maximum G) in Table 1; a short tick after the subscript of the "LSS_4" head in
   Table 1.
3. Towed slip is printed positive, 2.5, on all three lines of A71-105-6 (2-23 to 2-25), the only positive towed-slip
   values on sheets 1 to 3; no minus sign is visible under magnification. Sheet 4 also has positive towed slip for
   A71-089-6 pass 1 (0.5, line 4-10) and the averages 4-12 (0.3) and 4-16 (0.2).
4. Lines that are dashes throughout (no data for that pass): 1-26, 2-05, 2-18, 3-16, 4-05, 4-13, 4-20; on 4-13 and 4-20
   the speed and acceleration are dashes as well, while the load is printed.
5. Table 1 row 1: I treated "Penetration Resistance / Gradient, MN/m^3" as one row whose label wraps, because the values
   sit vertically between the two label lines (label lines at rotated y about 1122 and 1180, values at about 1156).
   The property labels of the two-method groups (dry density, moisture, relative density) are printed once, centered
   between the two lines; I wrote each on the first line of its pair and left the second blank, with a note.
6. Text and table agree on: 21 two-pass and 7 four-pass reversed-chevron tests on LSS_4; speeds 0.44 to 3.12 m/sec;
   largest deceleration -1.60 m/sec^2 (line 2-21); loads 178 to 377 N; reversed-chevron test groups of 2, 3 and 2
   tests at 178, 253 and 377 N (paragraph 42, printed 35 and 38, PDF 48 and 51); reversed-chevron average wheel speed
   about 0.75 m/sec.
7. The text cites test numbers without the `A` prefix ("No. 71-094-6 to 71-105-6", paragraph 9, PDF 18); the table
   prints `A71-...-6`.
