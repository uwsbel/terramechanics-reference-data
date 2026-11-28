# Batch tables-wes-b1: notes of the Claude reading

Source: K.-J. Melzer, WES Technical Report M-71-10, Report 2 (NASA CR-129612). All page images were read rotated
90 degrees clockwise (the tables are printed sideways). Pixel positions below are given on the ORIGINAL, unrotated
page images in `packet/pages/` (u to the right, v downward, origin top-left), as `u0-u1, v0-v1` boxes around the
printed ink of the cell.

The columns of both tables match the column lists in TASK.md; no deviation.

Output: `t4.csv` (6 lines, 12 data columns plus note), `t8.csv` (50 lines: 19 on sheet 1, 25 on sheet 2, 6 on
sheet 3; 22 data columns plus note). Every line count matches `agreed-sheets.csv` (Table 4: 6 data rows; Table 8:
12 + 7, 16 + 9, 4 + 2 data and average rows).

## 1. Captions, headings and footnotes as printed

### Table 4 (PDF 82, no printed page label, one sheet, no sheet label)

Caption: "Table 4" / "Wheel Data" (underlined). The caption is "Wheel Data", not "Static Wheel Data".

Columns, left to right, as printed:

1. "Wheel"
2. "Load" / "N"
3. "Unloaded" / "Width b" / "cm"
4. "Unloaded" / "Diameter" / "d, cm"
5. Group "Radius": "Effective" / "r_e,* cm" (the asterisk is printed above the comma after the subscript e)
6. Group "Radius": "Rolling" / "r_r, cm"
7. Group "Section Height": "Unloaded" / "h, cm"
8. Group "Section Height": "Loaded" / "h', cm"
9. Group "Deflection": "h-h'" / "cm"
10. Group "Deflection": "delta**" (Greek small delta with two asterisks) / "%"
11. "Contact" / "Pres,ure" / "kN/m^2" (the s of "Pressure" is broken in the scan and looks like a comma)

Footnotes, as printed below the table:

1. "* r_e = d/2 - (h-h')/2" (printed as a built-up fraction: r subscript e = d over 2 minus h-h' over 2)
2. "** delta = 2(h-h')/d x 100" (built-up fraction: 2(h-h') over d, times 100)

Body: "GM XIII" at 253 N on line 1; "GM XV" printed once on line 2 and left blank on lines 3 to 6 (loads 253,
271, 289, 377 N). Dashes: GM XIII width b and contact pressure; GM XV contact pressure at 178, 271 and 377 N.

### Table 8 (PDF 93, 94, 95; no printed page labels; three sheets)

Captions:

1. Sheet 1 (PDF 93): "Table 8" / "Summary of Performance Parameters for Tests With the GM XV Wheel on LSS_5"
   (underlined; the 5 is a subscript).
2. Sheet 2 (PDF 94): "Table 8 (Continued)".
3. Sheet 3 (PDF 95): "Table 8 (Concluded)".

Column headings, identical on the three sheets, left to right:

1. "Test No."
2. "Type" / "of" / "Test"
3. "Pass" / "No."
4. "v_w or v_a" (v with subscript w, v with subscript a) / "(Constant)" / "m/sec"
5. "Accele-" / "ration" / "m/sec^2"
6. "Load" / "N"
7. Group "Towed Point Data": "P_T/W" (P with subscript T)
8. Group "Towed Point Data": "Slip" / "%"
9. Group "Towed Point Data": "Sink-" / "age" / "cm"
10. Group "Self-Propelled" / "Point Data": "PN_sp" (subscript sp)
11. Group "Self-Propelled Point Data": "Slip" / "%"
12. Group "Self-Propelled Point Data": "Sink-" / "age" / "cm"
13. Group "Data for 20 and 50 Percent Slip": "Slip" / "%"
14. "P/W"
15. "M/Wr_e" (subscript e)
16. "PN"
17. "Sink-" / "age" / "cm"
18. "Slip" / "%"
19. "P/W"
20. "M/Wr_e"
21. "PN"
22. "Sink-" / "age" / "cm"

The group heading "Data for 20 and 50 Percent Slip" spans columns 13 to 22 with no separate sub-heading for the
20 and 50 percent blocks; the blocks are told apart only by the printed 20 or 50 in their Slip column.

Footnote and sheet marks:

1. Sheet 1 only: "*Tests with fender." (below the table, left). Sheets 2 and 3 do not repeat it.
2. Sheet 1: "(Continued)" centered and "(1 of 3 Sheets)" at right, below the table.
3. Sheet 2: "(Continued)" and "(2 of 3 Sheets)".
4. Sheet 3: "(3 of 3 Sheets)" only.

## 2. Table 8: tests, marks and average lines

Sixteen test numbers appear, which matches the report's count of 16 two-pass CPS tests on LSS5 (para 4, printed 2,
PDF 15; para 24, printed 13, PDF 26):

1. A71-068-6 (CPS, no asterisk: the one test without fender), load 289 N
2. A71-072-6 (CPS*), 178 N
3. A71-100-6 (CPS*), 178 N
4. A71-060-6 (CPS*), 271 N
5. A71-064-6 (CPS*), 289 N
6. A71-096-6 (printed "-096-6"; CPS*), 289 N
7. A71-061-6 (CPS*), 289 N
8. A71-065-6 (printed "-065-6"; CPS*), 289 N
9. A71-069-6 (printed "-069-6"; CPS*), 289 N
10. A71-098-6 (printed "-098-6"; CPS*), 289 N
11. A71-097-6 (CPS*), 289 N
12. A71-099-6 (printed "-099-6"; CPS*), 289 N
13. A71-063-6 (CPS*), 289 N
14. A71-094-6 (printed "-094-6"; CPS*), 289 N
15. A71-075-6 (CPS*), 377 N
16. A71-095-6 (CPS*), 377 N

The type of test (CPS or CPS*) is printed only on pass 1 lines. Fifteen tests are marked "*" (with fender) and one,
A71-068-6, is not; this agrees with para 24 ("Seven (six on LSS4 and one on LSS5) of these 37 tests were
conducted without the fender") and para 47 (printed 39, PDF 52). Test numbers of second and later tests in a
group are printed without the "A71" prefix (for example "-096-6"); they are transcribed as printed.

"Avg" is always printed in the Pass No. column. What each average line summarizes, from the layout (blank lines
and rules) and checked by arithmetic (every printed average matches the mean of the member lines within rounding of the
last printed digit, except the three cells listed in section 5):

1. 1-03: A71-068-6, passes 1 and 2 (1-01, 1-02). Pass 2 has dashes for all performance data, so the average
   repeats pass 1; v and acceleration are the means of both passes.
2. 1-06: A71-072-6, lines 1-04, 1-05 (pass 2 dashes, same pattern).
3. 1-09: A71-100-6, lines 1-07, 1-08.
4. 1-12: A71-060-6, lines 1-10, 1-11.
5. 1-15: pass 1 of A71-064-6 and A71-096-6 (1-13, 1-14).
6. 1-18: pass 2 of the same two tests (1-16, 1-17).
7. 1-19: overall average of the four lines 1-13, 1-14, 1-16, 1-17 (set off by a blank space, above the rule).
8. 2-05: pass 1 of A71-061-6, -065-6, -069-6, -098-6 (2-01 to 2-04).
9. 2-10: pass 2 of the same four tests (2-06 to 2-09). Two of them (-065-6, -069-6) have dashes and -061-6 has
   dashes for the towed and self-propelled data, so some columns average fewer lines.
10. 2-11: overall average of 2-01 to 2-09 (all eight test lines).
11. 2-14: pass 1 of A71-097-6 and -099-6 (2-12, 2-13).
12. 2-17: pass 2 of the same (2-15, 2-16).
13. 2-18: overall average of 2-12, 2-13, 2-15, 2-16.
14. 2-21: pass 1 of A71-063-6 and -094-6 (2-19, 2-20).
15. 2-24: pass 2 of the same (2-22, 2-23).
16. 2-25: overall average of 2-19, 2-20, 2-22, 2-23.
17. 3-03: A71-075-6, passes 1 and 2 (3-01, 3-02); pass 2 has dashes everywhere except load (377), so the average
   repeats pass 1.
18. 3-06: A71-095-6, passes 1 and 2 (3-04, 3-05).

Tests grouped under one average have the same load and nearly the same wheel speed (for example A71-063-6 and
-094-6 at 2.98 and 2.90 m/sec, 289 N).

## 3. Setup, as the report states it

Citations are to Report 2 (this report) by paragraph, printed page and PDF page. Pages read for this section: PDF 5,
7, 9 to 11, 13 to 19, 21 to 29, 31, 32, 36, 39, 40, 42, 48, 51, 52, 58, 60, 63, 65, 66 (every text page of the body
except PDF 67, the literature list) and Table 1 (PDF 68); the figure pages other than Figs. 1, 3, 4 and 5 were not
read. "Not stated in the pages read" below means not in those pages.

### The wheel GM XV

1. Summary (printed xiii, PDF 13): "Two nearly identical Boeing-GM wire-mesh Lunar Roving Vehicle (LRV) wheels
   were laboratory tested in a lunar soil simulant to determine the influence of wheel speed and acceleration,
   wheel load, presence of a fender, travel direction, and soil strength on the wheel performance."
2. Para 1 (printed 1, PDF 14): "... the basic 81-cm (32-in.)-diam wire-mesh wheels, which were fabricated by
   General Motors Corporation (GMC) under contract with the Boeing Company. ... After the flight wheel (50 percent
   chevron-covered) was selected, the MSFC requested the WES to evaluate its performance in terms of parameters
   not previously tested."
3. Para 4 (printed 2, PDF 15): "During phase II of the program, 37 two-pass, single-wheel, "classical"
   programmed-slip tests were conducted, also with a 50 percent chevron-covered wheel (GM XV*), which had
   basically the same overall dimensions as the GM XIII wheel, but was slightly stiffer."
4. Footnote to para 3 and 4 (printed 2, PDF 15): "* Numbers indicate the number and sequence of the Boeing-GM
   wheels tested during the last 2-1/2 years at the WES. The GM XIII had been used in an earlier program, but was
   replaced by the GM XV during this program at the request of NASA."
5. Para 18 (printed 10, PDF 23): "Two nearly identical wire-mesh wheels were tested: the 82.2-cm (32.4-in.)-diam
   GM XIII during phase I, and the 81.5-cm (32.1-in.)-diam GM XV during phase II. Both wheels had a 50 percent
   chevron-tread cover. The GM XIII was slightly more flexible than the GM XV under the same static loading
   conditions on a hard surface. Wheel data are given in table 4."
6. Table 4 (PDF 82) for GM XV: unloaded width 23.2 cm, unloaded diameter 81.5 cm, unloaded section height 18.6 cm,
   and loaded section height, deflection, r_e and r_r at 178, 253, 271, 289 and 377 N.
7. Construction beyond "wire-mesh" and "50 percent chevron-tread cover", and the tread or chevron geometry, are
   not described in the pages read; the report refers to Report 1 (Green and Melzer, 1971b) for
   earlier work. Fig. 3 (PDF 22, photograph, no printed page label) shows the wheel with its chevron cover in the
   dynamometer.
8. Fender, para 24 (printed 13 to 14, PDF 26 to 27): "Seven (six on LSS4 and one on LSS5) of these 37 tests were
   conducted without the fender. During the first passes of the other 30 tests, the right-front fender was
   attached to the wheel, and during the second passes, the right-rear fender was attached to the wheel, thus
   simulating the right-path performance of the LRV." Para 47 (printed 39, PDF 52): "only one of the 16 tests on
   soil condition LSS5 was conducted without the fender to check this conclusion." The fender's geometry and
   mounting are not described in the pages read; Fig. 3 (PDF 22) labels a "Fender" above the wheel.

### Test facility and carriage

1. Summary (printed xiii, PDF 13): tests "were conducted with the U. S. Army Engineer Waterways Experiment Station
   single-wheel dynamometer system." Foreword (printed v, PDF 5): conducted by the Mobility Research Branch,
   Mobility and Environmental Division, WES; sponsored by the Apollo Program Office, NASA.
2. Para 15 (printed 8, PDF 21): "The dynamometer system used in these tests (fig. 3) can accommodate loads from
   approximately 67 N (15 lb) to 900 N (200 lb), and wheels ranging from about 45 cm (18 in.) to 114 cm (45 in.)
   in diameter. The system is equipped with instrumentation for continuous measurements of wheel load, pull,
   torque, sinkage (hub movement), carriage speed, and wheel speed. For more detailed description see Report 1 in
   this series (Green and Melzer, 1971b)."
3. Para 16 (printed 8, PDF 21): "The primary data recording system was an on-line digital computer. ...
   Alternatively, the analog signals can be recorded on tape and digitized later. This alternative was used in
   phase II of the program. The estimated accuracy of the system is 3 to 4 percent." Para 17: "Only results
   obtained from the primary recording system were used in the analysis."
4. Fig. 3 (PDF 22), caption "LRV wheel mounted in dynamometer system"; labels as printed: Sinkage Sensor, Wheel
   Drive System, Torque Sensor Mount, Drive Chains, Horizontal Force (Pull) Sensor, Horizontal Acceleration Sensor,
   Vertical Force (Load) Sensor, Rotary Position Marker, Fender, Wheel, Wheel Support Structure, and Support Frame
   (Carriage Drive System) (partly cut off at the page edge).
5. Lane: para 8 (printed 5, PDF 18): "A soil bin with air-dry, dense Yuma sand (moisture content = 0.5 percent) was
   used as an approach to the test bin of LSS." Para 9 (printed 5, PDF 18): "an LSS test section (length ≈7 m;
   ≈22 ft)" (the first approximately sign is blurred). Fig. 4a (printed 11, PDF 24) sketches the CPS test as Sand,
   Transition, LSS, Transition, Sand.

### LSS5 beds: preparation and characterization

1. Para 5 (printed 3, PDF 16): "The LSS was the same material as that used in previous studies (Green and Melzer,
   1971b)." Para 36 (printed 27, PDF 40) calls it "the silt-to-fine-sand lunar soil simulant". Fig. 1 (printed 4,
   PDF 17), LSS: C_u 33.00, d_50 0.11 mm, e_max 1.116, e_min 0.360, D' 2.10, gamma_s 2.85 g/cm^3.
2. Para 6 (printed 3, PDF 16): the range of strength levels was extended "to an even higher strength level
   designated as LSS5 (medium dense to dense, with essentially higher cohesion)."
3. Para 7 (printed 3 and 5, PDF 16 and 18): "Both soil conditions, LSS4 and LSS5, were prepared with wet LSS at
   average moisture contents of 1.8 percent (±0.2 percent) and 1.9 percent (±0.3 percent), respectively. The soil
   was thoroughly mixed in the test bins with water to produce a soil with a nearly uniform distribution of
   moisture. The moisture content was held constant by covering the test bins when not in use and occasionally
   spraying the surface slightly with water to compensate for evaporation. The soil was processed in place before
   each test by plowing it with a seed fork to a depth of 30 cm (12 in.) and applying compaction with a surface
   vibrator until the desired density was reached. During the testing cycles, the uniformity of the soil
   conditions was ensured by frequent determination of moisture content and density and by measurements with the
   WES cone penetrometer."
4. Para 9 (printed 5 to 6, PDF 18 to 19): the WES mechanical cone penetrometer measured the penetration resistance
   gradient G at points along and beside the center line before testing; "In phase II, the number of the
   above-mentioned penetrations was increased from three to five. However, in the last 12 tests of the program
   (No. 71-094-6 to 71-105-6), penetrations were not conducted after completion of the first pass. Maximum,
   minimum, and average G values for each test are summarized in table 2." (Table 2 was not read for this batch.)
5. Paras 11 to 14 (printed 6 and 8, PDF 19 and 21): dry and relative density of the lanes from G-dry density
   calibration relations (fig. 2); surface moisture before and after traffic, occasional density-box
   measurements; friction angles from vacuum triaxial and in situ plate shear tests of earlier studies; cohesion
   from trenching tests, "A few trenching tests were conducted for soil condition LSS5, which had not been tested
   before."
6. Table 1 (PDF 68), "Soil Properties and Parameters for Single-Wheel Tests; Before-Traffic Data", LSS5 columns
   (No. of tests, maximum, minimum, average):
   a. Penetration resistance gradient, MN/m^3: 75, 7.27, 5.91, 6.39.
   b. Dry density, g/cm^3, from gradient G: 75, 1.720, 1.696, 1.706; gravimetric: 7, 1.730, 1.608, 1.654.
   c. Moisture content, %, soil bin: 7, 2.3, 1.8, 2.0; surface: 45, 2.2, 1.6, 1.9.
   d. Relative density, %, from gradient G: 75, 61.0, 58.0, 59.0; gravimetric: 7, 62.0, 46.0, 52.0.
   e. Shear strength (average only): friction angle phi_s* 41.5 deg (footnote "*sigma_n = 5.8 kN/m^2"); friction
      angle phi_pl** 36.0 deg (footnote "**sigma_n = 7.32 kN/m^2"); cohesion c_tr 2.90 kN/m^2.

### Test type, slip programming

1. Para 24 (printed 13, PDF 26): "The CPS technique (paragraph 20) was used during 44 tests of this phase of the
   program. Thirty-seven of these tests were conducted as two-pass tests (21 tests on LSS4, table 7; 16 tests on
   LSS5, table 8). The speed ranged from 0.44 m/sec (1.4 ft/sec) to 3.12 m/sec (10.2 ft/sec),* with wheel
   acceleration zero and carriage acceleration ranging from -0.06 m/sec^2 (0.20 ft/sec^2) to -1.60 m/sec^2
   (5.25 ft/sec^2). Wheel loads ranged from 178 N (40 lb) to 377 N (85 lb), ... including the final nominal load
   of 289 N (65 lb).**" Footnote **: "The nominal load had to be changed during the program from 253 N (57 lb) to
   271 N (63 lb), and finally to 289 N (65 lb) because of changes in the payload of the LRV."
2. Footnote to para 37 (printed 29, PDF 42): "only the CPS test technique was used during phase II."
3. CPS means "Classical programmed-slip (CPS)" (para 19, printed 10, PDF 23). Para 20 (printed 10 and 12, PDF 23
   and 25): "The test was started with the wheel in the negative slip range (fig. 4a), i.e. the translational speed
   of the carriage (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a programmed, uniform
   rate (wheel speed was approximately constant during the test) to cause the wheel to pass through the towed
   condition (torque M = 0), the zero percent slip condition (carriage speed = wheel speed), the self-propelled
   condition (pull P = 0), etc., as slip progressively increased up to 90 percent, and in some instances to 100
   percent (carriage speed = 0)."
4. So, for Table 8 (all CPS), the speed column "v_w or v_a (Constant)" holds the constant wheel speed v_w, and the
   negative "Acceleration" is the carriage deceleration (para 24). The table itself does not say which speed or
   whose acceleration; this reading rests on paras 20 and 24.
5. The "*" mark: "Tests with fender" (Table 8 footnote). Pass 1 with the right-front fender, pass 2 with the
   right-rear fender (para 24). That pass 2 runs in the rut of pass 1 is not stated in so many words in the pages
   read; it is implied by "simulating the right-path performance of the LRV" (front then rear wheel on one path).

### Measured quantities and definitions

1. Notation (printed ix and x, PDF 9 and 10): "M Wheel torque, m-N (ft-lb)"; "M/Wr_e Torque coefficient,
   dimensionless"; "P Pull (drawbar pull), N (lb)"; "PN Power number Mω/Wv_a, dimensionless"; "PN_sp Value of PN
   at self-propelled point (P/W = 0)"; "PN_20", "PN_50" values at 20 and 50 percent slip; "P/W Pull coefficient,
   dimensionless"; "P_T/W Value of P/W when torque = 0"; "r_e Effective wheel radius, cm (in.)"; "r_r Rolling
   radius of the wheel, cm (in.)"; "v_a Translational (carriage) speed, m/sec (ft/sec)"; "v_w Translational
   (wheel) speed, m/sec (ft/sec)"; "W Wheel load; weight, N (lb)"; "z Sinkage, cm (in.)"; "z_sp Sinkage at
   self-propelled point"; "delta Wheel deflection, %"; "omega Rotational velocity of the wheel, radians/sec";
   "eta Efficiency Pv_a/Mω, dimensionless".
2. r_e: Table 4 footnote, r_e = d/2 - (h-h')/2, with d the unloaded diameter, h and h' the unloaded and loaded
   section heights. The footnote formula reproduces the printed GM XV r_e values within 0.05 cm.
3. Sinkage: para 27 (printed 15, PDF 28): "the wheel hub movement, which is a measure of the wheel sinkage into the
   soil, was recorded." Para 15: "sinkage (hub movement)".
4. Points tabulated, para 27 (printed 15, PDF 28): "Towed condition (P_T ; slip)", "Self-propelled condition
   (PN_sp ; slip)", "20 percent slip (P_20/W ; M_20/Wr_e ; PN_20)", "50 percent slip (P_50/W ; M_50/Wr_e ;
   PN_50)".
5. Pull, torque, wheel load and speeds: measured continuously by the dynamometer instrumentation (para 15); the
   sensors are named in Fig. 3. How each sensor works is not described in this report (Report 1 is cited).
6. Slip: the report does not print a slip formula in the pages read (Fig. 5, PDF 29, only labels the axis
   "Slip, %"). Para 20 fixes the convention:
   negative when v_a > v_w, zero when v_a = v_w, 100 percent when v_a = 0. Nor does it say how v_w is obtained from
   the wheel's rotation (which radius). Reader's observation, not a statement of the report: in every Table 8
   line PN_20 equals (M/Wr_e)/0.8 and PN_50 equals (M/Wr_e)/0.5 within the last printed digit (except line 2-18,
   section 5), which is what PN = Mω/(W v_a) gives if slip = 1 - v_a/v_w and v_w = ω r_e.
7. Efficiency, para 53 (printed 47, PDF 60): "The specific efficiency term (Pv_a/Mω) used herein is defined as the
   ratio of recoverable energy to total energy input".
8. Contact pressure (Table 4): not defined in the pages read.

## 4. Cells I was unsure of, or that carry a mark

All are transcribed with a value (no `?` was needed); the first one is the least certain.

| Line | Column | Value | Page | Ink box on the original page (u, v) | Why |
|---|---|---|---|---|---|
| 2-09 | tow_sink_cm | 0.7 | p0094 | u 1046-1067, v 1785-1831 | leading 0 very faint: only a dotted oval outline of 0 size is printed; read as 0 from that outline (no other digit fits it) |
| 2-09 | s20_P_W | 0.48 | p0094 | u 1047-1068, v 1226-1291 | leading 0 faint, legible |
| 2-09 | s50_sink_cm | 1.8 | p0094 | u 1049-1070, v 333-379 | 8 broken at the waist (upper loop closed, so not a 3) |
| 2-10 | s50_M_Wre | 0.58 | p0094 | u 1084-1105, v 543-608 | final 8 faint, dotted outline |
| 2-05 | s20_slip_pct | 20 | p0094 | u 889-909, v 1348-1377 | lower half of 2 and of 0 missing |
| 2-13 | tow_sink_cm | 0.3 | p0094 | u 1253-1273, v 1784-1833 | leading 0 partly broken |
| 2-04 | load_N | 289 | p0094 | u 852-872, v 2098-2146 | 8 broken, looks like S |
| 2-07 | test_no | -065-6 | p0094 | u 974-995, v 2800-2900 | final 6 broken (loop open) |
| 1-01 | test_no | A71-068-6 | p0093 | u 963-985, v 2729-2881 | 8 looks like S (same form as other 8s on the sheet) |
| 1-07 | test_no | A71-100-6 | p0093 | u 1278-1300, v 2722-2873 | second 0 broken on its left side |
| 1-14 | s50_sink_cm | 1.0 | p0093 | u 1596-1617, v 259-306 | the 1 is overstruck (blotted) |
| 1-14 | pass_no | 1 | p0093 | u 1627-1648, v 2509-2522 | heavy type |
| 3-01 | test_type | CPS* | p0095 | u 878-899, v 2583-2648 | C overstruck, dot inside |
| 3-05 | s50_PN | 1.20 | p0095 | u 1038-1059, v 343-408 | 1 overtyped, trace of another character |
| 1-18 | s20_P_W | 0.44 | p0093 | u 1768-1790, v 1148-1212 | legible; does not match the mean of its pass lines (section 5) |
| 2-18 | s50_PN | 1.17 | p0094 | u 1466-1487, v 440-505 | legible; does not match its member lines (section 5) |
| 2-25 | s20_M_Wre | 0.48 | p0094 | u 1797-1820, v 1124-1191 | legible; rounding differs from the four-line mean (section 5) |
| T4 line 1 | wheel | GM XIII | p0082 | u 1001-1022, v 3003-3167 | M broken |
| T4 line 2 | wheel | GM XV | p0082 | u 1095-1116, v 3052-3168 | M broken |
| T4 line 4 | rr_cm | 34.3 | p0082 | u 1297-1330, v 1925-2017 | final 3 slightly broken |
| T4 line 5 | h_cm | 18.6 | p0082 | u 1398-1428, v 1713-1804 | final 6 slightly broken |
| T4 line 6 | h_loaded_cm | 13.0 | p0082 | u 1496-1529, v 1497-1587 | final 0 broken |

## 5. Other observations

1. Printed values that do not follow from the other printed values (kept as printed, each glyph checked at 4x to
   6x zoom):
   a. Table 8 line 1-18, s20_P_W = 0.44; the mean of lines 1-16 (0.40) and 1-17 (0.52) is 0.46. The overall
      average 1-19 (0.46) agrees with the four-line mean (0.4625).
   b. Table 8 line 2-18, s50_PN = 1.17; the mean of the three available values (1.22, 1.12, 1.26) is 1.20, and
      2 x s50_M_Wre (0.60) is also 1.20.
   c. Table 8 line 2-25, s20_M_Wre = 0.48; the four-line mean is 0.4725 (rounds to 0.47); the mean of the two pass
      averages (0.48, 0.47) is 0.475. A rounding difference only.
   d. Table 4 line 1 (GM XIII), delta = 13.0; the footnote formula with the printed h-h' = 5.3 and d = 82.2 gives
      12.9.
2. Text against table: para 24 (printed 13, PDF 26) gives the carriage acceleration range of the 37 two-pass CPS
   tests as -0.06 to -1.60 m/sec^2, but Table 8 prints -0.05 (line 1-17), -1.85 (2-19) and -1.91 (2-22), outside
   that range.
3. Test numbers are printed with the prefix "A71-" in Table 8 but as "No. 71-094-6 to 71-105-6" in para 9
   (printed 5 to 6, PDF 18 to 19).
4. Typing: several cells, especially in the towed-point Slip column and in some 50 percent PN cells, are printed
   in visibly heavier type than their neighbors (listed in the `note` of each line: 1-08, 1-09, 1-13, 1-14, 1-16,
   1-17, 1-19, 2-05, 2-09, 2-10, 2-18, 3-03; also, not listed per line, tow_slip_pct on 2-04, 2-12, 2-14 and 2-19
   to 2-25, and tow_sink_cm on 2-19 to 2-25). This is a visual impression, not a measurement. It looks like retyping or a second typewriter pass; in every
   such cell the final characters are legible, and no cell shows two different digits on top of each other except
   where noted (1-14 s50_sink_cm, 3-01 test_type, 3-05 s50_PN).
5. Scan quality: sheet 1 (PDF 93) is the weakest scan, with broken strokes in 6, 8 and 0 (the 8 often looks like an
   S) and a slight tilt (about 0.8 degree; rows rise by about 26 px from left to right in the rotated image).
   Sheets 2 and 3 are cleaner; sheet 2 has several faint digits around lines 2-05 to 2-10. Stray dots: one above
   the right end of the top rule of sheet 1, one in the empty lower middle of sheet 3; neither touches a cell.
6. Line 2-13 (A71-099-6, pass 1) prints "50" in the 50 percent Slip column with dashes in the other four 50 percent
   cells; the pass-1 average 2-14 then repeats the 50 percent values of 2-12 alone.
7. Line 3-02 (A71-075-6, pass 2) prints dashes for speed and acceleration as well as all performance data; only
   the load (377) is printed.
8. Mechanical checks run on this transcription (scripts in `out/scratch/py/`): the number of ink groups on every
   printed line equals the number of non-empty cells in the CSV line, every cell's ink lies in a consistent column
   position on its sheet, and the average lines were recomputed (section 2). These checks confirm the layout and
   arithmetic consistency; they do not replace reading the digits.
