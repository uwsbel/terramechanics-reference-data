# WES M-71-10 single-wheel tests: setup facts for virtual experiments

Status: no human reviewer has checked these facts yet. A separate AI session (Claude) compiled this list from the notes of the two AI readings of the reports and from the scanned pages; where the list says "I", it means that session.

Sources:

- K.-J. Melzer, "Performance of the Boeing LRV wheels in a lunar soil simulant; effect of speed, wheel load, and
  soil", U.S. Army Engineer Waterways Experiment Station (WES), Technical Report M-71-10, Report 2, December 1971
  (NASA CR-129612). Cited "Rpt. 2".
- A. J. Green and K.-J. Melzer, "Performance of Boeing LRV wheels in a lunar soil simulant; Report 1: Effect of
  wheel design and soil", WES Technical Report M-71-10, Report 1, 1971 (NASA CR-127695). Cited "Rpt. 1".

Inputs: two independent readings (Claude and Codex) of Rpt. 2 in batches tables-wes-b1, tables-wes-b2 and
experiments-wes-b1, and of Rpt. 1 in batch tables-wes-b3, plus the 300 dpi page images. Page images read for this
list: Rpt. 2 PDF 14, 15, 18, 23, 24, 25, 26, 27, 68, 82; Rpt. 1 PDF 14, 54 to 57, 66, 67, 72, 76.

Tags:

- [both]: both readers' notes state the fact consistently.
- [one: claude] or [one: codex]: only that reader's notes state it. "confirmed on page" means I also read it on the
  page image, with no disagreement to settle.
- [checked]: the readers stated it differently, or one reader's statement conflicted with the other's; I read the
  page to settle it (each such case is listed in section D).
- [page]: neither reader's notes state it; I read it on the page because a virtual experiment needs the point (mostly the
  Phase I test procedures of Rpt. 2, paragraphs 3 and 19 to 23, and the Rpt. 1 Appendix A control table).

Citation form: `WES M-71-10 Rpt. 2, printed <label>, PDF <n>`; table and figure pages carry no printed number and
are cited "printed none". "Para" is the report's paragraph number.

Units: Rpt. 2 prints SI-family units (cm, N, kN/m^2, MN/m^3, g/cm^3, m/sec), kept as printed, with coherent SI added
where useful. Rpt. 1 prints US customary units; they are converted here once with exact factors (1 in. = 0.0254 m,
1 lbf = 4.4482216152605 N, 1 psi = 6894.757 Pa, 1 pci = 1 lbf/in.^3 = 0.2714471 MN/m^3, 1 ft = 0.3048 m,
1 pcf = 16.01846 kg/m^3), with the printed value in parentheses. Arithmetic that is mine, not the report's, is
labeled "(my arithmetic)" or "(my comparison)".

---

## A. Report 2: GM XV (Phase II, Tables 4, 7, 8) and GM XIII (Phase I)

### A.1 Program

F2-01. Phase II comprised 37 two-pass "classical" programmed-slip (CPS) tests with the 50 percent chevron-covered
GM XV wheel, 21 on LSS4 (Table 7) and 16 on LSS5 (Table 8), plus seven four-pass tests on LSS4 with reversed chevron
direction (also in Table 7), 44 CPS tests in all. (WES M-71-10 Rpt. 2, printed 2, PDF 15; printed 13, PDF 26) [both]

F2-02. A footnote states that because of the Phase I results "only the CPS test technique was used during phase II."
(WES M-71-10 Rpt. 2, printed 29, PDF 42) [one: claude]

F2-03. Phase I comprised 20 two-pass single-wheel tests with the 50 percent chevron-covered GM XIII "without a
fender", using "Various programmed-slip, combined with constant-slip, techniques" on LSS4 at a wheel load of 253 N
(57 lb), with "a small amount of data" also collected in a dune sand of slightly higher strength than LSS4.
(WES M-71-10 Rpt. 2, printed none and 2, PDF 14 and 15) [page]

F2-04. Phase I wheel speeds "ranged between 0.75 m/sec (2.5 ft/sec) and 3.14 m/sec (10.3 ft/sec), and wheel
acceleration between 0 and 0.78 m/sec^2 (2.6 ft/sec^2)." (WES M-71-10 Rpt. 2, printed 2, PDF 15) [page]

F2-05. Phase I used three techniques, CPS in five tests ("identical to the programmed-slip technique used in the
earlier studies", that is, Rpt. 1), ramped-slip (RS) in seven tests and modified programmed-slip (MPS) in eight
tests. (WES M-71-10 Rpt. 2, printed 10, PDF 23; printed 12, PDF 25) [page]

### A.2 Wheels and fenders

F2-06. Report 2 tested two "nearly identical wire-mesh wheels", the GM XIII of 0.822 m diameter (printed 82.2 cm;
32.4 in.) in Phase I and the GM XV of 0.815 m diameter (printed 81.5 cm; 32.1 in.) in Phase II, and "Both wheels had
a 50 percent chevron-tread cover." (WES M-71-10 Rpt. 2, printed 10, PDF 23) [both]

F2-07. The wheels are versions of "the basic 81-cm (32-in.)-diam wire-mesh wheels, which were fabricated by General
Motors Corporation (GMC) under contract with the Boeing Company", and the selected flight wheel was the "50 percent
chevron-covered" one. (WES M-71-10 Rpt. 2, printed none, PDF 14) [both]

F2-08. The GM XV "had basically the same overall dimensions as the GM XIII wheel, but was slightly stiffer", and
"The GM XIII had been used in an earlier program, but was replaced by the GM XV during this program at the request
of NASA." (WES M-71-10 Rpt. 2, printed 2, PDF 15) [both]

F2-09. Table 4 ("Wheel Data") gives the GM XV an unloaded width b of 23.2 cm, an unloaded diameter d of 81.5 cm and
an unloaded section height h of 18.6 cm at every load. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82) [both]

F2-10. Table 4 gives the GM XV, at loads of 178, 253, 271, 289 and 377 N, effective radius r_e = 38.9, 38.5, 38.4,
38.2 and 37.9 cm. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82) [both]

F2-11. At the same five loads Table 4 gives the GM XV rolling radius r_r = 35.8, 34.5, 34.3, 34.1 and 33.1 cm,
loaded section height h' = 15.0, 14.1, 13.8, 13.5 and 13.0 cm, deflection h-h' = 3.6, 4.5, 4.8, 5.1 and 5.6 cm,
and delta = 8.8, 11.0, 11.8, 12.5 and 13.7 percent. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82)
[one: claude; confirmed on page] (Codex's notes give only the 289 N row, which agrees.)

F2-12. Table 4 prints a GM XV contact pressure only at 253 N (5.58 kN/m^2) and 289 N (5.71 kN/m^2), with dashes at
the other loads, and the report does not say how the contact area was obtained. (WES M-71-10 Rpt. 2, Table 4,
printed none, PDF 82) [both]

F2-13. For the GM XIII, Table 4 has one row, at 253 N: width printed as a dash, d = 82.2 cm, r_e = 38.4 cm,
r_r = 33.9 cm, h = 18.6 cm, h' = 13.3 cm, h-h' = 5.3 cm, delta = 13.0 percent. (WES M-71-10 Rpt. 2, Table 4, printed
none, PDF 82) [one: claude; confirmed on page] (Codex's notes give d, h and the dash width, which agree.)

F2-14. (My comparison) The Rpt. 2 GM XIII row equals the GM XIII row of Rpt. 1 Table 4 converted to cm for d
(82.17 cm), r_e (38.43 cm), r_r (33.93 cm) and h-h' (5.34 cm), but not for h and h', which Rpt. 1 prints as 7.453 and
5.350 in. (18.93 and 13.59 cm) against 18.6 and 13.3 cm here. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82;
WES M-71-10 Rpt. 1, Table 4, printed none, PDF 67) [page]

F2-15. Para 18 compares the two wheels' flexibility "under the same static loading conditions on a hard surface"
and refers to Table 4 for wheel data, which is all the report says about how Table 4 was measured. (WES M-71-10
Rpt. 2, printed 10, PDF 23) [both]

F2-16. Fig. 3, "LRV wheel mounted in dynamometer system", labels a "Fender" above the wheel. (WES M-71-10 Rpt. 2,
printed none, PDF 22) [both]

F2-17. Of the 37 two-pass tests, "Seven (six on LSS4 and one on LSS5) ... were conducted without the fender", and
"During the first passes of the other 30 tests, the right-front fender was attached to the wheel, and during the
second passes, the right-rear fender was attached to the wheel, thus simulating the right-path performance of the
LRV." (WES M-71-10 Rpt. 2, printed 13 and 14, PDF 26 and 27) [both]

F2-18. Table 8 marks 15 of its 16 tests "CPS*" (footnote "*Tests with fender.") and only A71-068-6 as plain "CPS",
which agrees with the text: "only one of the 16 tests on soil condition LSS5 was conducted without the fender".
(WES M-71-10 Rpt. 2, Table 8, printed none, PDF 93 to 95; printed 39, PDF 52) [both]

F2-19. Table 7 marks 13 tests "CPS*", 7 tests "CPS**" (footnote "**Tests with fender and reversed chevron.") and 7
tests plain "CPS" (A71-055-6, -049-6, -079-6, -050-6, -051-6, -052-6, -053-6), and prints no type for A71-102-6, so
its count of LSS4 two-pass tests without a fender (7, or 8 if A71-102-6 is counted) disagrees with the six stated in
para 24. (WES M-71-10 Rpt. 2, Table 7, printed none, PDF 89 to 92; printed 13, PDF 26) [both]

F2-20. In the seven four-pass tests on LSS4 "the wheel with fender was tested with reversed chevron direction to
simulate backing-off and crater-extrication maneuvers", with the fender sequence "Pass 1: Rear fender", "Pass 2:
Front fender", "Pass 3: Rear fender", "Pass 4: Front fender". (WES M-71-10 Rpt. 2, printed 14, PDF 27) [both]

F2-21. The four-pass tests ran at wheel loads of 178 N (40 lb), 253 N (57 lb) and 377 N (85 lb), and "The average
wheel speed during these tests was 0.75 m/sec (2.5 ft/sec)." (WES M-71-10 Rpt. 2, printed 14, PDF 27)
[one: claude; confirmed on page]

### A.3 Facility and carriage

F2-22. The tests "were conducted with the U. S. Army Engineer Waterways Experiment Station single-wheel dynamometer
system", and the wheels "were laboratory tested in a lunar soil simulant". (WES M-71-10 Rpt. 2, printed xiii,
PDF 13) [both]

F2-23. The dynamometer "can accommodate loads from approximately 67 N (15 lb) to 900 N (200 lb), and wheels ranging
from about 45 cm (18 in.) to 114 cm (45 in.) in diameter", and Report 2 refers to Report 1 "For more detailed
description". (WES M-71-10 Rpt. 2, printed 8, PDF 21) [both]

F2-24. Fig. 3 labels the "Support Frame (Carriage Drive System)", "Wheel Drive System", "Drive Chains", "Wheel
Support Structure", "Torque Sensor Mount", "Sinkage Sensor", "Horizontal Force (Pull) Sensor", "Vertical Force
(Load) Sensor", "Horizontal Acceleration Sensor" and "Rotary Position Marker", and Report 2 describes the drives in
no more detail than these labels and the speed programs of A.4. (WES M-71-10 Rpt. 2, printed none, PDF 22) [both]

F2-25. The primary recorder was "an on-line digital computer", and "Alternatively, the analog signals can be recorded
on tape and digitized later. This alternative was used in phase II of the program", with "The estimated accuracy of
the system is 3 to 4 percent" and "Only results obtained from the primary recording system were used in the
analysis."
(WES M-71-10 Rpt. 2, printed 8, PDF 21) [both]

F2-26. "Metric units (S.I.) are used in this report according to NASA and the Corps of Engineers regulations."
(WES M-71-10 Rpt. 2, printed xi, PDF 11) [one: claude]

### A.4 What is held constant in each test type, and how slip is programmed

F2-27. CPS, as printed: "The test was started with the wheel in the negative slip range (fig. 4a), i.e. the
translational speed of the carriage (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a
programmed, uniform rate (wheel speed was approximately constant during the test) to cause the wheel to pass
through the towed condition (torque M = 0), the zero percent slip condition (carriage speed = wheel speed), the
self-propelled condition (pull P = 0), etc., as slip progressively increased up to 90 percent, and in some
instances to 100 percent (carriage speed = 0)." (WES M-71-10 Rpt. 2, printed 10, PDF 23) [both]

F2-28. In the five Phase I CPS tests wheel speeds ranged from 1.5 m/sec (4.9 ft/sec) to 3.0 m/sec (9.9 ft/sec),
"Wheel acceleration was zero (ω was constant), and carriage acceleration varied from test to test between -0.07
m/sec^2 (0.23 ft/sec^2) and -1.14 m/sec^2 (3.74 ft/sec^2)". (WES M-71-10 Rpt. 2, printed 10 and 12, PDF 23 and 25)
[page] (Claude's notes quote the "ω was constant" clause; the speeds and accelerations were read on the page.)

F2-29. The footnote to that range reads: "The test lane was relatively short, especially for the tests at high
speeds, which resulted in the relatively large range of deceleration." (WES M-71-10 Rpt. 2, printed 12, PDF 25)
[page]

F2-30. The Phase I analysis also included "the average data from three CPS tests conducted in an earlier program
(Green and Melzer, 1971b) on LSS4 at wheel speeds of 0.75 m/sec (2.5 ft/sec)". (WES M-71-10 Rpt. 2, printed 12,
PDF 25) [page]

F2-31. In the RS tests the carriage speed was held constant within a test (1.50 m/sec (4.9 ft/sec) to 3.45 m/sec
(11.3 ft/sec) from test to test), while the wheel speed was held constant from the sand lane until the wheel "had
entered the LSS test lane and had traveled for 1 m (3.3 ft) or more", then "increased at a relatively small rate"
(slip rising "about 7 to 9 percent", accelerations 0.19 to 0.36 m/sec^2), then held constant again on LSS and sand,
covering slip from -17 to +15 percent at wheel speeds of 1.56 to 3.14 m/sec. (WES M-71-10 Rpt. 2, printed 12,
PDF 25) [page]

F2-32. A footnote says 0.36 m/sec^2 "was the largest acceleration that could be recorded in this specific test
series because of time-setting limits of the speed control system." (WES M-71-10 Rpt. 2, printed 12, PDF 25) [page]

F2-33. In the MPS tests the carriage speed "was held constant during a specific test" (0.89 m/sec (2.9 ft/sec) to
3.14 m/sec (10.3 ft/sec) from test to test), while the wheel ran at constant slip from the sand lane until it had
traveled 1 m (3.3 ft) or more on the LSS, then "the wheel speed was increased (carriage speed was held constant)"
(absolute slip increase 20 to 88 percent, accelerations 0.25 to 0.78 m/sec^2, wheel speeds 0.76 to 3.14 m/sec), then
held constant on LSS and sand, covering slip from -24 to +69 percent. (WES M-71-10 Rpt. 2, printed 12 and 13, PDF 25
and 26) [page]

F2-34. "Because of the restricted length of the LSS lane, constant-slip data on LSS could be recorded for only the
first constant-slip portion of three tests and for the second constant-slip portion of two tests (table 5)."
(WES M-71-10 Rpt. 2, printed 13, PDF 26) [page]

F2-35. Para 19 states: "The test condition simulating the relative motion of an actual vehicle wheel would be
between the CPS and the MPS modes." (WES M-71-10 Rpt. 2, printed 10, PDF 23) [page]

F2-36. Phase II CPS, as printed: "The speed ranged from 0.44 m/sec (1.4 ft/sec) to 3.12 m/sec (10.2 ft/sec), with
wheel acceleration zero and carriage acceleration ranging from -0.06 m/sec^2 (0.20 ft/sec^2) to -1.60 m/sec^2
(5.25 ft/sec^2)", the speed range covering "the speeds at which the LRV was to travel during the Apollo 15 mission".
(WES M-71-10 Rpt. 2, printed 13, PDF 26) [both]

F2-37. Para 4 names that range as wheel speed: "Wheel speeds ranged from 0.44 m/sec (1.4 ft/sec) to 3.12 m/sec
(10.2 ft/sec) with no wheel acceleration." (WES M-71-10 Rpt. 2, printed 2, PDF 15) [page]

F2-38. Tables 7 and 8 head the speed column "v_w or v_a (Constant) m/sec" and the next column "Acceleration
m/sec^2" without saying, line by line, which speed is meant; for these CPS tests both readers take the column as the
constant wheel speed v_w and the (negative) acceleration as the carriage's, from paras 20 and 24 (and para 4,
F2-37). (WES M-71-10 Rpt. 2, Tables 7 and 8, printed none, PDF 89 to 95) [both]

F2-39. Table 8 prints wheel speeds of 0.73 to 2.98 m/sec and accelerations of -0.05 to -1.91 m/sec^2, so three
printed accelerations (-0.05, -1.85, -1.91) fall outside the text's -0.06 to -1.60 m/sec^2, and Table 7 prints
-0.03 m/sec^2 for A71-055-6, also outside it. (WES M-71-10 Rpt. 2, Tables 7 and 8, printed none, PDF 89 and 93 to
95; printed 13, PDF 26) [both]

F2-40. Fig. 4, "Speed-time relations for different test techniques", draws for the CPS test (4a) a constant wheel
speed and a carriage speed that starts above it and falls linearly to zero across the LSS lane, beneath a lane
sequence "Sand, Transition, LSS, Transition, Sand", with no numerical scale. (WES M-71-10 Rpt. 2, printed 11,
PDF 24) [checked]

### A.5 Load

F2-41. Phase II wheel loads "ranged from 178 N (40 lb) to 377 N (85 lb), embracing the minimum and maximum LRV wheel
load to be anticipated on the lunar surface due to load transfer, including the final nominal load of 289 N (65
lb)." (WES M-71-10 Rpt. 2, printed 13, PDF 26) [both]

F2-42. "The nominal load had to be changed during the program from 253 N (57 lb) to 271 N (63 lb), and finally to
289 N (65 lb) because of changes in the payload of the LRV." (WES M-71-10 Rpt. 2, printed 13, PDF 26) [both]

F2-43. The legends of Figs. 21 to 23 print 271 N as "(61 lb)", and 271 N converts to 60.9 lb (my arithmetic), so
the "(63 lb)" of the footnote in F2-42 does not match its own SI value. (WES M-71-10 Rpt. 2, Figs. 21 to 23, within
printed 39 to 44, PDF 52 to 57) [one: codex]

F2-44. The Table 8 loads are 178, 271, 289 and 377 N, and the Table 7 loads are 178, 253, 289 (A71-105-6 only) and
377 N. (WES M-71-10 Rpt. 2, Tables 7 and 8, printed none, PDF 89 to 95) [both]

F2-45. By test, Table 8 has two tests at 178 N, one at 271 N, eleven at 289 N and two at 377 N. (WES M-71-10
Rpt. 2, Table 8, printed none, PDF 93 to 95) [one: claude]

F2-46. "Wheel load was constant (253 N; 57 lb) in all tests during phase I." (WES M-71-10 Rpt. 2, printed 12,
PDF 25) [page]

### A.6 Soil and bed preparation

F2-47. "The LSS was the same material as that used in previous studies (Green and Melzer, 1971b)", that is, the
crushed basalt of Rpt. 1 (F1-36). (WES M-71-10 Rpt. 2, printed 3, PDF 16) [both]

F2-48. Report 2 calls the LSS "the silt-to-fine-sand lunar soil simulant". (WES M-71-10 Rpt. 2, printed 27,
PDF 40) [one: claude]

F2-49. Fig. 1 gives, for the LSS, C_u = 33.00, d_50 = 0.11 mm, e_max = 1.116, e_min = 0.360, D' = 2.10 and
gamma_s = 2.85 (column printed "g/cm^3", that is 2850 kg/m^3), and for Yuma sand 1.5, 0.12 mm, 0.919, 0.608, 0.51
and 2.67. (WES M-71-10 Rpt. 2, printed 4, PDF 17) [one: claude]

F2-50. LSS4 "appeared to have the predominant strength condition of the lunar soil", and LSS5 is a higher level,
"medium dense to dense, with essentially higher cohesion". (WES M-71-10 Rpt. 2, printed 3, PDF 16) [both]

F2-51. "Both soil conditions, LSS4 and LSS5, were prepared with wet LSS at average moisture contents of 1.8 percent
(±0.2 percent) and 1.9 percent (±0.3 percent), respectively", mixed with water in the test bins, kept by covering
the bins when not in use and occasionally spraying the surface. (WES M-71-10 Rpt. 2, printed 3, PDF 16) [both]

F2-52. "The soil was processed in place before each test by plowing it with a seed fork to a depth of 30 cm (12
in.) and applying compaction with a surface vibrator until the desired density was reached." (WES M-71-10 Rpt. 2,
printed 5, PDF 18) [both]

F2-53. "During the testing cycles, the uniformity of the soil conditions was ensured by frequent determination of
moisture content and density and by measurements with the WES cone penetrometer." (WES M-71-10 Rpt. 2, printed 5,
PDF 18) [both]

F2-54. Table 1 ("Before-Traffic Data") gives for LSS5 (number, maximum, minimum, average): cone penetration
resistance gradient G 75, 7.27, 5.91, 6.39 MN/m^3; dry density from G 75, 1.720, 1.696, 1.706 g/cm^3 and
gravimetric 7, 1.730, 1.608, 1.654 g/cm^3; moisture, soil bin 7, 2.3, 1.8, 2.0 percent and surface 45, 2.2, 1.6,
1.9 percent; relative density from G 75, 61.0, 58.0, 59.0 percent and gravimetric 7, 62.0, 46.0, 52.0 percent;
phi_s 41.5 deg, phi_pl 36.0 deg, c_tr 2.90 kN/m^2 (averages only). (WES M-71-10 Rpt. 2, Table 1, printed none,
PDF 68) [both]

F2-55. Table 1 gives for LSS4 (number, maximum, minimum, average): G 200, 1.34, 0.72, 1.01 MN/m^3; dry density from
G 200, 1.545, 1.481, 1.516 g/cm^3 and gravimetric 10, 1.608, 1.521, 1.561 g/cm^3; moisture, soil bin 10, 2.1, 1.7,
1.9 percent and surface 140, 2.1, 1.6, 1.8 percent; relative density from G 200, 36.0, 25.0, 31.0 percent and
gravimetric 10, 45.0, 32.0, 38.0 percent; phi_s 38.5 deg, phi_pl 34.0 deg, c_tr 0.76 kN/m^2. (WES M-71-10 Rpt. 2,
Table 1, printed none, PDF 68) [page] (Codex's notes give the average G of 1.01 MN/m^3, which agrees.)

F2-56. Friction angles come from "vacuum triaxial and in situ plate shear tests" of the earlier studies (phi_s at
sigma_n = 5.8 kN/m^2, phi_pl at sigma_n = 7.32 kN/m^2, per the Table 1 footnotes), and cohesion from trenching
tests, "A few trenching tests were conducted for soil condition LSS5, which had not been tested before." (WES
M-71-10 Rpt. 2, printed 6 and 8, PDF 19 and 21; Table 1, printed none, PDF 68) [both]

F2-57. Dry and relative density of the lanes were obtained from G through calibration relations (Fig. 2, from mold
tests), the relation for 1.8 percent moisture being extended to 1.78 g/cm^3 (111.0 lb/ft^3). (WES M-71-10 Rpt. 2,
printed 6 and 7, PDF 19 and 20) [both]

F2-58. Para 9: "During the single-wheel tests in phase I, G was usually determined at three points along the center
line of an LSS test section (length ≈7 m; ≈22 ft) prior to testing", with three more penetrations 25 cm (10 in.) to
the left and right and three center-line penetrations "after completion of the first pass and after the last pass
of a test"; "In phase II, the number of the above-mentioned penetrations was increased from three to five", except
that in the last 12 tests (No. 71-094-6 to 71-105-6) none were made after the first pass. (WES M-71-10 Rpt. 2,
printed 5 and 6, PDF 18 and 19) [both]

F2-59. Table 2 gives, per test, G at pass 0, 0* ("Offset center line"), 1 and 2, surface moisture and occasional
gravimetric values, and marks the before-traffic average G of 4.26 MN/m^3 for A71-075-6 "Outlier; not included in
the soil mechanics evaluation". (WES M-71-10 Rpt. 2, Table 2, printed none, PDF 69 to 79) [both]

### A.7 Lane and test-section length

F2-60. "A soil bin with air-dry, dense Yuma sand (moisture content = 0.5 percent) was used as an approach to the test
bin of LSS." (WES M-71-10 Rpt. 2, printed 5, PDF 18) [both]

F2-61. "During certain tests in phase I of this program, a third soil bin containing Yuma sand was placed at the
other end of the LSS4 bin", so the wheel met the sequence Yuma sand, LSS4, Yuma sand (printed with double hyphens).
(WES M-71-10 Rpt. 2, printed 5, PDF 18) [one: codex; confirmed on page]

F2-62. The same paragraph says that "by screeding the sand and vibrating it twice with a surface vibrator, it was
possible to attain a sand strength level (in terms of penetration resistance) that came close to that of LSS4",
without saying whether this preparation applied only to those Phase I tests or also to the Phase II approach bin.
(WES M-71-10 Rpt. 2, printed 5, PDF 18) [checked]

F2-63. The only test-section length printed is "length ≈7 m; ≈22 ft" in the Phase I sentence of para 9 (F2-58);
the Phase II sentence changes only the number of penetrations, so no separate Phase II section length is printed.
(WES M-71-10 Rpt. 2, printed 5, PDF 18) [both]

### A.8 Measured channels

F2-64. "The system is equipped with instrumentation for continuous measurements of wheel load, pull, torque,
sinkage (hub movement), carriage speed, and wheel speed." (WES M-71-10 Rpt. 2, printed 8, PDF 21) [both]

F2-65. "In addition to these parameters, the wheel hub movement, which is a measure of the wheel sinkage into the
soil, was recorded." (WES M-71-10 Rpt. 2, printed 15, PDF 28) [both]

F2-66. Para 27 lists the tabulated points as "Towed condition (P_T ; slip)", "Self-propelled condition (PN_sp ;
slip)", "20 percent slip (P_20/W ; M_20/Wr_e ; PN_20)" and "50 percent slip (P_50/W ; M_50/Wr_e ; PN_50)", each
with sinkage in Tables 7 and 8. (WES M-71-10 Rpt. 2, printed 15, PDF 28) [both]

F2-67. Per-test curves are not in the report: "Plots for each test have been furnished to MSFC ... complete copies
of the computer print-outs of all tests were sent to MSFC on 19 February 1971 (phase I) and on 28 June 1971 (phase
II)." (WES M-71-10 Rpt. 2, printed 14, PDF 27) [both]

### A.9 Definitions as printed

F2-68. Notation: "P Pull (drawbar pull), N (lb)", "W Wheel load; weight, N (lb)", "P/W Pull coefficient,
dimensionless" and "P_T/W Value of P/W when torque = 0". (WES M-71-10 Rpt. 2, printed ix and x, PDF 9 and 10)
[both]

F2-69. Notation: "M Wheel torque, m-N (ft-lb)", "M/Wr_e Torque coefficient, dimensionless" and "r_e Effective wheel
radius, cm (in.)". (WES M-71-10 Rpt. 2, printed ix and x, PDF 9 and 10) [both]

F2-70. Notation: "PN Power number Mω/Wv_a, dimensionless", "PN_sp Value of PN at self-propelled point (P/W = 0)",
"ω Rotational velocity of the wheel, radians/sec", "v_a Translational (carriage) speed, m/sec (ft/sec)" and "v_w
Translational (wheel) speed, m/sec (ft/sec)". (WES M-71-10 Rpt. 2, printed ix and x, PDF 9 and 10) [both]

F2-71. Para 26 restates "the power number PN (Mω/Wv_a)" and says the PN versus P/W relation "expresses the energy
consumed per unit of distance of travel per unit wheel load or vehicle weight in relation to pull or slope-climbing
ability". (WES M-71-10 Rpt. 2, printed 14 and 15, PDF 27 and 28) [both]

F2-72. Notation: "η Efficiency Pv_a/Mω, dimensionless", described as "the ratio of recoverable energy to total
energy input". (WES M-71-10 Rpt. 2, printed x, PDF 10; printed 47, PDF 60) [one: claude]

F2-73. The effective radius is defined only by the Table 4 footnote "* r_e = d/2 - (h-h')/2" (d unloaded diameter,
h and h' unloaded and loaded section heights), and the rolling radius r_r ("Rolling radius of the wheel") is
tabulated beside it with no formula or measurement method. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82;
printed ix, PDF 9) [both]

F2-74. Table 4 also defines "** delta = 2(h-h')/d x 100". (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82)
[both]

F2-75. No slip formula is printed; para 20 fixes only the end points: negative slip when "the translational speed of
the carriage (v_a) was greater than that (v_w) of the wheel", zero at "carriage speed = wheel speed", and 100 percent
at "carriage speed = 0". (WES M-71-10 Rpt. 2, printed 10, PDF 23) [both]

F2-76. Some figure axes print other symbols: Fig. 19b labels the torque coefficient "Mω/Wr_e", Fig. 20 labels the
power number "Mω/Wr_e" and Fig. 25 prints "M/(Wv_a)" (Figs. 12b and 13 likewise for LSS4), while the notation,
Tables 7 and 8 and para 26 use M/Wr_e and Mω/Wv_a. (WES M-71-10 Rpt. 2, Figs. 12b and 13, printed 30 and 31,
PDF 43 and 44; Figs. 19b and 20, printed 40 and 41, PDF 53 and 54; Fig. 25, within printed 45 to 51, PDF 58 to 64)
[one: codex]

F2-77. Tables 7 and 8 print the towed-point P_T/W as a positive number, while Figs. 12a and 19a plot the towed point
(TP) on the negative side of the P/W axis. (WES M-71-10 Rpt. 2, printed 30 and 40, PDF 43 and 53) [one: codex]

### A.10 Gravity

F2-78. No gravity value is printed; the wheels "were laboratory tested" with the WES dynamometer system, so Earth
gravity applies by the setting, not by a printed value. (WES M-71-10 Rpt. 2, printed xiii, PDF 13) [both]

F2-79. The report contrasts "lunar conditions (no air-pore pressure)" with "terrestrial conditions on the same soil"
and recommends tests with air-pore pressure measured or "scale-model tests ... under vacuum conditions". (WES
M-71-10 Rpt. 2, printed 27, PDF 40; printed 53, PDF 66) [one: claude]

### A.11 Passes

F2-80. For the two-pass tests the only statement of how pass 2 relates to pass 1 is the fender sequence
(right-front on pass 1, right-rear on pass 2) "thus simulating the right-path performance of the LRV"; the report
does not say in words that pass 2 ran in the pass-1 rut. (WES M-71-10 Rpt. 2, printed 14, PDF 27) [checked]

F2-81. The bed was "processed in place before each test", not before each pass, and penetrations were made on the
center line "after completion of the first pass and after the last pass of a test"; no re-preparation between
passes is described. (WES M-71-10 Rpt. 2, printed 5, PDF 18) [checked]

F2-82. In the four-pass tests "the average parameters of passes 1 and 2 represented the performance of the LRV
backing into undisturbed soil, and the average parameters of passes 3 and 4 represented the performance of the LRV
backing in its own ruts." (WES M-71-10 Rpt. 2, printed 14, PDF 27) [both]

F2-83. Several Table 8 pass-2 lines (for example A71-068-6, A71-072-6 and A71-075-6) print dashes for all
performance data, so those passes have no tabulated results. (WES M-71-10 Rpt. 2, Table 8, printed none, PDF 93 to
95) [both]

---

## B. Report 1: six wheels (Table 5)

### B.1 Program

F1-01. "A programmed-slip technique was used in all the single-wheel tests", and Table 5 lists 24 test numbers
(003-6 to 021-6 and 024-6 to 028-6): 22 programmed-slip tests of two passes each and two constant-slip tests. (WES
M-71-10 Rpt. 1, printed 9, PDF 17; Table 5, printed none, PDF 68 to 71) [both]

F1-02. Para 3 plans "Three programmed-slip tests ... with the 50 percent chevron-covered (GM X) wheel at the design
load of 57 lb on each of the four soil conditions" and says "Two programmed-slip tests usually were conducted with
the other wheels on each soil condition." (WES M-71-10 Rpt. 1, printed 2, PDF 10) [one: claude]

F1-03. Table 5 groups the tests as GM IX on LSS1 (018-6, 019-6); GM X on LSS1 (003-6, 006-6, 008-6), LSS2 (005-6,
010-6, 012-6) and LSS3 (004-6, 007-6, 009-6); GM X constant slip on LSS2 (011-6) and LSS1 (013-6); GM XI on LSS1
(014-6) and LSS3 (015-6); GM XII on LSS1 (016-6, 017-6); GM XIII on LSS1 (020-6, 021-6) and LSS4 (026-6, 027-6,
028-6); GM XIV on LSS1 (024-6, 025-6). (WES M-71-10 Rpt. 1, Table 5, printed none, PDF 68 to 71) [both]

F1-04. Para 3 says the GM X was tested on all four soils, but Table 5 lists no GM X test on LSS4; the LSS4 tests
are under GM XIII, which para 25 calls essentially alike to the GM X. (WES M-71-10 Rpt. 1, printed 2, PDF 10;
Table 5, printed none, PDF 70 and 71) [one: claude]

F1-05. Para 37 says the GM XI's performance "was very poor in soil conditions LSS1 and LSS2", whereas Tables 5 and 2
put the GM XI tests on LSS1 (014-6) and LSS3 (015-6). (WES M-71-10 Rpt. 1, printed 13 and 14, PDF 21 and 22; Table
5, printed none, PDF 69 and 70) [both]

### B.2 Wheels

F1-06. "Six 32-in.-diam metal-elastic wheels were tested" (0.813 m), with surfaces tabulated as GM IX "75%
chevron-tread cover*", GM X "50% chevron-tread cover*", GM XI "GM IX covered with inner tube*", GM XII "GM XI with
rubber grousers added*", GM XIII "50% chevron-tread cover*" and GM XIV "Open mesh (GM X with chevron-tread
removed)", where "* Over the portion of the wheel normally in contact with the ground." (WES M-71-10 Rpt. 1, printed
9, PDF 17) [both]

F1-07. "The GM X and GM XIII were essentially alike." (WES M-71-10 Rpt. 1, printed 9, PDF 17) [both]

F1-08. "The GM XI was formed by covering the 75 percent chevron-covered version with a 9.00-14 inner tube." (WES
M-71-10 Rpt. 1, printed 9, PDF 17) [both]

F1-09. Para 37 adds that the tube "was split and stretched over the GM IX wheel's wire-mesh framework". (WES M-71-10
Rpt. 1, printed 13 and 14, PDF 21 and 22) [one: codex]

F1-10. For the GM XII, "Because air pore pressure development was suspected", grousers were glued to the GM XI's
rubber surface, "V-belts, approximately 3/4 in. high and 3/4 in. wide at the base, mounted perpendicular to the
direction of travel" (19 mm by 19 mm). (WES M-71-10 Rpt. 1, printed 9, PDF 17) [both]

F1-11. "The chevron tread was removed from the GM X wheel to produce an open-mesh version (GM XIV) without treads or
cover of any type." (WES M-71-10 Rpt. 1, printed 14, PDF 22) [one: claude]

F1-12. The summary calls the tread "a metal chevron tread", and the foreword says the wheels were "furnished by the
A. C. Electronics Division of General Motors Corporation" and "modified by the WES". (WES M-71-10 Rpt. 1, printed
xiii, PDF 8; printed v, PDF 3) [one: codex]

F1-13. Table 4 ("Wheel Data") gives, at a load of 57 lb (253.5 N) for every wheel, the carcass diameter d, the
rolling and effective radii, the unloaded and loaded section heights and the deflection listed in the table below.
(WES M-71-10 Rpt. 1, Table 4, printed none, PDF 67) [page] (Codex's notes give the six carcass diameters, which
agree.)

| Wheel | d | r_r (rolling) | r_e (effective) | h (unloaded) | h' (loaded) | Deflection, computed | Deflection, % |
|---|---|---|---|---|---|---|---|
| GM IX | 80.62 cm (31.74 in.) | 34.67 cm (13.65 in.) | 37.97 cm (14.95 in.) | 18.16 cm (7.150 in.) | 13.49 cm (5.310 in.) | 4.67 cm (1.840 in.) | 11.59 |
| GM X | 81.53 cm (32.10 in.) | 34.75 cm (13.68 in.) | 38.43 cm (15.13 in.) | 18.62 cm (7.330 in.) | 13.72 cm (5.400 in.) | 4.90 cm (1.93 in.) | 12.02 |
| GM XI | 77.29 cm (30.43 in.) | 34.19 cm (13.46 in.) | 36.98 cm (14.56 in.) | 16.50 cm (6.497 in.) | 12.67 cm (4.988 in.) | 3.83 cm (1.509 in.) | 9.92 |
| GM XII | 79.55 cm (31.32 in.) | 34.19 cm (13.46 in.) | 38.43 cm (15.13 in.) | 17.63 cm (6.939 in.) | 14.95 cm (5.884 in.) | 2.68 cm (1.055 in.) | 6.74 |
| GM XIII | 82.17 cm (32.35 in.) | 33.93 cm (13.36 in.) | 38.43 cm (15.13 in.) | 18.93 cm (7.453 in.) | 13.59 cm (5.350 in.) | 5.34 cm (2.103 in.) | 13.00 |
| GM XIV | 81.03 cm (31.90 in.) | 33.81 cm (13.31 in.) | 38.10 cm (15.00 in.) | 18.37 cm (7.232 in.) | 13.55 cm (5.335 in.) | 4.82 cm (1.897 in.) | 11.89 |

F1-14. Table 4 has no wheel-width column; the tire print (11.00 by 6.85 in., that is 27.94 by 17.40 cm), contact
area (62.00 in.^2, 400.0 cm^2) and contact pressure (0.92 psi, 6.34 kPa) are given for the GM X only. (WES M-71-10
Rpt. 1, Table 4, printed none, PDF 67) [both]

F1-15. The footnote "*r_e = d/2 - (h-h')/2" reproduces the printed r_e within 0.01 in. for four wheels but not for
the GM X (15.13 in. printed, 15.085 in. by the formula from the same row) or the GM XI (14.56 in. printed, 14.46
in. by the formula). (WES M-71-10 Rpt. 1, Table 4, printed none, PDF 67) [checked]

F1-16. On all six rows the computed deflection equals h - h', and the percent deflection equals the computed
deflection divided by d/2, times 100 (my arithmetic, matching Claude's note); the report prints no formula for the
percent column. (WES M-71-10 Rpt. 1, Table 4, printed none, PDF 67) [one: claude; confirmed on page]

F1-17. Fig. 10 (GM X on LSS1) prints "WHEEL LOAD: 57 lb", "WHEEL rpm: 19.2" and "WHEEL EFFECTIVE RADIUS: 15.1 in."
(253.5 N, 2.011 rad/s, 0.3835 m). (WES M-71-10 Rpt. 1, printed none, PDF 36) [both]

### B.3 Load

F1-18. All tests ran at the "design load of 57 lb" (253.5 N), the load of every Table 4 row and of the plotted tests
("W = WHEEL LOAD = 57 LB"). (WES M-71-10 Rpt. 1, printed 2, PDF 10; Table 4, printed none, PDF 67; Fig. 11, printed
none, PDF 37) [both]

F1-19. Fig. A4 is captioned "Scheme showing principle of vertical force (load) measurement and means of
maintaining constant load (counterweighted frame)", draws the wheel on a pivoted frame with a counterweight, and
gives "Transducer Range: 150 lb max" (667 N), "Accuracy: 1%", "Resolution: 0.1%". (WES M-71-10 Rpt. 1, printed none,
PDF 76) [checked]

F1-20. "little, if any, of the weight of retained soil was sensed by the vertical load-measuring device in the test
program reported herein, and the weight of this material was not considered in computing the various performance
parameters." (WES M-71-10 Rpt. 1, printed 15 and 16, PDF 23 and 24) [both]

### B.4 Facility and carriage

F1-21. The dynamometer "can accommodate loads from approximately 15 to slightly more than 200 lb" (66.7 N to
slightly more than 889.6 N) "and wheels ranging from 18 in. to 45 in. in diameter" (0.457 to 1.143 m). (WES M-71-10
Rpt. 1, printed 7, PDF 15) [both]

F1-22. "Vertical load, horizontal force (drawbar pull), torque, sinkage, carriage speed, and wheel speed were
continuously measured during testing by instrumentation on the dynamometer carriage (fig. 6)." (WES M-71-10 Rpt. 1,
printed 7 and 8, PDF 15 and 16) [both]

F1-23. The torque load cell (Baldwin-Lima-Hamilton) "has a maximum rated capacity of 200 lb" (889.6 N), and the two
vertical and two horizontal sensor bars, machined and gaged by WES, "have a maximum capacity of approximately 150 lb
each" (667 N), each with "a full Wheatstone bridge with two active arms". (WES M-71-10 Rpt. 1, printed 7 and 8,
PDF 15 and 16) [both]

F1-24. Appendix A lists the controlled elements and their measurements: "Vertical force on wheel" (load; vertical
motion of wheel, sinkage), "Horizontal wheel velocity" (velocity, acceleration, position, force (pull)) and "Angular
wheel velocity" (angular velocity, angular position, torque), plus measured "Vertical acceleration of wheel drive
frame" and "Horizontal acceleration of sinkage frame". (WES M-71-10 Rpt. 1, printed A1, PDF 72)
[one: claude; confirmed on page]

F1-25. The same tabulation lists "Wheel path" with "Side thrust", "Steering moment" and "Tilt moment", and also
"Soil conditions" and "Wheel type and conditions", under Control with no measurement, and does not say how they were
controlled. (WES M-71-10 Rpt. 1, printed A1, PDF 72) [page]

F1-26. "The WES single-wheel dynamometer system is housed in the mobility test facility shown in fig. A1." (WES
M-71-10 Rpt. 1, printed A1, PDF 72) [both]

F1-27. Fig. A1 describes the facility as "temperature and humidity controlled", with no setpoints. (WES M-71-10
Rpt. 1, printed none, PDF 73) [one: codex]

F1-28. Fig. A11 labels a "Programmer", "Motor Drive System", "d-c Motor", "Test Carriage" and "Soil Cars". (WES
M-71-10 Rpt. 1, printed none, PDF 83) [one: codex]

F1-29. Fig. 7 labels the support frame and carriage drive system, wheel drive system, drive chains, wheel, wheel
support structure, sinkage sensor, torque sensor, horizontal force-pull sensor, horizontal acceleration sensor,
wheel tachometer and vertical force (load) sensor. (WES M-71-10 Rpt. 1, printed none, PDF 33) [one: claude]

F1-30. Fig. A8 shows a 15.65-in. (0.3975 m) torque arm, Fig. A9 accelerometers "used to correct other measurements
(pull, torque) for inertia effects", Fig. A3 a "rotary position marker for determination of angular wheel
velocity" and Fig. A5 the "wheel tachometer". (WES M-71-10 Rpt. 1, printed none, PDF 75, 77, 80, 81) [one: codex]

F1-31. Recording: the primary system is an in-line digital computer (output on an IBM 35 teletypewriter), the
secondary a 36-channel light-beam oscillograph, and "only one test (test 28) of the group in this report was
analyzed from the oscillograph record." (WES M-71-10 Rpt. 1, printed 8, PDF 16) [both]

### B.5 What is held constant, and how slip is programmed

F1-32. As printed: "The test was started when the wheel was in the negative slip range, i.e. the translational speed
of the carriage was greater than that of the wheel. The carriage was decelerated at a programmed, uniform rate
(wheel speed was approximately constant) to cause the wheel to pass through the zero-torque point, the 0% slip
point, the self-propelled point, etc., as slip progressively increased to 100%." (WES M-71-10 Rpt. 1, printed 9,
PDF 17) [both]

F1-33. "The average translational speed of the wheel at zero percent slip was approximately 2.5 fps [0.762 m/s];
the angular velocity was held constant and it, too, was roughly 2.5 fps." (WES M-71-10 Rpt. 1, printed 8, PDF 16)
[both]

F1-34. "Constant-slip tests were conducted with the GM X wheel at 25% slip on soil condition LSS2 and at 50% slip on
LSS1 to evaluate the reliability of the programmed-slip techniques and the inertia correction system for the
horizontal force measurement (pull)", as test 011-6 (two passes, the second printed at 24 percent) and test 013-6
(one pass). (WES M-71-10 Rpt. 1, printed 13, PDF 21; Table 5, printed none, PDF 69) [both]

### B.6 Soil and bed preparation

F1-35. "The soil used in this study was crushed basalt purchased from the Basalt Rock Company, Napa, California",
"granular with angular to subangular grains, but it exhibits a small amount of cohesion when moist and/or
compacted." (WES M-71-10 Rpt. 1, printed 3, PDF 11) [both]

F1-36. Fig. 1 gives C_u = 33.00, d_50 = 0.11 mm, e_max = 1.116 and e_min = 0.360, the same values as Rpt. 2 Fig. 1.
(WES M-71-10 Rpt. 1, printed none, PDF 27) [one: codex]

F1-37. Air-dry beds (LSS1, LSS2, LSS3): "The test bins were filled, and the soil was plowed with a seed fork to a
depth of 12 in." (0.305 m), the loose condition "screeded level" without compaction and the denser ones "compacted
with a vibrator applied at the surface before screeding". (WES M-71-10 Rpt. 1, printed 3, PDF 11) [both]

F1-38. Wet bed (LSS4): water was added "to raise the moisture content to 1.4%", mixed in the bin, the process
repeated to "an average value of 1.8% (±0.1%)", the bin covered and lightly sprayed, and "The wet soil was processed
in place before each test." (WES M-71-10 Rpt. 1, printed 3, PDF 11) [both]

F1-39. Uniformity "was ensured by frequent determination of moisture content and density and by measurements with
the cone penetrometer." (WES M-71-10 Rpt. 1, printed 3, PDF 11) [both]

F1-40. G was measured with the WES mechanical cone penetrometer "at five points on the center line of a test section
prior to testing", plus penetrations 10 in. (0.254 m) left and right of the center line. (WES M-71-10 Rpt. 1,
printed 4 and 5, PDF 12 and 13) [both]

F1-41. The offset penetrations were made "except later in the program". (WES M-71-10 Rpt. 1, printed 4 and 5,
PDF 12 and 13) [one: codex]

F1-42. "In a three-pass test, data were also taken at four points along the center line upon the completion of the
first and third passes." (WES M-71-10 Rpt. 1, printed 5, PDF 13) [both]

F1-43. Density and moisture were determined gravimetrically with a "density box", dry density was also obtained
from G through gamma_d = 1.531 + 0.152 log G (w = 0.8 percent) and gamma_d = 1.420 + 0.176 log G (w = 1.8 percent),
with gamma_d in g/cm^3 and G in pci as printed, and the G-based values "are considered to be more representative".
(WES M-71-10 Rpt. 1, printed 5 and 7, PDF 13 and 15) [both]

F1-44. Table 1 ("Before-Traffic Data") prints these averages for LSS1, LSS2, LSS3 and LSS4: G 0.217, 0.597, 1.764
and 1.004 MN/m^3 (0.8, 2.2, 6.5 and 3.7 pci; from 75, 20, 20 and 15 tests); dry density from G 1518, 1582, 1655 and
1524 kg/m^3 (94.77, 98.76, 103.32, 95.14 pcf; 1.518, 1.582, 1.655, 1.524 g/cm^3); moisture 0.9, 0.9, 0.9 and 1.8
percent; relative density from G 31, 42, 52 and 32 percent. (WES M-71-10 Rpt. 1, Table 1, printed none, PDF 54 to 57)
[checked]

F1-45. Table 1 also prints, for LSS1 to LSS4, gravimetric dry density 1673, 1668, 1679 and 1438 kg/m^3 (1.673,
1.668, 1.679, 1.438 g/cm^3), gravimetric relative density 54, 54, 55 and 17 percent, phi_s 38.5, 39, 40 and 38.5 deg
(at sigma_n = 0.85 psi, 5.86 kPa), phi_pl 34.0, 35.0, 35.5 and 34.0 deg (at sigma_n = 1.06 psi, 7.31 kPa), and
c_tr as a dash for LSS1 and 0.05, 0.08, 0.11 psi (0.345, 0.552, 0.758 kPa) for LSS2 to LSS4. (WES M-71-10 Rpt. 1,
Table 1, printed none, PDF 54 to 57) [page]

F1-46. Para 17 prints a second set: "D_r, %" 29.0, 40.0, 51.0 and 32.0 for LSS1 to LSS4, with secant friction
angles phi_s of 38.5, 39.0, 40.0 and 38.6 deg at sigma_n = 0.85 psi (5.86 kPa) and 37.0, 37.5, 38.3 and 37.1 deg at
1.65 psi (11.38 kPa). (WES M-71-10 Rpt. 1, printed 6, PDF 14) [checked]

F1-47. Plate-shear angles phi_pl are 37.5, 38.5, 39.0 and 37.5 deg at sigma_n = 0.16 psi (1.10 kPa) and 34.0, 35.0,
35.5 and 34.0 deg at 1.06 psi (7.31 kPa), and trenching cohesion c_tr is "0.03, 0.05, 0.08, and 0.11 psi" (0.207,
0.345, 0.552, 0.758 kPa), all for LSS1 to LSS4. (WES M-71-10 Rpt. 1, printed 7, PDF 15) [both]

### B.7 Measured channels and definitions as printed

F1-48. Notation: "P Pull (drawbar pull), lb", "P/W Pull coefficient, dimensionless", "P_T/W Value of P/W when torque
= 0" and "P_x/W Value of P/W at a given percentage of wheel slip x". (WES M-71-10 Rpt. 1, printed ix and x, PDF 5
and 6) [both]

F1-49. Notation: "M Wheel torque, ft-lb", "M/Wr_e Torque coefficient, dimensionless" and "M_x/Wr_e Value of M/Wr_e
at a given percentage of wheel slip x (e.g. 20 or 50 percent)". (WES M-71-10 Rpt. 1, printed ix and x, PDF 5 and 6)
[both]

F1-50. Notation: "PN Power number Mω/Wv_a, dimensionless", "PN_sp Value of PN at self-propelled point (P/W = 0)",
"PN_15° Value of PN when P/W = 0.27 (corresponds to 15-deg slope)", "v_a Translational (carriage) speed, fps" and
"ω Angular velocity of the wheel, radians/sec". (WES M-71-10 Rpt. 1, printed ix and x, PDF 5 and 6) [both]

F1-51. The comparison data "were read at 20% and 50% slips", and the pull coefficient is taken as "roughly
equivalent to the tangent of the angle of the slope that a vehicle equipped with similar wheels can climb". (WES
M-71-10 Rpt. 1, printed 10, PDF 18) [both]

F1-52. The Table 5 footnote reads "*Slip at which P_T/W, PN_sp, and PN_15°, respectively, occurred.", and the text
calls P_T/W "The motion resistance". (WES M-71-10 Rpt. 1, Table 5, printed none, PDF 68; printed 15, PDF 23) [both]

F1-53. r_e is defined only by the Table 4 footnote, r_r is labeled "Rolling" with no formula or measurement
procedure, and no slip formula, nor the radius used to turn wheel rotation into a wheel speed, is printed. (WES
M-71-10 Rpt. 1, Table 4, printed none, PDF 67; printed 9, PDF 17) [both]

F1-54. Table 3, "Representative Data from Computer Recording System", prints columns P/W, M/R_eW, Slip %, η'* and
Power No. with the single footnote "* Efficiency = ratio of recoverable energy to total energy input", and no slip
formula. (WES M-71-10 Rpt. 1, Table 3, printed none, PDF 66) [one: codex; confirmed on page]

### B.8 Passes and gravity

F1-55. Table 5 lists passes 1 and 2 of each programmed-slip test, and its average lines combine both passes of all
tests of one wheel in one soil ("represents the average of the first and second passes of all tests with each of
the wheels"). (WES M-71-10 Rpt. 1, Table 5, printed none, PDF 68 to 71; printed 14, PDF 22) [both]

F1-56. No gravity value is printed; the tests ran in the WES mobility test facility, a laboratory, so Earth gravity
applies by the setting, not by a printed value. (WES M-71-10 Rpt. 1, printed A1, PDF 72) [both]

---

## C. Not printed by the reports: what a simulator user must still choose

"Not printed" means not found in the pages the two readers read nor in the pages I read. Claude read every Rpt. 2
body text page (PDF 5 to 66) and Rpt. 1 PDF 5 to 26 and 72; Codex also cited figure and table pages. It does not
cover pages nobody read, such as most Rpt. 2 figure pages.

Report 2:

N2-01. Bin width, total soil depth below the 30 cm processed layer, the floor, and the side and end boundaries are
not printed.

N2-02. The lengths of the sand approach and of the sand-to-LSS transitions are not printed, nor is a Phase II LSS
section length (only the Phase I "≈7 m; ≈22 ft", F2-63), nor where on the lane each characteristic point occurred.

N2-03. Wheel construction is not printed beyond "wire-mesh" and "50 percent chevron-tread cover": no mesh size, wire
diameter or material, rim and hub construction, chevron height, number, spacing or angle, or layout of the 50
percent coverage; Report 2 refers to Report 1.

N2-04. Wheel mass and inertia are not printed in the pages the readers read.

N2-05. The full load-deflection behavior is not printed: Table 4 gives section heights at five loads on a hard
surface only, with no lateral or torsional stiffness, no description of the hard surface, and no method for h', r_r
or contact area; the GM XIII width is a dash.

N2-06. Fender geometry, material, clearance, mounting and whether it touched soil or spoil are not printed (Fig. 3
shows it only in a photograph).

N2-07. Axle constraints are not printed in Report 2 (camber, toe, lateral freedom, whether the hub was free to move
vertically beyond "sinkage (hub movement)" being measured); Report 1 Appendix A lists wheel path, side thrust,
steering moment and tilt moment as "controlled" without saying how (F1-25).

N2-08. How the vertical load was applied is not printed in Report 2; Report 1 Fig. A4 shows a counterweighted frame
(F1-19), and Report 2 refers to Report 1 for the dynamometer description but does not say the mechanism was
unchanged.

N2-09. The slip formula and the radius that converts wheel rotation ω to the wheel speed v_w are not printed. Both
readers observed (not printed) that nearly every Table 7 and Table 8 line satisfies PN = (M/Wr_e)/(1 - s) at
s = 0.20 and 0.50 within about 0.01 to 0.02, which is what PN = Mω/(W v_a) gives if s = 1 - v_a/v_w and v_w = ω r_e;
that is an inference, not a definition.

N2-10. Per-pass slip histories are not printed: the starting (negative) slip, the final slip (90 or 100 percent),
the initial carriage speed, and when and where the carriage deceleration began; Tables 7 and 8 give one constant
speed and one acceleration per pass, and the per-test plots and print-outs went to MSFC (F2-67).

N2-11. Data reduction is not printed: how the towed, self-propelled, 20 and 50 percent values were taken from the
continuous CPS records (interpolation, smoothing, sampling rate, filtering); para 29's averaging of at least 20
points, one per 5 cm, applies to the RS and MPS constant-slip portions only (Claude's notes, printed 18, PDF 31).

N2-12. The sinkage zero datum is not printed.

N2-13. The bed state with depth is not printed: vibrator type, frequency, number of passes, duration and lift
thickness; target G per test; density profile (only G, surface moisture and a few gravimetric samples are given).

N2-14. Particle shape and mineralogy are not printed in Report 2 (Report 1 says crushed basalt, angular to
subangular, F1-35); contact parameters for a particle model must be calibrated, since only phi_s, phi_pl, c_tr,
e_max, e_min, gamma_s and the gradation curve are printed.

N2-15. Gravity: no value is printed; Earth gravity follows from the laboratory setting. Air-pore pressure, which
the report discusses (F2-79), must be modeled or neglected by choice.

N2-16. For two-pass tests, the lateral alignment of pass 2 with the pass-1 track, the time between passes, and
whether pass 2 ran exactly in the pass-1 rut are not printed (F2-80).

N2-17. Which printed value is right where the table and text disagree is not printed: the Table 8 and Table 7
accelerations outside the text's range (F2-39), the fender status of A71-102-6 and the 6 versus 7 count (F2-19), and
the 63 versus 61 lb for 271 N (F2-43).

N2-18. Sensor calibration, sampling rate and filtering are not printed; Report 2 gives only the 3 to 4 percent
estimated accuracy.

N2-19. What "No. of Tests" counts in Table 1 (penetrations, tests or samples) is not printed.

N2-20. How the reversed-chevron configuration was set up (wheel turned around on the axle, or drive direction
reversed) is not stated in either reader's notes; para 25 says only "tested with reversed chevron direction".

Report 1:

N1-01. Bin dimensions, soil depth below the 12 in. (0.305 m) processed layer, boundaries, test-section length and
any approach lanes are not printed.

N1-02. Wheel width is not printed (Table 4 has no width column; only the GM X tire print width of 6.85 in. is
given, F1-14).

N1-03. Mesh, wire, chevron geometry (height, number, spacing, angle), rim and hub details, and the GM XI tube and GM
XII belt materials beyond "9.00-14 inner tube" and "V-belts" are not printed.

N1-04. Wheel mass and inertia are not printed.

N1-05. Neither reader's notes on Report 1 mention a fender, on the pages they read; whether Report 1's tests used one is
not stated on those pages (a reviewer's qualification, Codex, 2026-11-27).

N1-06. The carriage deceleration rate, starting slip, carriage speed history and per-test wheel speed are not
printed; only "approximately 2.5 fps" (0.762 m/s) at zero slip (F1-33) and Fig. 10's 19.2 rpm for one test (F1-17)
are given.

N1-07. The slip formula and the radius used are not printed. Codex observed (not printed) that a Table 3 row is
consistent with slip = 100[1 - v_a/(ω r_e)] when its torque coefficient and power number are combined; I did not
check that row's digits. (My arithmetic) Fig. 10's 19.2 rpm (2.011 rad/s) times its r_e of 15.1 in. (0.3835 m) is
0.771 m/s (2.53 fps), and times the GM X r_r of 13.68 in. it is 0.699 m/s (2.29 fps); only the first matches the
printed "approximately 2.5 fps", which is suggestive, not a definition.

N1-08. How the constant-slip setpoints were held is not printed.

N1-09. How pass 2 relates to pass 1 (alignment, rut, time between passes) is not printed, nor whether the air-dry
beds were re-prepared between tests or passes (only LSS4 is "processed in place before each test").

N1-10. Vibrator settings, duration and passes for the denser air-dry beds and LSS4 are not printed.

N1-11. Data reduction (how the towed, self-propelled, 15 deg, 20 and 50 percent values were read from the records),
sampling and filtering, and the sinkage zero datum are not printed.

N1-12. Gravity value and the facility's temperature and humidity setpoints are not printed.

N1-13. How wheel path, side thrust, steering moment and tilt moment were "controlled" (F1-25) is not printed.

N1-14. How r_r and the tire print were measured, on what surface, and which r_e (Table 4's 15.13 in. or Fig. 10's
15.1 in. for the GM X) entered M/Wr_e for each wheel are not printed; Table 4 values exist only at 57 lb.

N1-15. Which relative density describes each bed is not settled by the report: Table 1 (31, 42, 52, 32 percent by G;
54, 54, 55, 17 percent gravimetric) and para 17 (29.0, 40.0, 51.0, 32.0 percent) both print values (F1-44 to
F1-46).

---

## D. Conflicts between the readers, and how they were settled on the page

C-01. Printed page of Rpt. 2 para 1 (PDF 14): Claude cites "printed 1" in one batch, Codex "no printed number".
The page carries no printed number; it is cited "printed none" here (F2-07).

C-02. Relative density of LSS1 to LSS4 in Rpt. 1: Claude gives 29.0, 40.0, 51.0, 32.0 percent, Codex 31, 42, 52,
32 percent. Both readings are correct and come from different places: para 17's table (printed 6, PDF 14) prints
29.0 to 32.0, Table 1's "Gradient G" averages (PDF 54 to 57) print 31 to 32 (F1-44, F1-46).

C-03. LSS4 secant friction angle in Rpt. 1: Claude gives 38.6 deg (para 17), Codex notes 38.5 in Table 1 against
38.6 in para 17. The pages confirm both printed values: Table 1 sheet 4 (PDF 57) prints 38.5, para 17 (PDF 14)
prints 38.6 (F1-45, F1-46).

C-04. Rpt. 1 Table 4 effective radius against its footnote: Claude flags the GM X (15.13 printed, 15.085 by the
formula) and the GM XI; Codex flags only the GM XI. On the page the GM X row prints d = 32.10, h = 7.330,
h' = 5.400 and r_e = 15.13 in.; the formula gives 15.085 in., so Claude's flag stands (F1-15).

C-05. Relation of pass 2 to pass 1 in the Rpt. 2 two-pass tests: Claude says the rut is "not stated in so many
words", Codex treats pass 2 as running on the bed left by pass 1. On the page (PDF 27) para 24 states only the fender
sequence; "its own ruts" appears only for passes 3 and 4 of the four-pass tests (para 25). Para 7 and para 9 (PDF
18) show the bed was processed before each test and penetrated after the first pass, with no re-preparation
described. Settled as F2-80 and F2-81: no re-preparation is described, and the rut is not stated for two-pass
tests.

C-06. Fig. 4a of Rpt. 2: Claude describes the lane sequence, Codex the separate wheel- and carriage-speed traces. The
page (PDF 24) shows both, and adds that the schematic carriage speed reaches zero at the end of the LSS lane, with no
scale (F2-40).

C-07. Scope of "screeding the sand and vibrating it twice" (Rpt. 2 para 8): Codex attributes it to the approach
bin; Claude quotes only the approach-bin sentence. On the page (PDF 18) the clause follows the description of the
Phase I tests with sand at both ends and does not say whether it also covers the Phase II approach bin (F2-62).

C-08. How the load was applied: Claude's Rpt. 2 notes list it as unknown ("dead weight or servo"); Codex's Rpt. 1
notes cite Fig. A4's "counterweighted frame". The Rpt. 1 page (PDF 76) confirms the caption and the pivoted,
counterweighted frame. Report 2 does not repeat it (F1-19, N2-08).

C-09. What drives what: Codex's Rpt. 2 notes infer that wheel and carriage speeds "could be controlled separately,
as shown by the separate 'Wheel Speed' and 'Carriage Speed' traces in Figure 4". The Rpt. 1 Appendix A table (PDF
72) states it directly: "Horizontal wheel velocity" and "Angular wheel velocity" are separate controlled elements
(F1-24). Report 2's own text and figures give no drive description beyond labels (F2-24).
