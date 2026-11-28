# Batch experiments-wes-b3: WES M-71-10 Report 2, Tables 5 and 6 (Claude's blind reading)

Rows written to `out/experiments.csv`: `wes2-wheel-t5` (Table 5, PDF 83 to 86) and `wes2-wheel-t6` (Table 6,
PDF 87 and 88). Working transcriptions are in `out/scratch/reading-log.md`; rotated and cropped page images are in
`out/scratch/`. Pages 69 to 72 (Table 2 sheets 1 to 4) and 80, 81 (Table 3) were read; Table 2 sheets 5 to 11 hold the
phase II tests and were not read.

## Setup

Each fact as printed, with its location. SI values in brackets are conversions made here; the report prints metric
units (cm, N, m/sec, g/cm3, kN/m2, MN/m3) with British units in parentheses.

### Program and test count

1. "During phase I, 20 two-pass, single-wheel tests were conducted with a 50 percent chevron-covered wheel (GM XIII*)
   without a fender" (WES M-71-10 Rpt. 2, printed none, PDF 14, continued on printed 2, PDF 15). Table 5 prints 20 A71
   tests, but only pass 1 for A71-003-6, -006-6 and -007-6 (PDF 83, 84); Table 2 prints after-pass-2 G for all three
   (PDF 69, 70).
2. Three techniques: CPS in five tests, RS in seven, MPS in eight (WES M-71-10 Rpt. 2, printed 10, 12, PDF 23, 25).
   Table 5 agrees: CPS -001, -002, -003, -004, -012; RS -005 to -011; MPS -013 to -020.
3. Table 5 also reprints "the average data from three CPS tests conducted in an earlier program (Green and Melzer,
   1971b) on LSS4 at wheel speeds of 0.75 m/sec (2.5 ft/sec)" (WES M-71-10 Rpt. 2, printed 12, PDF 25); footnote *
   of Table 5: "values for pass 1 and pass 2 are averages from these three tests" (PDF 83). Report 2 prints no soil
   data for these A70 tests (Table 2 begins with A71-001-6, PDF 69).
4. "A small amount of data was collected during tests in a dune sand that exhibited a slightly higher strength than
   LSS4" (WES M-71-10 Rpt. 2, printed 2, PDF 15).

### Wheel

5. GM XIII: "82.2-cm (32.4-in.)-diam", wire-mesh, "50 percent chevron-tread cover"; "slightly more flexible than the
   GM XV under the same static loading conditions on a hard surface" (WES M-71-10 Rpt. 2, printed 10, PDF 23). The
   basic wheels are "81-cm (32-in.)-diam wire-mesh wheels, which were fabricated by General Motors Corporation"
   (printed none, PDF 14). Tested "without a fender" (printed 2, PDF 15). Neither table carries a fender code. The
   Fig. 3 photograph of the dynamometer (PDF 22) shows a fender, but its caption does not say which wheel or test.
6. Table 4, GM XIII at 253 N (WES M-71-10 Rpt. 2, printed none, PDF 82): unloaded width b printed as a dash;
   unloaded diameter d 82.2 cm [0.822 m]; effective radius r_e 38.4 cm [0.384 m]; rolling radius r_r 33.9 cm
   [0.339 m]; unloaded section height h 18.6 cm [0.186 m]; loaded h' 13.3 cm [0.133 m]; deflection h-h' 5.3 cm
   [0.053 m], delta 13.0 %; contact pressure a dash. Footnotes: r_e = d/2 - (h-h')/2; delta = 2(h-h')/d x 100.
   Check: 41.1 - 2.65 = 38.45 cm (printed 38.4); 2 x 5.3 / 82.2 x 100 = 12.9 % (printed 13.0).

### Load

7. "Wheel load was constant (253 N; 57 lb) in all tests during phase I" (WES M-71-10 Rpt. 2, printed 12, PDF 25).
   Table 5 caption "Wheel Load = 253N" (PDF 83); Table 6 caption "Wheel Load = 253 N" (PDF 87). Neither table has a
   load column.

### Facility

8. "U. S. Army Engineer Waterways Experiment Station single-wheel dynamometer system" (WES M-71-10 Rpt. 2, printed
   xiii, PDF 13). It "can accommodate loads from approximately 67 N (15 lb) to 900 N (200 lb), and wheels ranging
   from about 45 cm (18 in.) to 114 cm (45 in.) in diameter" with "continuous measurements of wheel load, pull,
   torque, sinkage (hub movement), carriage speed, and wheel speed"; more detail is deferred to Report 1 (printed 8,
   PDF 21).
9. Fig. 3 "LRV wheel mounted in dynamometer system" (printed none, PDF 22) labels: fender, wheel support structure,
   wheel, vertical force (load) sensor, rotary position marker, drive chains, horizontal acceleration sensor,
   horizontal force (pull) sensor, wheel drive system, sinkage sensor, torque sensor mount, support frame (carriage
   drive system).
10. Recording: on-line digital computer, estimated accuracy 3 to 4 percent; a 36-channel oscillograph was secondary
    and not used in the analysis (WES M-71-10 Rpt. 2, printed 8, PDF 21).

### LSS bed (Table 5)

11. "The LSS was the same material as that used in previous studies (Green and Melzer, 1971b)" (WES M-71-10 Rpt. 2,
    printed 3, PDF 16). Fig. 1 tabulation for LSS: C_u 33.00, d50 0.11 mm [1.1e-4 m], e_max 1.116, e_min 0.360,
    D' 2.10, gamma_s 2.85 (specific gravity) (printed 4, PDF 17).
12. Preparation: "prepared with wet LSS at average moisture contents of 1.8 percent (+/-0.2 percent)" for LSS4; "The
    soil was thoroughly mixed in the test bins with water"; bins covered when not in use and the surface occasionally
    sprayed (printed 3, PDF 16); "processed in place before each test by plowing it with a seed fork to a depth of
    30 cm (12 in.) and applying compaction with a surface vibrator until the desired density was reached" (printed 5,
    PDF 18).
13. Bed length: G "was usually determined at three points along the center line of an LSS test section (length
    about 7 m; about 22 ft)" (printed with approximately signs), plus three penetrations 25 cm (10 in.) left and right
    of the center line, and three center-line penetrations after the first pass and after the last pass (WES M-71-10
    Rpt. 2, printed 5, PDF 18). Bin width and soil depth are not printed.
14. Table 1, LSS4 before traffic (WES M-71-10 Rpt. 2, printed none, PDF 68): G 0.72 to 1.34, avg 1.01 MN/m3 [1.01e6
    N/m3] (200); dry density from G 1.481 to 1.545, avg 1.516 g/cm3 [1516 kg/m3]; gravimetric 1.521 to 1.608, avg
    1.561 g/cm3 [1561 kg/m3] (10); moisture soil bin 1.7 to 2.1, avg 1.9 %, surface 1.6 to 2.1, avg 1.8 %; relative
    density from G 25.0 to 36.0, avg 31.0 %, gravimetric 32.0 to 45.0, avg 38.0 %; phi_s 38.5 deg (sigma_n 5.8 kN/m2
    [5800 Pa]); phi_pl 34.0 deg (sigma_n 7.32 kN/m2 [7320 Pa]); c_tr 0.76 kN/m2 [760 Pa]. Table 1 does not separate
    the phase I (GM XIII) beds from the phase II (GM XV) beds on LSS4.
15. Table 2 per test (PDF 69 to 72): G max, min, avg before traffic (pass 0), on an offset center line (0*), and after
    passes 1 and 2; surface moisture; gravimetric dry density and moisture for A71-002-6 (1.525 and 1.602 g/cm3),
    -012-6 (1.553 and 1.605) and -020-6 (1.608 and 1.608). Before-traffic G avg per test 0.82 (-009-6) to 1.19
    (-014-6) MN/m3.
16. Dry density and relative density were read from G through calibration relations (Fig. 2, printed 7, PDF 20,
    "from mold tests"); the 1.8 percent relation "was extended to 1.78 g/cm3" (printed 6, PDF 19). Phi from vacuum
    triaxial and in situ plate shear tests "from results of the earlier studies"; c_tr from trenching tests
    (printed 6 and 8, PDF 19 and 21).
17. Average G of LSS4 is printed as 0.22 MN/m3 (0.8 psi/in.) in the printed 50 footnote (PDF 63), 1.0 MN/m3 in the
    printed 23 tabulation (PDF 36) and 1.01 MN/m3 in Table 1 (PDF 68).

### Yuma sand bed (Table 6)

18. "a fine sand from the desert near Yuma, Arizona" (WES M-71-10 Rpt. 2, printed 3, PDF 16). Fig. 1 tabulation for
    Yuma sand: C_u 1.5, d50 0.12 mm [1.2e-4 m], e_max 0.919, e_min 0.608, D' 0.51, gamma_s 2.67 (printed 4, PDF 17).
19. "A soil bin with air-dry, dense Yuma sand (moisture content = 0.5 percent) was used as an approach to the test
    bin of LSS. During certain tests in phase I of this program, a third soil bin containing Yuma sand was placed at
    the other end of the LSS4 bin." "by screeding the sand and vibrating it twice with a surface vibrator, it was
    possible to attain a sand strength level (in terms of penetration resistance) that came close to that of LSS4"
    (WES M-71-10 Rpt. 2, printed 5, PDF 18).
20. "Yuma sand was placed about 3.0 m (10 ft) before and after the LSS lane"; four penetrations in the sand before
    traffic, after the first pass and after traffic (WES M-71-10 Rpt. 2, printed 6, PDF 19). Table 3 (PDF 80, 81)
    gives two G readings per constant-slip portion, before traffic and after passes 1 and 2, for A71-005 to A71-020.
21. Table 1, Yuma sand before traffic (PDF 68): G 0.99 to 1.72, avg 1.30 MN/m3 (64); dry density from G 1.516 to
    1.564, avg 1.542 g/cm3 [1542 kg/m3]; relative density from G 51.0 to 68.0, avg 60.0 %; gravimetric density and
    moisture are dashes; phi_s 39.2 deg; phi_pl 32.0 deg; c_tr printed with an approximately sign, 0.0 kN/m2.
22. Fig. 10a caption: "GM XIII wheel; approximately 253-N (57-lb) load; Yuma sand, G approximately 1.3 MN/m3
    (4.8 psi/in.)" (printed 24, PDF 37).

### Test techniques, speeds and data reduction

23. CPS: "started with the wheel in the negative slip range (fig. 4a), i.e. the translational speed of the carriage
    (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a programmed, uniform rate (wheel
    speed was approximately constant during the test)" through the towed (M = 0), zero slip (carriage speed = wheel
    speed) and self-propelled (P = 0) conditions, up to 90 percent slip and in some instances 100 percent (carriage
    speed = 0). Wheel speeds 1.5 m/sec (4.9 ft/sec) to 3.0 m/sec (9.9 ft/sec); wheel acceleration zero; carriage
    acceleration -0.07 m/sec2 to -1.14 m/sec2 (WES M-71-10 Rpt. 2, printed 10 and 12, PDF 23 and 25). Footnote: "The
    test lane was relatively short, especially for the tests at high speeds, which resulted in the relatively large
    range of deceleration" (printed 12, PDF 25).
24. RS: started in the sand lane at constant wheel and carriage speed (first constant-slip portion); after the wheel
    had traveled 1 m (3.3 ft) or more on the LSS the wheel speed was increased ("ramped slip", slip increase about 7
    to 9 percent); then constant wheel speed on LSS and then sand (second constant-slip portion). Slip -17 to +15
    percent; carriage speed constant per test, 1.50 to 3.45 m/sec; wheel speed 1.56 to 3.14 m/sec; accelerations
    0.19 to 0.36 m/sec2, the largest the speed control system could record (WES M-71-10 Rpt. 2, printed 12, PDF 25).
25. MPS: started at constant slip in the sand lane, held until the wheel had traveled 1 m (3.3 ft) or more on the LSS;
    then the wheel speed was increased at constant carriage speed (absolute slip increase 20 to 88 percent); then
    constant wheel speed on LSS and then sand. "Because of the restricted length of the LSS lane, constant-slip data on
    LSS could be recorded for only the first constant-slip portion of three tests and for the second constant-slip
    portion of two tests (table 5)." Slip -24 to +69 percent; carriage speed 0.89 to 3.14 m/sec; wheel speed 0.76 to
    3.14 m/sec; accelerations 0.25 to 0.78 m/sec2 (WES M-71-10 Rpt. 2, printed 12 and 13, PDF 25 and 26). Table 5
    daggers agree: first-portion LSS values for -013-6, -014-6, -019-6; second-portion for -013-6 and -019-6.
26. Fig. 4 "Speed-time relations for different test techniques" (printed 11, PDF 24) shows the three programs over
    the zones sand, transition, LSS, transition, sand, without numbers.
27. Reduction for RS and MPS: averages for both constant-slip portions "calculated from at least 20 data points, one
    for each 5-cm (2-in.) length of test lane. Signals collected within the transition zones from sand to LSS (figs. 4b
    and 4c) were not included"; when a portion was missing, values at the lowest and highest slips were recorded;
    towed, self-propelled, 20 and 50 percent values were included whenever the wheel passed them (WES M-71-10 Rpt. 2,
    printed 18, PDF 31).
28. Parameters: towed (P_T/W; slip), self-propelled (PN_sp; slip), 20 and 50 percent slip (P/W, M/Wr_e, PN); "the
    wheel hub movement, which is a measure of the wheel sinkage into the soil, was recorded" (printed 15, PDF 28).
    PN = M omega / W v_a; P_T/W is P/W when torque = 0; v_a translational (carriage) speed; v_w translational (wheel)
    speed (printed ix and x, PDF 9 and 10).
29. Table 5 printed ranges: v_w or v_a 0.74 to 3.45 m/sec; acceleration -1.14 to +0.79 m/sec2. Table 6: 0.89 to
    3.45 m/sec, no acceleration column (PDF 83 to 88).

### Not printed (what a simulator user would have to assume)

30. Slip definition: no formula is printed. Printed 10 (PDF 23) fixes only zero slip at carriage speed = wheel speed,
    negative slip for v_a greater than v_w, and 100 percent at carriage speed = 0. How v_w was obtained from the wheel
    rotation (which radius: r_e 38.4 cm, r_r 33.9 cm, or another) is not printed.
31. Which of v_w or v_a each speed in Tables 5 and 6 is; the text says the wheel speed was held constant in CPS and
    the carriage speed in RS and MPS.
32. The full speed and slip program of each pass: start and end slip, the time or distance of each ramp, the CPS
    deceleration program beyond the single acceleration value, and where along the lane each portion began.
33. Wheel construction: wire-mesh and chevron-tread geometry, hub, rim, wheel width (a dash in Table 4), mass and
    rotational inertia, and the stiffness beyond the one static deflection at 253 N.
34. How the 253 N load was applied and held, whether the hub was free to move vertically, the mass of the parts that
    moved with the wheel, and the carriage dynamics (Report 2 defers to Report 1).
35. Bed geometry: LSS bin width and soil depth, the lengths of the transition zones, the sand bin widths and depths,
    the far sand bin's moisture and its preparation between tests; only the about 7 m LSS test section and the about
    3.0 m of sand before and after it are printed.
36. Bed preparation effort: the vibrator, its passes and time ("until the desired density was reached"); for the sand,
    "screeding" and two vibrator passes, without saying whether this was repeated before each test.
37. Pass 2: whether it followed the pass-1 track exactly, in the same direction, and how long after pass 1; the report
    prints G after each pass, which implies one lane, but not the alignment.
38. Soil state of the A70 tests reprinted in Table 5: Report 2 prints none; they are in Report 1.
39. Gravity: not printed (laboratory tests; a virtual experiment would have to assume Earth gravity, which the report
    does not state).
40. Soil constitutive data beyond the indices: Tables 1 to 3 print cone gradient G, density, relative density,
    moisture, phi_s, phi_pl and c_tr; no pressure-sinkage or shear-displacement parameters, Young's modulus or Poisson
    ratio appear in the pages read for this batch.
