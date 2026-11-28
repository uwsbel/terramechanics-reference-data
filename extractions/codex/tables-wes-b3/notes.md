# WES M-71-10 Report 1, Tables 5 and 4

## Table 5 headings and footnote

The caption on sheet 1 is “Table 5” and “Wheel Performance Data.” Sheets 2 and 3 read “Table 5 (Continued).” Sheet 4 reads “Table 5 (Concluded).” Each sheet has a footer of the form “(1 of 4 Sheets)” through “(4 of 4 Sheets).” Sheet 1 also prints “(Continued)” above the bottom rule. The four sheets have no printed page numbers. [PDF 68](../packet/pages/p0068.png), [PDF 69](../packet/pages/p0069.png), [PDF 70](../packet/pages/p0070.png), [PDF 71](../packet/pages/p0071.png)

| CSV column | Printed heading, left to right |
|---|---|
| `test_no` | Test No. |
| `pass_no` | Pass No. |
| `soil` | Soil Condition |
| `tow_PT_W` | P<sub>T</sub>/W |
| `tow_slip_pct` | Slip\* / % |
| `sp_PN` | PN<sub>sp</sub> |
| `sp_slip_pct` | Slip\* / % |
| `pn15_PN` | PN<sub>15°</sub> |
| `pn15_slip_pct` | Slip\* / % |
| `s20_P_W` | P<sub>20%</sub>/W |
| `s20_M_Wre` | M<sub>20</sub> over Wr<sub>e</sub> |
| `s20_PN` | PN<sub>20%</sub> |
| `s50_P_W` | P<sub>50%</sub>/W |
| `s50_M_Wre` | M<sub>50</sub> over Wr<sub>e</sub> |
| `s50_PN` | PN<sub>50%</sub> |

Sheet 1 puts the percent signs on separate lines below “Slip\*.” Sheets 2 through 4 repeat “Slip” and “%” without the asterisks. Sheet 1 footnote reads “\*Slip at which P<sub>T</sub>/W, PN<sub>sp</sub>, and PN<sub>15°</sub>, respectively, occurred.” [PDF 68](../packet/pages/p0068.png)

The nine centered wheel headings are underlined. Soil subscripts are flattened in the CSV, for example LSS<sub>1</sub> becomes `LSS1`. The test number forms in this table are shortened on the page, for example `018-6`. Where “-- No Go --” spans the 15° PN and slip columns, its text is stored in `pn15_PN`. The three “Constant Slip Average” lines span the measurement columns and their text is in `note`. Parentheses after an underscore in those strings enclose a printed subscript. The first constant-slip line prints a degree sign in PN<sub>25°</sub>, while the following lines print PN<sub>24</sub> and PN<sub>50</sub>. Their torque denominators read Wr.

## Table 4 headings and footnote

The caption is “Table 4” and “Wheel Data.” The sheet has no printed page number. [PDF 67](../packet/pages/p0067.png)

| CSV column | Printed heading, left to right |
|---|---|
| `tire_code` | Tire Code No. |
| `print_length_in` | Tire Print / Length / in. |
| `print_width_in` | Tire Print / Width / in. |
| `contact_area_in2` | Contact Area / in.² |
| `rr_in` | Radius, in. / Rolling / r<sub>r</sub> |
| `re_in` | Radius, in. / Effective / r<sub>e</sub>\* |
| `h_in` | Section Height / Unloaded / h, in. |
| `h_loaded_in` | Section Height / Loaded / h', in. |
| `d_in` | Carcass Diameter / d, in. |
| `load_lb` | Load / lb |
| `contact_pressure_psi` | Contact Pressure / psi |
| `deflection_in` | Deflection / Computed / in. |
| `deflection_pct` | Deflection / % |

The footnote reads “\*r<sub>e</sub> = d/2 - (h-h')/2” with stacked fractions. Slash separators between words and units in the headings indicate line breaks or heading levels. Both tables' column orders match the requested schemas. [PDF 67](../packet/pages/p0067.png)

## Table 5 tests and averages

Table 5 has 24 distinct test numbers and 47 pass lines. There are 22 programmed-slip tests and two constant-slip tests. The four sheets contain 17, 19, 19 and 11 body lines respectively, including 10 `Avg` lines and nine wheel headings.

| Wheel | Soil in Table 5 | Test numbers | Pass lines | Printed average line |
|---|---|---|---|---|
| GM IX | LSS1 | 018-6, 019-6 (2) | 1-02 through 1-05 | 1-06 |
| GM X | LSS1 | 003-6, 006-6, 008-6 (3) | 1-08 through 1-13 | 1-14 |
| GM X | LSS2 | 005-6, 010-6, 012-6 (3), programmed slip | 1-15 through 1-17 and 2-02 through 2-04 | 2-05 |
| GM X | LSS3 | 004-6, 007-6, 009-6 (3) | 2-06 through 2-11 | 2-12 |
| GM X | LSS2 | 011-6 (1), constant slip | 2-13 and 2-14 | Each line carries its own “Constant Slip Average.” |
| GM X | LSS1 | 013-6 (1), constant slip | 2-15 | The line carries its own “Constant Slip Average.” |
| GM XI | LSS1 | 014-6 (1) | 2-17 and 2-18 | 2-19 |
| GM XI | LSS3 | 015-6 (1) | 3-02 and 3-03 | 3-04 |
| GM XII | LSS1 | 016-6, 017-6 (2) | 3-06 through 3-09 | 3-10 |
| GM XIII | LSS1 | 020-6, 021-6 (2) | 3-12 through 3-15 | 3-16 |
| GM XIII | LSS4 | 026-6, 027-6, 028-6 (3) | 3-17 through 3-19 and 4-02 through 4-04 | 4-05 |
| GM XIV | LSS1 | 024-6, 025-6 (2) | 4-07 through 4-10 | 4-11 |

The `Avg` assignments follow the printed layout. The LSS2 and LSS4 groups split at sheet breaks after pass 1, and their averages follow pass 2. Printed p. 14 says the LSS1 summary “represents the average of the first and second passes of all tests with each of the wheels.” [Printed p. 14, PDF 22](../packet/pages/p0022.png)

## Setup

### Wheels

The summary identifies “Six versions of the Boeing-GM wire-mesh wheel.” The foreword says the wheels were “furnished by the A. C. Electronics Division of General Motors Corporation” in cooperation with Boeing and MSFC and “modified by the WES.” Paragraph 24 says “Six 32-in.-diam metal-elastic wheels were tested,” followed by the surface table below. Table 4 gives the measured carcass diameters and rolling and effective radii for all six, with 57 lb in every load cell. The tire print dimensions, contact area and pressure are given for GM X. The report does not give the wire alloy, wire gauge or mesh opening for the six wheels. [Printed p. xiii, PDF 8](../packet/pages/p0008.png), [printed p. v, PDF 3](../packet/pages/p0003.png), [printed p. 9, PDF 17](../packet/pages/p0017.png), [Table 4, unnumbered, PDF 67](../packet/pages/p0067.png)

| Name | “Surface” in the paragraph 24 table | Carcass diameter, in., from Table 4 |
|---|---|---:|
| GM IX | “75% chevron-tread cover\*” | 31.74 |
| GM X | “50% chevron-tread cover\*” | 32.10 |
| GM XI | “GM IX covered with inner tube\*” | 30.43 |
| GM XII | “GM XI with rubber grousers added\*” | 31.32 |
| GM XIII | “50% chevron-tread cover\*” | 32.35 |
| GM XIV | “Open mesh (GM X with chevron-tread removed)” | 31.90 |

The paragraph 24 footnote reads “\* Over the portion of the wheel normally in contact with the ground.” The summary calls the tread “a metal chevron tread,” and Fig. 8 shows the GM IX and X tread patterns. Paragraph 25 says “The GM X and GM XIII were essentially alike.” It gives a “9.00-14 inner tube” for GM XI, and paragraph 37 says it “was split and stretched over the GM IX wheel's wire-mesh framework.” GM XII used grousers glued to the GM XI rubber. Paragraph 25 specifies “V-belts, approximately 3/4 in. high and 3/4 in. wide at the base, mounted perpendicular to the direction of travel.” [Printed p. 9, PDF 17](../packet/pages/p0017.png), [printed p. xiii, PDF 8](../packet/pages/p0008.png), [Fig. 8, unnumbered, PDF 34](../packet/pages/p0034.png), [printed pp. 13 and 14, PDF 21](../packet/pages/p0021.png), [PDF 22](../packet/pages/p0022.png)

### Facility, carriage and instruments

- Appendix A says “The WES single-wheel dynamometer system is housed in the mobility test facility shown in fig. A1.” The figure says “temperature and humidity controlled.” Fig. 9 shows the wheel in the “soil bin,” and Figs. 7 and A2 label the support frame, carriage and wheel drive systems, and drive chains. Fig. A4 identifies the “counterweighted frame” as the means of maintaining constant load. Fig. A11 shows “Programmer,” “Motor Drive System,” “d-c Motor,” “Test Carriage” and “Soil Cars.” The report does not give the dimensions of the test bin or the temperature and humidity setpoints. [Printed p. A1, PDF 72](../packet/pages/p0072.png), [Figs. A1 and A2, unnumbered, PDF 73](../packet/pages/p0073.png), [PDF 74](../packet/pages/p0074.png), [Fig. 7, unnumbered, PDF 33](../packet/pages/p0033.png), [Fig. 9, unnumbered, PDF 35](../packet/pages/p0035.png), [Fig. A4, unnumbered, PDF 76](../packet/pages/p0076.png), [Fig. A11, unnumbered, PDF 83](../packet/pages/p0083.png)
- The apparatus can “accommodate loads from approximately 15 to slightly more than 200 lb,” with “wheels ranging from 18 in. to 45 in. in diameter.” The report says “Vertical load, horizontal force (drawbar pull), torque, sinkage, carriage speed, and wheel speed were continuously measured during testing by instrumentation on the dynamometer carriage.” It identifies a 200-lb Baldwin-Lima-Hamilton torque load cell, two vertical and two horizontal sensor bars of approximately 150 lb maximum each, and “a full Wheatstone bridge with two active arms” per bar. Fig. A8 shows the 15.65-in. torque arm. Fig. A9 identifies accelerometers “used to correct other measurements (pull, torque) for inertia effects.” Fig. A3 shows a “rotary position marker for determination of angular wheel velocity,” and Fig. A5 names the “wheel tachometer.” [Printed pp. 7 and 8, PDF 15](../packet/pages/p0015.png), [PDF 16](../packet/pages/p0016.png), [Figs. A3 and A5, unnumbered, PDF 75](../packet/pages/p0075.png), [PDF 77](../packet/pages/p0077.png), [Figs. A8 and A9, unnumbered, PDF 80](../packet/pages/p0080.png), [PDF 81](../packet/pages/p0081.png)
- The “primary data recording system is an in-line digital computer.” Paragraph 22 describes raw analog input, conversion and storage on magnetic tape in off-line operation, and an IBM 35 teletypewriter. The secondary recorder is a “36-channel direct-writing light-beam oscillograph,” and “only one test (test 28) of the group in this report was analyzed from the oscillograph record.” [Printed p. 8, PDF 16](../packet/pages/p0016.png)

### Soil preparation and characterization

- The simulant was “crushed basalt purchased from the Basalt Rock Company, Napa, California” with “angular to subangular grains” and a small amount of cohesion when moist or compacted. Fig. 1 gives C<sub>u</sub> = 33.00, d<sub>50</sub> = 0.11 mm, e<sub>max</sub> = 1.116 and e<sub>min</sub> = 0.360. [Printed p. 3, PDF 11](../packet/pages/p0011.png), [Fig. 1, unnumbered, PDF 27](../packet/pages/p0027.png)
- For “the air-dry basalt (LSS<sub>1</sub>, LSS<sub>2</sub>, and LSS<sub>3</sub>),” “the soil was plowed with a seed fork to a depth of 12 in.” The loose bed was “screeded level” without compaction. For the denser conditions “the soil was compacted with a vibrator applied at the surface before screeding.” The report does not give the duration or settings of the vibrator. [Printed p. 3, PDF 11](../packet/pages/p0011.png)
- For “the wet basalt (LSS<sub>4</sub>),” water first raised the moisture content “to 1.4%.” It was mixed in the test bin, then mixed again with added water to “an average value of 1.8% (±0.1%).” The section was covered between tests and lightly sprayed to compensate for evaporation. “The wet soil was processed in place before each test.” Moisture content, density and cone-penetrometer measurements were taken frequently to check uniformity. [Printed p. 3, PDF 11](../packet/pages/p0011.png)
- “Density and moisture content were determined gravimetrically by means of a ‘density box.’” The report says density was usually measured twice before and once after each test. The “standard WES mechanical cone penetrometer” measured “the penetration resistance gradient G,” usually at five points on the center line before the wheel test. Two offset penetrations, 10 in. left and right, were made except later in the program. In three-pass tests, four center-line points were also measured after passes 1 and 3. The report gives calibrated dry-density regressions as “γ<sub>d</sub> = 1.531 + 0.152 log G” at 0.8% moisture and “γ<sub>d</sub> = 1.420 + 0.176 log G” at 1.8%, with γ<sub>d</sub> in g/cm³ and G in pci. Paragraph 20 calls the G-based estimates “more representative of the actual soil conditions used in these tests.” [Printed pp. 4 and 5, PDF 12](../packet/pages/p0012.png), [PDF 13](../packet/pages/p0013.png), [printed p. 7, PDF 15](../packet/pages/p0015.png)
- Shear characterization used “vacuum triaxial tests” at 0.5 and 1.0 psi confining pressure and “in situ plate shear tests” at 0.16, 0.51, 0.75 and 1.06 psi normal pressure. In “trenching tests,” a vertical wall was excavated, its failure height measured, and cohesion evaluated by slope stability analysis. Paragraph 14 also lists “Bevameter plate penetration, bevameter ring shear, and Cohron sheargraph tests.” Paragraph 18 gives the average trenching cohesion by soil as “0.03, 0.05, 0.08, and 0.11 psi, respectively.” In soil order LSS1 to LSS4, the printed p. 6 secant friction angle table gives 38.5, 39.0, 40.0 and 38.6 deg at 0.85 psi, and 37.0, 37.5, 38.3 and 37.1 deg at 1.65 psi. The printed p. 7 plate-shear table gives 37.5, 38.5, 39.0 and 37.5 deg at 0.16 psi, and 34.0, 35.0, 35.5 and 34.0 deg at 1.06 psi. [Printed pp. 4 through 7, PDF 12](../packet/pages/p0012.png), [PDF 13](../packet/pages/p0013.png), [PDF 14](../packet/pages/p0014.png), [PDF 15](../packet/pages/p0015.png)

Table 1 calls these “Before-Traffic Data.” Its “Average” values for “Penetration Resistance Gradient, pci,” “Dry Density, pcf (g/cm³)” by “Gradient G,” “Moisture Content, %,” and “Relative Density, %” by “Gradient G” are as follows. Table 2 reports individual-test “During-Traffic Data.” [Table 1, sheets 1 through 4, unnumbered, PDF 54](../packet/pages/p0054.png), [PDF 55](../packet/pages/p0055.png), [PDF 56](../packet/pages/p0056.png), [PDF 57](../packet/pages/p0057.png), [Table 2, unnumbered, PDF 58](../packet/pages/p0058.png)

| Soil | G, pci | Dry density, pcf (g/cm³) | Moisture, % | Relative density, % |
|---|---:|---:|---:|---:|
| LSS1 | 0.8 | 94.77 (1.518) | 0.9 | 31 |
| LSS2 | 2.2 | 98.76 (1.582) | 0.9 | 42 |
| LSS3 | 6.5 | 103.32 (1.655) | 0.9 | 52 |
| LSS4 | 3.7 | 95.14 (1.524) | 1.8 | 32 |

### Test techniques and performance measures

- Paragraph 26 describes starting “in the negative slip range, i.e. the translational speed of the carriage was greater than that of the wheel.” Then “The carriage was decelerated at a programmed, uniform rate (wheel speed was approximately constant)” through the “zero-torque point, the 0% slip point, the self-propelled point,” up to 100% slip. The report gives the zero-slip translational speed as “approximately 2.5 fps.” Fig. 10 separately labels “WHEEL rpm: 19.2” for GM X. The report does not give the numerical carriage deceleration or a standalone slip equation. The Table 3 example is consistent with slip (%) = 100[1 - v<sub>a</sub>/(ωr<sub>e</sub>)] when its torque coefficient and power number are combined. For example, 100(1 - .520/1.047) rounds to the printed 50.3%. The equation is inferred from those columns. [Printed p. 9, PDF 17](../packet/pages/p0017.png), [printed p. 8, PDF 16](../packet/pages/p0016.png), [Fig. 10, unnumbered, PDF 36](../packet/pages/p0036.png), [Table 3, unnumbered, PDF 66](../packet/pages/p0066.png)
- Paragraph 36 says “Constant-slip tests were conducted with the GM X wheel at 25% slip on soil condition LSS<sub>2</sub> and at 50% slip on LSS<sub>1</sub>” to evaluate the programmed-slip technique and the inertia correction for pull. The comparison table gives 24% for the second constant-slip pass in LSS2. The report does not say how the constant-slip setpoints were maintained. [Printed p. 13, PDF 21](../packet/pages/p0021.png)
- P is “Pull (drawbar pull), lb” and M is “Wheel torque, ft-lb.” P/W is the “Pull coefficient, dimensionless” and M/Wr<sub>e</sub> is the “Torque coefficient, dimensionless.” W is wheel load and the plotted tests specify “W = WHEEL LOAD = 57 LB.” P<sub>T</sub>/W is the “Value of P/W when torque = 0” and is called “motion resistance” in the discussion. Paragraph 27 says the data for comparing the wheels “were read at 20% and 50% slips.” The equal-slope comparison uses the assumption that the level single-wheel pull coefficient at a given slip is “roughly equivalent to the tangent of the angle of the slope that a vehicle equipped with similar wheels can climb.” [Printed pp. ix and x, PDFs 5](../packet/pages/p0005.png), [6](../packet/pages/p0006.png), [printed p. 10, PDF 18](../packet/pages/p0018.png), [printed p. 15, PDF 23](../packet/pages/p0023.png), [Fig. 11, unnumbered, PDF 37](../packet/pages/p0037.png)
- PN is “Power number Mω/Wv<sub>a</sub>, dimensionless,” with ω the “Angular velocity of the wheel, radians/sec” and v<sub>a</sub> the “Translational (carriage) speed, fps.” The text describes PN as “the energy consumed per unit of distance per unit of wheel or vehicle weight.” PN<sub>sp</sub> is the value “at self-propelled point (P/W = 0),” PN<sub>15°</sub> is the value “when P/W = 0.27 (corresponds to 15-deg slope),” and PN<sub>20%</sub> and PN<sub>50%</sub> are at 20 and 50 percent slip. Printed p. 11 gives Wh/km as PN times the applicable weight in newtons times 1000/3600. The report says retained soil weight “was not considered in computing the various performance parameters.” [Printed pp. ix and x, PDFs 5](../packet/pages/p0005.png), [6](../packet/pages/p0006.png), [printed p. 11, PDF 19](../packet/pages/p0019.png), [printed p. 16, PDF 24](../packet/pages/p0024.png)
- r<sub>e</sub> is labeled “EFFECTIVE WHEEL RADIUS” in Fig. 20. Table 4 defines it as “r<sub>e</sub> = d/2 - (h-h')/2,” or half the carcass diameter minus half the change from unloaded to loaded section height. The table separately labels r<sub>r</sub> as “Rolling.” The report does not describe a separate procedure for measuring r<sub>r</sub> or for obtaining the tire print. [Fig. 20, unnumbered, PDF 46](../packet/pages/p0046.png), [Table 4, unnumbered, PDF 67](../packet/pages/p0067.png)

## Uncertain or damaged readings

Pixel positions below are approximate (u, v) in the original, unrotated 300 dpi page images, measured rightward and downward from the upper-left corner. All entries in this section refer to Table 5. Table 4 had no unresolved readings.

| Line | CSV column | PDF page | Pixel position | Reading and evidence |
|---|---|---:|---|---|
| 1-16 | `s50_M_Wre` | 68 | (1958, 914) | `0 55`. The digits are clear. The point's position is blank in the image. |
| 2-12 | `pn15_PN` | 69 | (1334, 1979) | `0.3?`. A small baseline fragment remains at the hundredths digit. |
| 2-18 | `s20_M_Wre` | 69 | (1784, 1414) | `0.??`. The leading zero and an isolated upper stroke survive. The point is also lost. |
| 3-02 | `s20_M_Wre` | 70 | (830, 1452) | `0,13`. The separator has a small downward tail, so it is recorded as a comma. |
| 4-02 | `s50_PN` | 71 | (708, 759) | `1.??`. Both decimal digits are unreadable. Two flecks survive near the right edge of the entry. |

Other affected glyphs and marks are recorded below and in the row notes.

| Line | CSV column | PDF page | Pixel position | Reading and evidence |
|---|---|---:|---|---|
| 1-03 | `sp_slip_pct`, `pn15_slip_pct` | 68 | (1091, 2187), (1090, 1796) | The 2 in `7.2` retains its diagonal and base. The last 0 of `63.0` retains its oval. |
| 1-09 | `s50_M_Wre` | 68 | (1517, 867) | The 7 in `0.57` retains its top bar and diagonal. |
| 1-10 | `s50_M_Wre` | 68 | (1567, 889) | The damaged 5 in `0.57` retains its top bar and lower curve. |
| 1-12, 1-13 | `s50_PN` | 68 | (1688, 723), (1737, 726) | The final zeros in `0.90` and `1.10` retain their oval outlines. |
| 1-15 | `test_no` | 68 | (1911, 3288) | The final 6 of `005-6` has a broken loop and visible hook. |
| 2-05 | `s20_P_W` | 69 | (919, 1656) | The leading 0 of `0.29` retains its oval. |
| 2-06, 2-08 | `test_no` | 69 | (986, 3368), (1080, 3380) | The second 0 of each test number has a broken oval outline. |
| 2-07 | `s50_M_Wre` | 69 | (1039, 889) | The 4 of `0.45` has a readable crossbar and leg. |
| 2-09 | `s50_P_W` | 69 | (1158, 1070) | The 1 of `0.41` retains its stem and base. |
| 2-10 | `pass_no` | 69 | (1200, 3220) | The top curve and base identify 2. |
| 2-13 | `note` | 69 | (1400, 2122), (1406, 1144) | The final 0 of `25.0` and the leading 0 of `0.56` retain their oval shapes. |
| 2-14 | `note` | 69 | (1471, 1120) | PN<sub>24</sub> reads `0.50`. The top and base fragments align with the 5 in the row above. The comparison table independently prints `0.50`. [Printed p. 13, PDF 21](../packet/pages/p0021.png) |
| 2-17 | `s50_PN` | 69 | (1738, 805) | The leading 0 of `0.45` retains both sides of the oval. |
| 3-02 | `soil` | 70 | (812, 3001) | The vertical trail of specks crosses the label. LSS3 remains clear. |
| 3-10 | `tow_PT_W` | 70 | (1361, 2802) | The leading 0 of `0.19` retains its oval. |
| 3-12, 3-13 | `pn15_PN` | 70 | (1558, 2070), (1615, 2068) | The leading 0 of `0.60` has broken strokes. A stray stroke sits below the 0 of `0.67`. |
| 3-14 | `s20_P_W`, `s50_PN` | 70 | (1678, 1652), (1678, 722) | The leading 0 of `0.35` and final 0 of `1.10` retain their oval shapes. |
| 3-18 | `s20_PN` | 70 | (1917, 1284) | The 5 of `0.51` retains a top stroke and lower curve. |
| 4-04 | `s50_PN` | 71 | (800, 802) | The point of `1.16` is faint but visible. |
| 4-05 | `test_no`, `s20_M_Wre` | 71 | (865, 3366), (883, 1462) | An irregular dark mark overlaps the g of `Avg`. The point of `0.48` is faint but visible. |
| 4-08 | `test_no` | 71 | (1109, 3327) | The final 6 of `025-6` retains its upper hook and lower loop. |

## Differences and scan observations

- Test 012-6 is in the LSS2 block of Table 5 at 1-17 and 2-04. Figs. 12 and 13 also include test 12 under LSS2. Table 2 gives LSS2 on its penetration, moisture and gravimetric sheets, and LSS1 on its bevameter plate, bevameter ring shear and Cohron sheargraph sheets. [Table 5, unnumbered, PDFs 68](../packet/pages/p0068.png), [69](../packet/pages/p0069.png), [Figs. 12 and 13, unnumbered, PDFs 38](../packet/pages/p0038.png), [39](../packet/pages/p0039.png), [Table 2, unnumbered, PDFs 59](../packet/pages/p0059.png), [61](../packet/pages/p0061.png), [62](../packet/pages/p0062.png), [63](../packet/pages/p0063.png), [64](../packet/pages/p0064.png), [65](../packet/pages/p0065.png)
- Paragraph 37 names LSS1 and LSS2 in the discussion of GM XI. Table 5 and Figs. 22 and 23 identify test 015-6 as LSS3, consistent with Table 2. [Printed p. 14, PDF 22](../packet/pages/p0022.png), [Table 5, unnumbered, PDF 70](../packet/pages/p0070.png), [Table 2, unnumbered, PDF 59](../packet/pages/p0059.png), [Figs. 22 and 23, unnumbered, PDFs 48](../packet/pages/p0048.png), [49](../packet/pages/p0049.png)
- Paragraph 33 gives GM IX on LSS1 as “G = 0.8 pci.” Figs. 18 and 19 give “G = 0.9 pci” for the plotted tests 18 and 19. The printed p. 6 secant-angle table has `51.0` for the LSS3 relative density, and the printed p. 7 plate-shear table has `5.10`. Table 1 gives the LSS4 triaxial angle as `38.5` at 0.85 psi, and the printed p. 6 table gives `38.6`. [Printed p. 11, PDF 19](../packet/pages/p0019.png), [Figs. 18 and 19, unnumbered, PDFs 44](../packet/pages/p0044.png), [45](../packet/pages/p0045.png), [printed pp. 6 and 7, PDFs 14](../packet/pages/p0014.png), [15](../packet/pages/p0015.png), [Table 1, unnumbered, PDF 57](../packet/pages/p0057.png)
- Some legible individual and average values are arithmetically unexpected. For example, the GM X LSS2 line 1-16 clearly prints `0.11` for PN<sub>50%</sub> at approximately (1950, 758) on PDF 68. The GM XIII LSS1 line 3-16 prints `7.1` for Slip % at PN<sub>sp</sub>. The four entries directly above it average 3.55 from the displayed values. The CSV preserves the printed values. [Table 5, unnumbered, PDFs 68](../packet/pages/p0068.png), [70](../packet/pages/p0070.png)
- Table 4 prints `14.56` for GM XI's effective radius on line 3. Applying the printed footnote formula to its displayed diameter and section heights gives 14.4605 in. The CSV preserves `14.56`. [Table 4, unnumbered, PDF 67](../packet/pages/p0067.png)
- The comparative table on printed p. 14 labels the nominal 15-degree power column “PN<sub>15%</sub>.” Table 5 and the notation use “PN<sub>15°</sub>.” Printed p. 8 describes the constant “angular velocity” with the linear unit “fps.” The notation gives angular velocity in radians/sec, and Fig. 10 gives wheel speed in rpm. [Printed p. 14, PDF 22](../packet/pages/p0022.png), [Table 5, unnumbered, PDF 68](../packet/pages/p0068.png), [printed pp. x and 8, PDFs 6](../packet/pages/p0006.png), [16](../packet/pages/p0016.png), [Fig. 10, unnumbered, PDF 36](../packet/pages/p0036.png)
- Margin speckling and repeated diagonal scratches are visible on the sideways sheets. Some type strokes and table rules have dropouts, especially on Table 5 sheets 2 and 4. The underlined titles, column headings and centered wheel headings are part of the page design. The mark on 4-05 is the clearest irregular mark on a body line. Its origin is indistinct.
