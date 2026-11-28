# Appendix A grain-size curves compared with their printed parameter tables

Appendix A of Volume II of Bendix Corporation's 1968 report for NASA, "Lunar Module (LM) Soil Mechanics Study"
(AM-68-1 Vol. II, NASA CR-92215), specifies each of the report's twelve test soils. Each specification has a
grain-size chart: on a logarithmic grain-size axis, the average grain-size curve of several samples, two dashed curves
for the range of the samples, and a table of parameters printed inside the frame. This note compares the drawn average
curves, as read into this data set, with the printed parameters. Soils of one material reprint the same chart under a
new figure number; the seven charts that are not reprints are Figs. A-2 (RS), A-6 (PS), A-18 (RSM-a, soil 5), A-22
(RC2), A-26 (SS), A-38 (LSM) and A-46 (RSM-b, soil 12) (printed A-6, A-13, A-38, A-46, A-53, A-76, A-94; PDF 7, 14,
39, 47, 54, 77, 95; a printed page is the number on the report's page, a PDF page the page's position in
the scanned file). RS is red crushed volcanic scoria, narrowly graded; PS white crushed pumice; RC2 red crushed
volcanic scoria, broadly graded; SS white silica sand; RSM-a and RSM-b mixtures of RS and crushed marble, 5:7 and 1:3
by weight; LSM RC2-type cinders mixed with clay.

Dxx is the grain size than which xx percent of the sample by weight is finer (the charts call D50 "Mean Size" and D95
"Coarseness"); the uniformity coefficient Cu is D60/D10, as the charts define it. Two AI systems, Claude (made by
Anthropic) and Codex (made by OpenAI), each read the curves without seeing the other's result. The drawn values below
are interpolated, linearly in the logarithm of grain size, between the points sampled along each average curve (its
trace samples) in the data set's records `b68-gs-fa-2`, `b68-gs-fa-6`, `b68-gs-fa-18`, `b68-gs-fa-22`, `b68-gs-fa-26`,
`b68-gs-fa-38` and `b68-gs-fa-46`. Points marked at a feature of the curve, such as a knee, are left out of the interpolation, which uses only the evenly
sampled trace.

| Figure | printed D10, D50, D95 (mm); Cu | drawn average curve: D10, D50, D60, D95 (mm); D60/D10 |
|---|---|---|
| A-2 RS (PDF 7) | 1.3, 2.2, 2.8; 1.7 | 1.29, 2.13, 2.24, 2.92; 1.73 |
| A-6 PS (PDF 14) | 1.2, 1.8, 2.7; 1.6 | 1.18, 1.70, 1.89, 2.63; 1.60 |
| A-18 RSM-a (PDF 39) | 1.5, 2.4, 2.7; 1.6 | 1.53, 2.34, 2.39, 2.75; 1.56 |
| A-22 RC2 (PDF 47) | 0.07, 1.1, 5.0; "2 5" | D10 below the curve's range; 1.07, 1.80, 5.21 |
| A-26 SS (PDF 54) | 0.28, 0.42, 0.6; 1.5 | 0.275, 0.438, 0.46, 0.602; 1.67 |
| A-38 LSM (PDF 77) | "Small", 0.07, 4.1; "Large" | D10 below the curve's range; 0.075, 0.158, 4.21 |
| A-46 RSM-b (PDF 95) | 1.23, 2.15, 2.9; 1.87 | 1.24, 2.14, 2.26, 2.79; 1.82 |

On Figs. A-22 and A-38 the drawn average curve does not reach 10 percent finer, so the three drawn numbers are D50,
D60 and D95, and D10 and D60/D10 cannot be taken from the curve; the report does not say how the printed D10 of
A-22, 0.07 mm, was obtained. The table interpolates between trace samples taken in order of grain size. On Fig. A-6 two trace samples near the middle of
the curve are out of order by about 1 percent in grain size, the precision of a reading (the sample at 49 percent finer
lies at a coarser size than the one at 55 percent), so in grain-size order the curve crosses 50 percent finer three
times, at 1.70, 1.79 and 1.80 mm, and the table gives the first crossing; taken in order of percent finer, the samples
cross 50 percent once and give a D50 of 1.79 mm,
a D60 of 1.84 mm and a D60/D10 of 1.56. On Fig. A-22 the same choice gives a D95 of 5.17 mm instead of 5.21 mm.

1. **The printed D10, D50 and D95 agree with the drawn average curves within about 8 percent.** The drawn D10 is within 2
   percent of the printed D10 on the five charts where the curve reaches D10, and the drawn D95 within 5 percent of the
   printed D95 on all seven. The drawn D50 differs from the printed D50 by 0.5 to 8 percent: it is finer on five
   charts, by at most 3 percent except on Fig. A-6 (6 percent, or 0.6 percent with the samples taken in order of percent
   finer), and coarser on Figs. A-26 (4 percent) and A-38 (8 percent: 0.0753 mm drawn against 0.07 mm printed, a value with one
   significant digit).
   Near D50 the curves are steep, so a point
   on them can be read to about 1 percent in grain size; Claude's interpretation is that the differences come from the
   drafting of the curves, not from the reading of them. The printed tables are the authors' numbers; the data set
   keeps the curves as read. The uniformity coefficient of Fig. A-26 is the exception (item 2).
2. **The printed Cu of Fig. A-26 (SS) is 1.5, which is the printed D50 divided by the printed D10 (0.42 / 0.28), while the
   drawn curve gives D60 / D10 = 1.67.** On the four other charts where the drawn curve reaches D10 (Figs. A-2, A-6,
   A-18, A-46), the printed Cu agrees with the drawn D60 / D10 within 0.05. Claude's interpretation: the Fig. A-26 value looks like a slip in the
   table; one chart is not enough to say more.
3. **Most of the small circles that only one AI reading marked on the curves could not be confirmed.** Some curves
   carry small printed circles, which the report does not explain (they may mark sieve measurements). Both AI readings
   marked circles on the curves of Figs. A-22 (27 circles), A-6 (5) and A-18 (1); these points are in the data with the
   status `agreed` (the two readings matched) or `resolved` (the readings disagreed and a re-reading of the scan
   settled the point). Codex's reading also marked 168 circles at the standard sieve sizes that Claude's reading mostly
   did not mark. A later check of each of these 168 circles on the scan, by one Claude session and one Codex session
   working separately: both sessions confirmed 7 (three on Fig. A-2, three on Fig. A-22, one on Fig. A-6), which carry the status `one-sided-verified`,
   and both rejected 53. The
   other 108, on which the two sessions did not both confirm or both reject, could not be settled, because the three curves of a chart run together on the scan and a printed ring cannot be told from
   merged line strokes; they stay in the data with the status `one-sided` (read by one AI system and not corroborated
   by the other) and should not be used as sieve data.

## About this note

Claude, an AI system made by Anthropic, wrote this note and computed the drawn values from the data as published,
which keep for each point the value of one of the two AI readings of the seven charts, chosen after a tool compared
the two readings point by point. No person has reviewed the
note.
