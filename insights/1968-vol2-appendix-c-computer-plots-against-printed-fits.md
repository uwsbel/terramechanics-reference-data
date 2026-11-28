# Appendix C computer-plotted shear envelopes: the drawn lines compared with the printed fits

Appendix C of Volume II of Bendix Corporation's 1968 report for NASA, "Lunar Module (LM) Soil Mechanics Study"
(AM-68-1 Vol. II, NASA CR-92215), holds the report's direct shear test data. Its fourteen computer plots, Figs. C-8 to
C-15 (printed C-24 to C-37, PDF 138 to 151; the PDF binds C-11C, C-12 and C-13 in reverse order), each show the peak
shear stresses of one group of direct shear tests as triangles against normal stress, a straight line, and a box
printing the group's average density, angle of friction, tan theta and cohesion. The box is the group's least-squares
fit, computed on a Univac 1107 and plotted on a CAL-COMP plotter at the University of Notre Dame (printed C-1, PDF 115).
This note compares the drawn line of each plot, as read into this data set, with the fit printed in its box.

RS is red crushed volcanic scoria, narrowly graded; PS white crushed pumice; RC2 red crushed volcanic scoria, broadly
graded; SS white silica sand; LSM RC2-type cinders mixed with clay. The three plots printed "RSM Loose" (C-11A to C-11C)
are of RSM-a, five parts of RS and seven parts of crushed marble by weight: their average density, 58.2 to 58.3 pcf,
is that of soil 5 (RSM-a loose), and the report's table of test soils (Volume I, Table 2-3) has no loose RSM-b, the
1:3 mixture. Stresses are in psf (1 psf
= 47.88 Pa). Two AI systems, Claude (made by Anthropic) and Codex (made by OpenAI), each traced the line and the
triangles of all fourteen plots without seeing the other's result, and each compared its own traced line with the
printed box without moving any point toward it.

1. **The two AI readings agree on every drawn line.** A least-squares line through each reading's points on the drawn
   line gives slopes within 0.0017 and intercepts within 6 psf (0.3 kPa) of the other reading's, on all fourteen plots.
   The differences below are therefore in the printed pages, not in the readings.
2. **On 7 of the 14 plots the drawn line is not the printed fit.** The table compares the printed slope (tan theta)
   and cohesion with a least-squares line through the points of the drawn line in the published record (the traced
   points and the line's two end points; values rounded). Each point carries a reading bound, set by the AI reading that read it: the
   half-width within which the point could be read off the printed figure, 18 to 37 psf on these plots. The last column counts the points of the
   drawn line that lie farther from the printed fit than their reading bound.

   | Figure and soil (printed page, PDF page) | printed tan theta, cohesion | drawn line: slope, intercept | intercept minus printed cohesion | points off the printed fit |
   |---|---|---|---|---|
   | C-8 RS loose (C-24, PDF 138) | 0.7992, 242.12 | 0.801, 242 | 0 | 0 of 12 |
   | C-9A RS dense (C-25, PDF 139) | 1.3059, 634.20 | 1.316, 618 | -16 | 0 of 11 |
   | C-9B RS dense (C-26, PDF 140) | 1.0594, 698.23 | 1.058, 674 | -24 | 4 of 10 |
   | C-9C RS dense (C-27, PDF 141) | 1.1663, 700.44 | 1.154, 673 | -27 | 8 of 10 |
   | C-10A PS loose (C-28, PDF 142) | 0.9471, 488.69 | 0.958, 499 | +10 | 6 of 11 |
   | C-10B PS loose (C-29, PDF 143) | 0.9459, 169.22 | 0.953, 120 | -49 | 9 of 13 |
   | C-10C PS loose (C-30, PDF 144) | 0.9558, 359.69 | 0.963, 344 | -16 | 1 of 13 |
   | C-11A RSM-a loose (C-31, PDF 145) | 0.7244, 444.69 | 0.727, 401 | -44 | 13 of 13 |
   | C-11B RSM-a loose (C-32, PDF 146) | 0.7641, 785.77 | 0.759, 798 | +12 | 1 of 12 |
   | C-11C RSM-a loose (C-33, PDF 149) | 0.7556, 584.29 | 0.754, 589 | +5 | 0 of 13 |
   | C-12 RC2 loose (C-34, PDF 148) | 0.9349, 145.81 | 0.929, 140 | -6 | 7 of 11 |
   | C-13 SS loose (C-35, PDF 147) | 0.5718, -1.87 or 11.87 | 0.556, 50 | +38 to +52 | 5 or 8 of 13 |
   | C-14 LSM loose (C-36, PDF 150) | 0.9642, -109.97 | 0.926, -16 | +94 | 11 of 13 |
   | C-15 LSM dense (C-37, PDF 151) | 0.8710, 213.76 | 0.870, 154 | -59 | 13 of 13 |

   More than half of the drawn line's points lie off the printed fit on C-9C, C-10A, C-10B, C-11A, C-12, C-14 and
   C-15. C-13 depends on its printed cohesion (item 5), and on C-9B 4 of 10 points lie off it. Two of the seven plots
   differ from the printed fit away from zero normal stress, so their intercepts alone hide the difference: on C-10A
   the drawn line starts within 21 psf of the printed fit and is steeper, ending 65 psf above it; on C-12 the drawn
   line's points lie up to 45 psf below the printed fit at middle normal stresses. The grid of these plots is drafted unevenly (about 299 pixels of the scan for the first 1,000 psf of
   shear stress, 287 pixels for the fifth 1,000 psf), and both readings converted pixels to stress with a separate scale between
   each pair of grid lines, so the uneven grid does not explain the differences; nor would a conversion error give
   offsets of opposite sign and different size on pages that carry the same printed grid.
3. **On the three plots checked, the printed fits are the fits of the data sheets.** Where the tests of a computer plot are identified, a
   least-squares line through the peak shear stresses of their data sheets (each sheet plots one group's shear stress
   against shear displacement), as both AI systems read them, reproduces the printed box. C-9A: from the seven tests
   of Fig. C-1D (the test at zero normal stress included), slope 1.313 and intercept 630 psf, against the printed
   1.3059 and 634.20. C-10A: from the six tests of Fig. C-2B, 0.950 and 489 psf, against 0.9471 and 488.69. C-12: from
   the five tests of Fig. C-4B, 0.927 and 137 psf, against 0.9349 and 145.81; this supports the link between C-12 and
   C-4B, which the data set's index of records (`data/experiments/index.csv`) had marked unresolved. On C-15 the plotted triangles themselves
   reproduce the box (a fit through them gives 0.867 and 218 psf), while the drawn line runs 59 psf below the printed
   fit, and 64 psf below the triangles' own fit, at zero normal stress.
4. **Fig. C-14 (LSM loose):** the printed cohesion is negative (-109.97 psf), so the printed fit crosses zero shear
   stress at a normal stress of about 114 psf, on the frame's bottom edge (zero shear stress). The drawn line instead starts in the
   frame's corner at the origin, and its end point, at a normal stress of 4,726 psf, lies 74 psf below the printed fit
   (the table's straight line, intercept -16 psf, averages over the whole drawn line). The page
   does not explain the difference, and a plotter that had cut the line at the frame would have started it at about
   114 psf on the bottom edge, not in the corner.
5. **Fig. C-13 (SS loose):** the first character of the printed cohesion is a 1 overstruck with a bar, so the value is
   -1.87 or 11.87 psf, as the page transcription records. A fit through the triangles gives slope 0.567 and intercept
   32 psf, and the drawn line 0.556 and 50 psf, so neither settles the printed value.

For use of the data: the printed angle of friction, tan theta and cohesion of each box are the authors' fits. On four
plots they are reproduced: on C-9A, C-10A and C-12 by the data sheets, on C-15 by the plotted triangles. The data set
keeps the drawn lines as read, with this note; the drawn lines should not be used as the fits. The triangles are the evidence of
the tests. The eleven plots other than C-9A, C-10A and C-12 (C-8, C-9B, C-9C, C-10B, C-10C, C-11A to C-11C, C-13, C-14 and
C-15) have not been checked against the data sheets.

## About this note

Claude, an AI system made by Anthropic, wrote this note from the two AI readings of the fourteen plots and of the data
sheets of Appendix C. Claude computed the drawn-line values of the table from the data as published, which combine the
two readings after their point-by-point comparison. No person has reviewed the note.
