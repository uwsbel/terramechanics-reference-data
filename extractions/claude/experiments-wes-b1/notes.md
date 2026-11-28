# Batch experiments-wes-b1: Claude's blind reading, notes

Source: K.-J. Melzer, WES Technical Report M-71-10, Report 2, December 1971. Pages read from the 300 dpi images in
`packet/pages/`; the sideways tables were rotated and enlarged under `out/scratch/`. Citations use the printed page
label from `packet/page-labels.csv`; table and photo pages carry no printed number and are cited as "printed none".

Rows written in `experiments.csv`:

1. `wes2-wheel-t8`: Table 8, "Summary of Performance Parameters for Tests With the GM XV Wheel on LSS5" (PDF 93 to 95,
   3 sheets): 16 two-pass CPS tests, 32 pass rows and 18 Avg rows.
2. `wes2-wstat-t4`: Table 4, "Wheel Data" (PDF 82): 6 static rows, GM XIII at 253 N and GM XV at 178, 253, 271, 289
   and 377 N.

## Setup

### Facility and instrumentation

1. "Constant-slip and three types of programmed-slip tests were conducted with the U. S. Army Engineer Waterways
   Experiment Station single-wheel dynamometer system." The wheels "were laboratory tested in a lunar soil simulant".
   (WES M-71-10 Rpt. 2, printed xiii, PDF 13)
2. "The dynamometer system used in these tests (fig. 3) can accommodate loads from approximately 67 N (15 lb) to 900 N
   (200 lb), and wheels ranging from about 45 cm (18 in.) to 114 cm (45 in.) in diameter. The system is equipped with
   instrumentation for continuous measurements of wheel load, pull, torque, sinkage (hub movement), carriage speed, and
   wheel speed." A more detailed description is deferred to Report 1 (Green and Melzer, 1971b). (WES M-71-10 Rpt. 2,
   printed 8, PDF 21)
3. Recording: primary system an on-line digital computer; "Alternatively, the analog signals can be recorded on tape
   and digitized later. This alternative was used in phase II of the program. The estimated accuracy of the system is
   3 to 4 percent." Only primary-system results were used in the analysis. Sampling rate and filtering are not printed.
   (WES M-71-10 Rpt. 2, printed 8, PDF 21)
4. Fig. 3, "LRV wheel mounted in dynamometer system", a labeled photograph: fender, wheel support structure, wheel,
   vertical force (load) sensor, rotary position marker, horizontal force (pull) sensor, horizontal acceleration sensor,
   drive chains, wheel drive system, sinkage sensor, torque sensor mount, support frame (carriage drive system). No
   dimensions are given. (WES M-71-10 Rpt. 2, printed none, PDF 22)
5. Notation: v_a "Translational (carriage) speed, m/sec"; v_w "Translational (wheel) speed, m/sec"; W "Wheel load;
   weight, N"; z "Sinkage, cm"; omega "Rotational velocity of the wheel, radians/sec"; PN "Power number M omega/W v_a";
   M/Wr_e "Torque coefficient"; P_T/W "Value of P/W when torque = 0"; PN_sp "Value of PN at self-propelled point
   (P/W = 0)". (WES M-71-10 Rpt. 2, printed ix and x, PDF 9 and 10)
6. "Metric units (S.I.) are used in this report according to NASA and the Corps of Engineers regulations." (WES
   M-71-10 Rpt. 2, printed xi, PDF 11)

### Wheels

7. "Two nearly identical wire-mesh wheels were tested: the 82.2-cm (32.4-in.)-diam GM XIII during phase I, and the
   81.5-cm (32.1-in.)-diam GM XV during phase II. Both wheels had a 50 percent chevron-tread cover. The GM XIII was
   slightly more flexible than the GM XV under the same static loading conditions on a hard surface. Wheel data are
   given in table 4." (WES M-71-10 Rpt. 2, printed 10, PDF 23)
8. The GM XV "had basically the same overall dimensions as the GM XIII wheel, but was slightly stiffer". Footnote: the
   numbers give the number and sequence of the Boeing-GM wheels tested at the WES; "The GM XIII had been used in an
   earlier program, but was replaced by the GM XV during this program at the request of NASA." (WES M-71-10 Rpt. 2,
   printed 2, PDF 15)
9. Table 4, GM XV: unloaded width b 23.2 cm, unloaded diameter d 81.5 cm, unloaded section height h 18.6 cm at every
   load; loaded section height h' 15.0, 14.1, 13.8, 13.5, 13.0 cm and deflection h-h' 3.6, 4.5, 4.8, 5.1, 5.6 cm at
   178, 253, 271, 289, 377 N; effective radius r_e 38.9, 38.5, 38.4, 38.2, 37.9 cm; rolling radius r_r 35.8, 34.5,
   34.3, 34.1, 33.1 cm; contact pressure 5.58 kN/m2 at 253 N and 5.71 kN/m2 at 289 N. Footnotes: r_e = d/2 - (h-h')/2;
   delta = 2(h-h')/d x 100. GM XIII at 253 N: d 82.2, r_e 38.4, r_r 33.9, h 18.6, h' 13.3, h-h' 5.3 cm, delta 13.0 %,
   width a dash. (WES M-71-10 Rpt. 2, Table 4, printed none, PDF 82)
10. Fender: seven of the 37 phase II two-pass tests (one on LSS5) were run without the fender. "During the first passes
    of the other 30 tests, the right-front fender was attached to the wheel, and during the second passes, the
    right-rear fender was attached to the wheel, thus simulating the right-path performance of the LRV." (WES M-71-10
    Rpt. 2, printed 13 and 14, PDF 26 and 27). Table 8 footnote: "*Tests with fender." Only A71-068-6 is CPS without
    the asterisk. (Table 8, printed none, PDF 93). Text: "only one of the 16 tests on soil condition LSS5 was conducted
    without the fender" (printed 39, PDF 52).

### Soil and bed

11. "The LSS was the same material as that used in previous studies (Green and Melzer, 1971b)." LSS5 is a higher
    strength level "(medium dense to dense, with essentially higher cohesion)". (WES M-71-10 Rpt. 2, printed 3, PDF 16).
    The report calls it a "silt-to-fine-sand lunar soil simulant" (printed 27, PDF 40). Its origin and mineralogy are not
    printed in this report.
12. Fig. 1, LSS: C_u 33.00, d_50 0.11 mm, e_max 1.116, e_min 0.360, D' 2.10, gamma_s 2.85 (column printed "g/cm3";
    the notation calls gamma_s specific gravity); gradation curve plotted. (WES M-71-10 Rpt. 2, printed 4, PDF 17)
13. Preparation: "Both soil conditions, LSS4 and LSS5, were prepared with wet LSS at average moisture contents of 1.8
    percent (+/-0.2 percent) and 1.9 percent (+/-0.3 percent), respectively. The soil was thoroughly mixed in the test
    bins with water ... The moisture content was held constant by covering the test bins when not in use and
    occasionally spraying the surface slightly with water to compensate for evaporation. The soil was processed in place
    before each test by plowing it with a seed fork to a depth of 30 cm (12 in.) and applying compaction with a surface
    vibrator until the desired density was reached." Uniformity was checked by moisture, density and WES cone
    penetrometer measurements. (WES M-71-10 Rpt. 2, printed 3 and 5, PDF 16 and 18)
14. "A soil bin with air-dry, dense Yuma sand (moisture content = 0.5 percent) was used as an approach to the test bin
    of LSS." (WES M-71-10 Rpt. 2, printed 5, PDF 18). Fig. 4a shows the CPS test as sand, transition, LSS, transition,
    sand, with no lengths (printed 11, PDF 24).
15. Test section: in phase I "G was usually determined at three points along the center line of an LSS test section
    (length approx 7 m; approx 22 ft) prior to testing"; three more 25 cm (10 in.) to each side; three center-line
    penetrations after the first pass and after the last pass; "In phase II, the number of the above-mentioned
    penetrations was increased from three to five", except no after-first-pass penetrations in tests 71-094-6 to
    71-105-6. (WES M-71-10 Rpt. 2, printed 5 and 6, PDF 18 and 19). Bin width and soil depth are not printed.
16. Dry density and relative density of the test lanes were obtained from G through calibration relations (Fig. 2; LSS
    at 1.8 percent moisture, extended to 1.78 g/cm3 (111.0 lb/ft3)). (WES M-71-10 Rpt. 2, printed 6 and 7, PDF 19 and
    20)
17. Table 1, LSS5 before traffic: G (75) 7.27 max, 5.91 min, 6.39 avg MN/m3; dry density from G (75) 1.720, 1.696,
    1.706 g/cm3; gravimetric (7) 1.730, 1.608, 1.654 g/cm3; moisture soil bin (7) 2.3, 1.8, 2.0 %; surface (45) 2.2,
    1.6, 1.9 %; relative density from G (75) 61.0, 58.0, 59.0 %; gravimetric (7) 62.0, 46.0, 52.0 %; phi_s 41.5 deg
    (sigma_n = 5.8 kN/m2), phi_pl 36.0 deg (sigma_n = 7.32 kN/m2), c_tr 2.90 kN/m2. (WES M-71-10 Rpt. 2, Table 1,
    printed none, PDF 68). Friction angles come from vacuum triaxial and in situ plate shear tests of earlier studies;
    cohesion from trenching tests, "A few trenching tests were conducted for soil condition LSS5" (printed 6 and 8, PDF
    19 and 21). Text: average G for LSS5 6.39 MN/m3 (23.6 psi/in.), cohesion 2.9 kN/m2 (0.42 psi) (printed 50, PDF 63).
18. Table 2 lists, for each of the 16 LSS5 tests, G (max, min, avg) at pass 0, 0* (offset center line), 1 and 2,
    surface moisture, and occasional gravimetric dry density and moisture. A71-075-6 pass 0 avg G 4.26 is flagged
    "Outlier; not included in the soil mechanics evaluation." (WES M-71-10 Rpt. 2, Table 2, printed none, PDF 74, 75,
    78, 79)

### Test technique and program

19. CPS: "The test was started with the wheel in the negative slip range (fig. 4a), i.e. the translational speed of the
    carriage (v_a) was greater than that (v_w) of the wheel. The carriage was slowed at a programmed, uniform rate (wheel
    speed was approximately constant during the test) to cause the wheel to pass through the towed condition (torque
    M = 0), the zero percent slip condition (carriage speed = wheel speed), the self-propelled condition (pull P = 0),
    etc., as slip progressively increased up to 90 percent, and in some instances to 100 percent (carriage speed = 0)."
    (WES M-71-10 Rpt. 2, printed 10, PDF 23)
20. Phase II: the CPS technique was used in 44 tests; "Thirty-seven of these tests were conducted as two-pass tests
    (21 tests on LSS4, table 7; 16 tests on LSS5, table 8). The speed ranged from 0.44 m/sec (1.4 ft/sec) to 3.12
    m/sec (10.2 ft/sec), with wheel acceleration zero and carriage acceleration ranging from -0.06 m/sec2 (0.20
    ft/sec2) to -1.60 m/sec2 (5.25 ft/sec2). Wheel loads ranged from 178 N (40 lb) to 377 N (85 lb)". The nominal load
    changed from 253 N (57 lb) to 271 N (63 lb) and finally to 289 N (65 lb) because of LRV payload changes. Only the
    CPS technique was used in phase II. (WES M-71-10 Rpt. 2, printed 13 and 29, PDF 26 and 42)
21. Data taken from each test: towed condition (P_T; slip), self-propelled condition (PN_sp; slip), 20 and 50 percent
    slip (P/W; M/Wr_e; PN); "the wheel hub movement, which is a measure of the wheel sinkage into the soil, was
    recorded". (WES M-71-10 Rpt. 2, printed 15, PDF 28). Per-test relations are not presented: "Plots for each test
    have been furnished to MSFC ... complete copies of the computer print-outs of all tests were sent to MSFC on ...
    28 June 1971 (phase II)." (printed 14, PDF 27)
22. Table 8 per pass: v_w or v_a (Constant) 0.73 to 2.98 m/sec, Acceleration -0.05 to -1.91 m/sec2, Load 178, 271,
    289, 377 N, Type of Test CPS or CPS*. (WES M-71-10 Rpt. 2, Table 8, printed none, PDF 93 to 95)
23. LSS5 results were averaged regardless of speed, load and fender (Figs. 19 to 23). (WES M-71-10 Rpt. 2, printed 39
    and 45, PDF 52 and 58)

### Environment

24. Gravity is not printed. The report speaks of laboratory tests (printed xiii, PDF 13), suggests that the wheels
    "could be more efficient at higher speeds under lunar conditions (no air-pore pressure) than under terrestrial
    conditions on the same soil" (printed 27, PDF 40), and recommends tests with air-pore pressure measured or
    "scale-model tests ... under vacuum conditions" (printed 53, PDF 66).

### What a simulator user would still have to assume

1. Gravity (Earth gravity, by the laboratory setting; no value is printed).
2. The bin: width, total soil depth and floor below the 30 cm processed layer, side and end boundaries, the lengths of
   the sand approach and of the sand to LSS transitions in phase II (the approx 7 m test-section length is printed in a
   phase I paragraph).
3. The bed state with depth: the vibrator type, frequency, coverage and duration; whether density is uniform with
   depth (only the gradient G, surface moisture and a few gravimetric samples are printed).
4. The particles: shape, size distribution beyond the Fig. 1 curve, mineralogy; contact parameters for a particle model
   must be calibrated, since only phi_s, phi_pl, c_tr, e_max, e_min and gamma_s are printed. The possible air-pore
   pressure the report discusses (printed 27, PDF 40) would also have to be modeled or neglected.
5. The wheel: wire-mesh size and wire diameter, chevron geometry and spacing, rim and hub construction, mass, inertia,
   and the full load-deflection behavior (Table 4 gives section heights at five loads on a hard surface only; no
   lateral or torsional stiffness).
6. The fender: shape, clearance and whether it touched soil or spoil.
7. The rig: how the vertical load was applied (dead weight or servo), whether the hub was free to sink, the mass of the
   moving parts, the carriage control loop.
8. Slip: the slip formula and the radius that converts wheel rotation to v_w are not printed (only the end conditions:
   zero slip when carriage speed equals wheel speed, 100 percent when carriage speed is zero); the slip at the start and
   end of each pass, and where on the lane each characteristic point occurred.
9. Reduction: how the towed, self-propelled, 20 and 50 percent values were read from the continuous CPS records
   (smoothing or fitting), and the zero reference of the sinkage (hub movement).
10. Pass 2: its lateral alignment with the pass-1 track and the time between passes (Table 2 shows the lane was not
    re-prepared between passes, since G was measured after pass 1 on the same center line).
11. Table 4: the hard surface, how h' and r_r were measured, and how the contact pressure and its area were obtained.

## Choices a comparer should know about

1. `mcc_relevant` is `yes` for Table 8 because the report says the bin soil was reprocessed in place before each test
   and each test runs two passes over one lane with G measured after each pass; `no` for Table 4 (hard surface).
2. `gp_printed_g` is left empty: the report's soil strength index is the cone penetration resistance gradient G in
   MN/m3; its value is given in `notes` (the text also prints the LSS5 average as 23.6 psi/in., printed 50, PDF 63).
3. `dr_printed` gives both relative densities printed in Table 1 for LSS5, the one from G and the gravimetric one.
4. The fender count (15 CPS*, 1 CPS) and the per-load test counts are read from the Type of Test and Load columns.
5. Evidence lists table ids and text pages only; the figures that show the same tests are named in `measured_channels`.
