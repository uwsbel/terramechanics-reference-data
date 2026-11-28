# Open questions

This data set is a first step, not a finished product. This page lists the questions about the data that the
maintainers could not settle, so that a user knows the weak spots and anyone can help ("How to help", at the end).
Each item gives the question, why it matters, what is known, and where it stands: decided (a rule is applied),
open (no answer yet) or waiting (for a better scan, a person or a later version of the data set). The items keep their
numbers, because other files cite them by number. Every count on this page is for version 1.0.0 of the data set.

## Terms used on this page

The data come from a NASA contractor report of 1968 (Bendix, "Lunar Module (LM) Soil Mechanics Study", AM-68-1,
Volumes I and II; "the report"), scanned as one PDF file per volume, in black and white (1 bit per pixel) at 200 dpi.
A printed page number (2-63, A-71) is the report's own; a PDF page counts pages of the PDF file. Pixel counts here are
pixels of the page images rendered from the PDF at 300 dpi, which the AI systems read.

- **record**: one entry of the data set, with its web page and a record id such as `b68-lpt-024` (`b68` for the 1968
  Bendix report, `lpt-024` for load-penetration test (LPT) No. 24, in which a cylinder or footpad is pushed into a
  soil bed). A record has data (values read from the report) or is *indexed only*: listed in the experiment index,
  `data/experiments/index.csv`, with no values read yet.
- **point**: one value pair read off a figure, one row of a record's `observations.csv`: a *trace sample* along a
  drawn line, a *marker point* on a plotted symbol, or a *feature point* (a curve's first, last, peak or knee point).
  Values transcribed from tables are not points.
- **AI reading**: the values that one of two AI systems, Claude (made by Anthropic) or Codex (made by OpenAI), read
  from one figure or table without seeing the other's result. A *batch* is a group of figures or tables read together,
  with its files under `qa/<batch>/`.
- **canonical reading**: of the two AI readings of a figure panel, the one whose values a tool keeps: the one whose
  axis calibration holds more verified grid lines (printed grid lines it located on the scan) or, with the same lines,
  places them closer to their ink; Claude's where the ink cannot separate the two (`docs/CURVE-READING.md`, section
  4). Points that only the other reading holds are kept too, as `one-sided`.
- **AI reviewer**: a new session of Claude or Codex that re-checks a disagreement on the scan, blind: it sees the two
  readings under neutral labels and answers apart from the other reviewer. If the two reviewers differ, two new
  sessions answer in a second round.
- **reading bound**: a half-width (plus or minus) in the units of the plot: how precisely a point could be read off
  the printed figure, not the uncertainty of the experiment.
- **audit, wave, chunk**: in the audit, human reviewers check a sample of the points against the scan and answer ok, problem
  or cannot tell. The audit runs in waves, each one round with one deadline; a wave's sample is cut into chunks of
  about 60 points, and each chunk of new points goes to two human reviewers (in wave 7, by design, to one).
- **D-nnn**: a project decision, listed in `docs/decisions.csv` and on the Decisions page of the website.

Each point carries one of seven status words (the Glossary page of the website gives the full table):

| status | what happened to the point |
| --- | --- |
| `agreed` | both AI readings hold the point, and they differ by no more than the sum of their reading bounds |
| `resolved` | the AI readings disagreed, and a further look at the scan settled which reading the point keeps |
| `one-sided-verified` | one AI reading supplied the point, and the other AI system corroborated the point using the scan or its own reading |
| `one-sided` | only one AI reading holds the point, and no check has found it right (not reviewed, or the review did not settle it) |
| `pending-review` | the two AI readings disagree on the point, and the AI reviewers could not settle which is right |
| `audited` | an `agreed` point that two human reviewers then found correct on the scan |
| `confirmed` | a point of any status other than `agreed` that two human reviewers then found correct on the scan |

## Reading the figures

1. **Which trace samples of a plotted curve still sit off the curve's own ink?**

   *Why it matters.* A trace sample in the gap between a dash and a plotted symbol, or on the symbol's outline, is not
   on the curve, so its value is wrong.

   *What is known.* The off-ink check, `tools/check_trace_ink.py`, removes a trace sample with none of its own line's
   ink within 2 pixels (`docs/CURVE-READING.md`, rule 7). Where it removes a sample of the canonical reading, the
   other AI reading's samples in the gap the removal leaves enter the data as `one-sided` points if they pass the
   check (D-032); most of the data set's 836 `one-sided` points arose this way. In a blind test on 400 trace samples,
   a Claude session and a Codex session each judged every sample against the scan
   (`qa/adjudication-2026-10-28-inkrule/review.md`). Of the 120 tested samples that the check had removed, the
   sessions agreed on 108, and 106 of those (98 percent) were indeed off the ink. But the check finds only about half
   of the off-ink samples (53 percent, estimated from the same test and very uncertain); it misses curve ends on the
   frame or a grid line, and symbol outlines fused with the line. Of the 18,119 trace samples it checked (those of
   both AI readings, before the comparison), it removed 980 and left 319 undecided (verdict `review` in
   `qa/<batch>/ink-checks.csv`), neither removed nor marked in the data.

   *Where it stands.* Decided: the check is applied as it is (D-031, D-032). Open: a better check, and the 319
   undecided samples.

2. **Where exactly are the plotted symbols that merge with a grid line or with another symbol?**

   *Why it matters.* Such a point can be off by more than a usual reading bound, or belong to another test.

   *What is known.* In wave 1 of the audit, human reviewers checked 600 points of the direct shear data sheets, Vol. II,
   Figs. C-1B to C-4C (printed C-3 to C-14, PDF 117 to 128), and disputed 158: a problem marked, two different
   answers, or cannot tell from both human reviewers. AI reviewers re-checked 156 of the 158 without seeing the human reviewers'
   answers (2 could not be posed, because the other AI reading's trace does not reach them;
   `qa/adjudication-2026-10-27/review.md`). The re-check settled 134: the kept value was confirmed (73), the other AI
   reading's value taken instead (11), the sample removed as off the ink (48), or the reading bound widened to take in
   both AI readings (2). 22 stayed unsettled, all on Figs. C-1B to C-2C, 20 of them plotted symbols. On 8 of the 22
   both AI reviewers answered cannot tell: these points keep their value, with a reading bound widened to take in both
   AI readings, and the status `pending-review` (8 of the data set's 26 `pending-review` points). On the other 14 the
   AI reviewers still differed after the second round, nearly always one choosing a reading and the other answering
   cannot tell: the re-check did not overturn the AI readings, so 13 of these 14 points keep the status the readings
   gave them, most often `agreed`, with the human reviewers' answers in their note. The off-ink check (item 1) later removed
   the fourteenth from the data: a trace sample of Fig. C-2C that lies on the stroke of a plotted asterisk (item 127
   of `qa/adjudication-2026-10-27/final-decisions.csv`).

   *Where it stands.* Waiting for a better scan or a printed copy, on which a person could settle the 21 unsettled points
   still in the data (the re-check was applied under D-030).

3. **Which point of a plotted triangle sits on the data value: the centroid or the middle of the bounding box?**

   *Why it matters.* The two are one sixth of the triangle's height apart; triangles mark tests on several figures,
   among them the computer plots Figs. C-8 to C-15 of Volume II (item 9).

   *What is known.* The AI readings take the centroid and widen the reading bound to at least one sixth of the height,
   so that the bound takes in the box middle (`docs/CURVE-READING.md`, rule 8). No page of the report found so far
   says which point of a triangle marks the value.

   *Where it stands.* Decided for now (D-024); a page that states the convention would narrow the bound of every
   triangle.

4. **Where do the three curves of an Appendix A grain-size chart run where they merge into one band?**

   *Why it matters.* A particle-size distribution built from these curves is uncertain there.

   *What is known.* Each chart (Vol. II, Figs. A-2, A-6, A-18, A-22, A-26, A-38 and A-46; printed A-6 to A-94, PDF 7
   to 95) draws an average curve and two curves for the range of the samples. On the 1-bit scan the three curves run
   together over much of their length; both AI readings placed each curve from the band's edges and middle, with
   widened bounds, and differ there. Codex's reading also recorded 168 small circles at sieve sizes, which Claude's
   reading mostly did not. The two AI reviewers both confirmed 7 of the 168 circles, now `one-sided-verified`, and
   both rejected 53, which were removed. The other 108 could not be settled, because on this scan a printed ring
   cannot be told from merged curve strokes. Like every unsettled point they stay in the data, as `one-sided` marker
   points of the seven grain-size records; they are not sieve data, and the grain-size distribution is to be taken
   from the curves (`insights/1968-vol2-appendix-a-grain-size-curves-against-their-tables.md`).

   *Where it stands.* Waiting for a better scan.

5. **In which units are the calibration residuals of a log or reciprocal axis shown?**

   *Why it matters.* Each AI reading maps pixels to axis values with a calibration fitted to the printed grid; its
   residuals (how far the printed grid intersections lie from the fit) show how well the axis was located. Read in
   the wrong unit, they look larger or smaller than they are.

   *What is known.* The provenance page of each record (the web page on how its points were read and checked) labels
   the residuals "in the printed units". On a log axis (grain size, Appendix A grain-size charts) or a reciprocal axis
   (unit weight, Appendix A density charts) they are in the plotted coordinate, the logarithm or reciprocal of the
   value. The label does not affect the values or the comparison of the two AI readings.

   *Where it stands.* Waiting: the label is to be corrected in a later version (the last open item of D-027).

## The printed sources themselves

6. **What do eight cells of Table 2-2 say (Vol. I, printed 2-14, PDF 39)?**

   *Why it matters.* Little: the table lists candidate materials the study did not use, and none of its values is in
   the data set.

   *What is known.* On the scan of this page the digits 5, 6 and 8 look alike. Eight cells (five densities, a
   supplier, a trade name, a column heading) stay uncertain; the page transcription, `corpus/1968/pages/p0039.md`,
   marks each with `[?]` and gives both AI readings.

   *Where it stands.* Waiting for a better scan or a printed copy.

7. **Where Table 2-3 of Volume I and the soils' specification sheets in Volume II differ, which values did the authors
   use?**

   *Why it matters.* Table 2-3 (Vol. I, printed 2-16, PDF 41) is the usual source for a test soil's friction angle and
   gradation.

   *What is known.* 26 cells differ (`qa/specifications/table23-vs-appendix-a.md`): six friction angles (soils 1, 3,
   4, 7, 11 and 12; most for soil 12, 48 deg in Table 2-3 against 37 deg on its sheet, printed A-93, PDF 94) and 20
   gradation values of soils 1 to 4 and 6 to 11. Both are recorded: Table 2-3 in `data/materials/materials.csv`, the
   sheets in `data/materials/specifications.csv`.

   *Where it stands.* Open: the report does not say which values the authors used downstream.

8. **How did the authors obtain the elastic moduli of Table 2-3?**

   *Why it matters.* They are small-strain wave moduli. IITRI (the IIT Research Institute in Chicago, which measured
   them for Bendix) writes that static moduli generally differ from such values by an order of magnitude (Vol. II,
   Appendix B, printed 1 to 3, PDF 104 to 106).

   *What is known.* Table 2-3 says "Measured by sonic means at 4 psi confining pressure", but IITRI tested the soil RS
   (red crushed volcanic scoria) only at relative densities 0.30 and 0.99, and the table gives RS at relative
   densities 0, 0.45 and 0.80. Appendix B, Fig. 3 (printed 6, PDF 109) plots the modulus against confining pressure,
   one curve for each of the two tested densities (records `b68-sonic-fb-3-dr30` and `b68-sonic-fb-3-dr99`). The
   maintainers' arithmetic: at 27.6 kPa (4 psi), a straight line in relative density through the two curves gives
   35.8, 58.7 and 76.5 MPa at relative densities 0, 0.45 and 0.80; the table prints 5,500, 8,600 and 10,900 psi
   (37.9, 59.3 and 75.2 MPa), within 6 percent.

   *Where it stands.* Open: the straight line fits, by interpolation at 0.45 and 0.80 and by extrapolation at 0 (below
   the lowest tested density, 0.30), but the report does not say the authors used it.

9. **Why do the lines drawn on the Appendix C computer plots depart from the least-squares fits printed on them?**

   *Why it matters.* Taking the drawn line instead of the printed fit can put the cohesion off by up to 4.5 kPa (94
   psf), on Fig. C-14.

   *What is known.* The fourteen plots of Figs. C-8 to C-15 (Vol. II, printed C-24 to C-37, PDF 138 to 151), drawn by
   a computer plotter at the University of Notre Dame (printed C-1, PDF 115), each show a group of direct shear tests:
   peak shear stresses as triangles against normal stress, a straight line, and a box with the group's least-squares
   fit (friction angle, tan theta, cohesion). The two AI readings agree on every drawn line. On 7 plots (Figs. C-9C,
   C-10A, C-10B, C-11A, C-12, C-14 and C-15) more than half of the drawn line's points lie farther from the printed fit
   than their reading bounds, which are 0.9 to 1.8 kPa (18 to 37 psf) on these plots. On Fig. C-9B 4 of 10 points do,
   and on Fig. C-13 5 or 8 of 13 points, depending on how its partly overstruck printed cohesion is read. The printed
   fits are the authors' fits of the tests: where the project could tell which data sheet holds a plot's tests, a line
   fitted through the peaks read off that sheet reproduces the printed fit (Fig. C-9A from Fig. C-1D, C-10A from
   C-2B, and C-12 from C-4B, a likely but unconfirmed match, item 10), and on Fig. C-15 a line through the plotted
   triangles does
   (`insights/1968-vol2-appendix-c-computer-plots-against-printed-fits.md`). The records keep the drawn lines as read;
   the drawn lines are not the fits.

   *Where it stands.* Open: why the lines were drawn where they are. The eleven plots other than Figs. C-9A, C-10A
   and C-12 (Figs. C-8, C-9B, C-9C, C-10B, C-10C, C-11A to C-11C, C-13, C-14 and C-15) are not yet checked against
   data sheets.

10. **Do eleven printed figures and tables repeat, or derive from, a figure or table printed elsewhere in the
    report?**

    *Why it matters.* A test counted twice inflates a sample, and a calibration test could reappear in a held-out
    set.

    *What is known.* In the figure index of each volume, the relation `unresolved` marks a plausible but unconfirmed
    link. Volume II (`corpus/1968-vol2/figures.csv`) has five: the Soil No. 10 specification table (printed A-71,
    PDF 72) against the chemical analysis first printed for Soil No. 1 on A-2 (PDF 3); and the computer plots Figs. C-12,
    C-13, C-14 and C-15 (printed C-34, C-35, C-36 and C-37; PDF 148, 147, 150 and 151, as the PDF binds C-11C, C-12
    and C-13 in reverse order) against data sheets: C-12 against Fig. C-4B (printed C-13, PDF 127), a link that item
    9's fit supports, C-13 against Fig. C-5B, C-14 against Figs. C-6B and C-6D, and C-15 against Fig. C-6C. Volume I
    (`corpus/1968/figures.csv`) has six: the drag test tables of Figs. 4-6a, 4-6b, 4-6c, 4-8 and 4-9 (printed 4-8,
    4-9, 4-10, 4-12 and 4-13; PDF 193, 194, 195, 197 and 198) against Fig. 2-60, bed density by test number (printed
    2-102, PDF 127), and Fig. 4-22 against Fig. 4-21 (printed 4-26 and 4-25, PDF 211 and 210). The experiment index
    has no `unresolved` relation, and the records of Figs. C-12 to C-15 are of kind `derived-series` (a result the
    authors drew from other tests), not tests of their own.

    *Where it stands.* Open.

11. **What is the full setup of each record?**

    *Why it matters.* A virtual experiment needs the setup; a user has to assume every missing field.

    *What is known.* In `data/experiments/index.csv`, `setup_status` is `complete` (bed state, tool, bin and rate
    printed) for 4 of the 348 records, `setup_incomplete` for 217 and `pending` (a series whose tests are not
    identified) for 127. The report often omits a bed's depth or how the soil was placed, and some fields printed once
    for a family of tests are not yet carried into each record. Each record's web page names the values the report
    does not give.

    *Where it stands.* Waiting for a later version (D-049).

12. **What does the "x 100" in the load-axis title of Figure 2-34 mean?**

    *Why it matters.* The loads of records `b68-lpt-087` and `b68-lpt-088` would be 100 times larger if the axis
    counted hundreds of pounds.

    *What is known.* Fig. 2-34 (Vol. I, printed 2-65, PDF 90) titles its axis `Load - Lbs. x 100`, numbered 0 to 1200.
    Its printed fit (slope 54 lb per inch, intercept 140 lb) and the second printing of LPT No. 87 (record
    `b68-lpt-087`) on Fig. 2-48 (printed 2-84, PDF 109; axis `Load (Lbs.)`) make sense only in plain pounds, and in
    the blind re-check both AI reviewers placed the fit's intercept at 139 lb on the axis numbers
    (`qa/curves-s2-b1/review.md`). The records take the numbers as pounds-force (1 lbf = 4.448 N); the experiment
    index notes the title.

    *Where it stands.* Open; anyone who knows what the `x 100` meant is welcome.

13. **Should the authors' straight lines on Figures 2-32 to 2-34 become records?**

    *Why it matters.* They carry the authors' reduction of the tests to bearing capacity (the printed slope and
    intercept).

    *What is known.* Both AI readings read the `Slope = ...` fit lines on Figs. 2-32 to 2-34 (printed 2-63 to 2-65,
    PDF 88 to 90) and the bearing-capacity line on Fig. 2-33. The canonical reading's 40 points on these lines, 31 on
    the fit lines (series `fit`; a series is one curve of a figure) and 9 on the bearing-capacity line (series `bce`),
    are in `qa/curves-s2-b1/canonical.csv`, not in `data/`.

    *Where it stands.* Waiting until the experiment index has records of kind `derived-series` for the lines.

14. **Is the short first inch of Figure 2-48's penetration axis true scale or a drafting slip?**

    *Why it matters.* If the zero line belongs at the regular spacing, values below 25 mm (1 in) shift by up to about
    6 mm (0.25 in); 6 points of record `b68-lpt-085` lie there.

    *What is known.* On Fig. 2-48 (Vol. I, printed 2-84, PDF 109) the first inch is about 233 pixels tall, every other
    inch 304 to 316 pixels; both AI readings take the grid as drawn (`qa/curves-s2-b2/review.md`). A test printed on
    both figures offers a check: LPT No. 87 is also printed on Fig. 2-34 (printed 2-65, PDF 90), where the first inch
    is regular; its 48 points read on Fig. 2-48 stay in `qa/curves-s2-b2/canonical.csv`, outside the records, for a
    comparison of the two printings.

    *Where it stands.* Open.

15. **Are the unlabeled grid lines beyond the last printed label worth the values their even spacing gives them?**

    *Why it matters.* Points of `b68-lpt-087` and `b68-lpt-088` beyond 6 in (Fig. 2-34) and of `b68-lpt-095` above
    250 lb (Fig. 2-45) rest on such lines.

    *What is known.* The unlabeled lines are, on Fig. 2-32 (printed 2-63, PDF 88), the penetration lines 10 and 11 in;
    on Fig. 2-34 (printed 2-65, PDF 90), the penetration lines 7, 8 and 9 in; on Fig. 2-45 (printed 2-81, PDF 106),
    the load line 275 lb and the frame at 300 lb. Claude's reading anchored them on their ink, at the values the even
    spacing gives them; Codex's reading extrapolated from the last label. The two differ by at most 0.082 in (2.08 mm,
    at 9 in on Fig. 2-34) and 0.30 lb (1.3 N, at 300 lb on Fig. 2-45), and the records use the anchored lines
    (`qa/curves-s2-b1/review.md`, `qa/curves-s2-b2/review.md`). On Fig. 2-32 no plotted line reaches them: the
    authors' fit line ends at about 8.5 in (216 mm), before the last labeled line at 9 in, and only the printed
    annotations (the slope label and the bearing-capacity arithmetic) extend farther.

    *Where it stands.* Decided: the anchored lines belong to the canonical reading, which on these figures holds more
    verified grid lines (`docs/CURVE-READING.md`, section 4). Open: whether the drafting is even there.

## The audit

16. **Which checked points have only one human reviewer's answer?**

    *Why it matters.* `audited` and `confirmed` need two human reviewers' ok; a point with one answer keeps its earlier
    status.

    *What is known.* Each sampled point is meant to get two answers. In version 1.0.0, 567 of the 1,838 points that
    human reviewers had checked had one answer only; such a point's note in `observations.csv` reads `audit: single (...)`,
    and `qa/audits.csv` holds one row for the point. Wave 7, with no answers in version 1.0.0, gives each chunk of the
    grain-size charts and of the newest test families (the figures named in item 17) to one human reviewer by design (D-050).

    *Where it stands.* Waiting for second answers in later versions (D-049, D-050). Until then such a point counts as
    checked by one person, and later waves go out without waiting for the missing answers (D-033).

17. **Which points has no person checked?**

    *Why it matters.* An unchecked point rests on the AI readings and the reading rules alone.

    *What is known.* Each figure is sampled once, by the first wave that reaches it: the points where the two AI
    readings differ most, every `resolved`, `one-sided` and `pending-review` point, up to 10 `one-sided-verified`
    points, and `agreed` points in a number that grows with the square root of the figure's point count (the rule in
    full: "Reviewer audits" in `docs/DATA-ORGANIZATION.md`, shown on the Methods page of the website). Feature points
    (799 of the data set's 11,688 points) are never sampled. A point that took its status after its figure was sampled
    is not in the sample: 534 `one-sided` points took that status after waves 1 and 2 had sampled their figures, most
    through the off-ink check (item 1). In version 1.0.0 no human reviewer had yet answered on the grain-size charts of
    Appendix A, the dynamic penetrometer test (DPT) traces (Fig. 2-54), the impact tests (Figs. 4-19, 4-20) or the
    model drops (Figs. 5-24, 5-25, 5-31, 5-32), together 2,383 points, and part of wave 6 had not come back. By the
    status the AI readings gave them, the points with at least one human reviewer's answer are 1,375 of 9,461 `agreed`, 298 of
    1,148 `one-sided-verified`, 111 of 217 `resolved`, 45 of 836 `one-sided` and 12 of 26 `pending-review`: 1,841
    points. For 3 of the 111 `resolved` points the answers concern an earlier AI reading that a later decision
    replaced, so they are noted and not applied; the other 1,838 are the checked points of item 16. No table cell has
    been audited.

    *Where it stands.* Waiting: the unsampled figures are in the audit plan for later versions (D-049, D-050).

## Scope

18. **Which parts of the report are not yet in the data set?**

    *Why it matters.* A test family missing from the data set may simply not be read yet.

    *What is known.* All 149 records of Volume II (Appendices A to C) have data; of the 199 of Volume I, 46 have data
    and 153 are indexed only. Read in Volume I, Section II: the ten load-penetration figures 2-29, 2-32 to 2-34, 2-42,
    2-44 and 2-45 to 2-48, and the three dynamic penetrometer test (DPT) traces of Fig. 2-54. Not read in Section II:
    the other load-penetration figures (among them the rate series of Figs. 2-40, 2-41 and 2-43), the pressure
    parameter plots (Figs. 2-36 to 2-39, 2-49, 2-50), the drag coefficient plot (Fig. 2-51), the DPT correlations
    (Figs. 2-52, 2-55), the grain-size curves of the drag soils (Figs. 2-56 to 2-58), the density control figures
    (Figs. 2-17, 2-60), and Tables 1-1, 2-1 and 2-2 (Table 2-3 is in `data/materials/`). Read in Sections III to V:
    three impact tests (Figs. 4-19, 4-20), the model drops NASA Tests No. 1 and 2 (Figs. 5-24, 5-25, 5-31, 5-32), and
    the run tables of Fig. 4-6a (drag) and Table 5-T3 (model drop); the other impact and drag records are indexed
    only.

    *Where it stands.* Waiting for later versions (D-049).

19. **Which other sources are acquired but not yet records?**

    *Why it matters.* A user looking for lunar surface measurements will not find them in version 1.0.0.

    *What is known.* The Apollo 15 and 16 penetrometer tables, the two WES M-71-10 reports (U.S. Army Engineer
    Waterways Experiment Station, on Lunar Roving Vehicle wheels in a lunar soil simulant) and a McDonnell Douglas
    report of 1970 (NASA CR-66914, a soil model with almost no test data) are acquired and registered
    (`sources/register.csv`) but not turned into records. Eleven further sources are located in an archive, not
    downloaded, and screened as worth acquiring with a caveat (verdict `acquire-with-caveat`).

    *Where it stands.* Waiting: each of the eleven needs a download and a rights decision.

20. **Will data on later lunar soil simulants (GRC-1, JSC-1A and their successors) enter the data set?**

    *Why it matters.* Many current tests use these simulants rather than the 1968 soils.

    *What is known.* Version 1.0.0 holds data from the 1968 report only.

    *Where it stands.* Open (D-015).

## Points counted twice

21. **Should a curve end that both AI readings recorded be kept once instead of twice?**

    *Why it matters.* The duplicate's value is right, but the end counts twice, for example in a fit.

    *What is known.* Where the other AI reading's last (or first) sample lies just beyond the end of the canonical
    reading's trace, the comparison keeps that sample as a point of its own. The sample counts as a duplicate of the
    end when, on each axis, the two points differ by no more than the sum of the two readings' reading bounds on that
    axis; a duplicate is not always close on the page (one pair on the curve of LPT No. 53, Fig. 2-32, is about 51
    pixels apart). A rule that drops such a duplicate (`tools/diff_curves.py --end-dedup`) is applied to the DPT
    traces (Fig. 2-54) and the model drops (Figs. 5-24, 5-25, 5-31, 5-32). On the figures read before the rule existed
    (2026-11-19) it would remove 193 points: 159 `one-sided-verified` and 34 `one-sided`.

    *Where it stands.* Open: whether to apply the rule to those records, some of whose points the human reviewers have
    audited.

## Two printed values for one quantity

22. **Is the horizontal touchdown velocity of NASA Test No. 2 of the 1/6-scale Lunar Module (LM) model 83.5 in./sec.
    (Table 5-T3) or 83.75 in./sec. (inset of Fig. 5-32), and how were the printed touchdown velocities obtained?**

    *Why it matters.* A virtual experiment of these drops starts from the touchdown velocity.

    *What is known.* NASA Tests No. 1 and 2 are Bendix drops 10 and 11 of the model onto loose RS soil (records
    `b68-mdrop-10` and `b68-mdrop-11`). Table 5-T3 (Vol. I, printed 5-45, PDF 325) gives the velocities of eight
    drops, Tests No. 1 to 8, four vertical and four angled; its rows are in the records `b68-mdrop-t5-3-rs` (six drops
    on RS soil) and `b68-mdrop-t5-3-ss` (two on SS, white silica sand). The inset of the strut-load figure of each of
    the two NASA tests prints the velocities with one more digit. For Test No. 1 (Fig. 5-25, printed 5-50, PDF 330)
    the vertical velocity, -114.93 in./sec., rounds to the table's -114.9 (-2.918 m/s). For Test No. 2 (Fig. 5-32,
    printed 5-57, PDF 337, a degraded scan) the vertical velocity, -60.55 in./sec., agrees with the table's -60.5
    within rounding, but the horizontal velocity, 83.75 in./sec., does not round to the table's 83.5 (2.121 m/s). The
    report says the velocities "were calculated based on the exact time interval between the instant of model release
    to the instant of ground contact" (printed 5-44, PDF 324) and gives no formula. The maintainers' arithmetic
    (`qa/tables-s5-b1/arithmetic.md`) compares each printed vertical speed with a free fall from rest over the printed
    release-to-touchdown time: three or four of the four vertical drops fit, depending on whether g is the report's
    32.2 ft/s^2 (glossary, printed 2-2, PDF 27) or standard gravity, and at most one of the four angled drops; a fit
    shows consistency, not the method.

    *Where it stands.* Open: which horizontal velocity of Test No. 2 is right, and how the velocities of the angled
    drops were obtained. The records hold both printed values with their sources; which one a simulation starts from
    is a study's choice.

## How to help

Anyone who can answer an item is welcome to open an issue or a pull request in the repository, or to write to the
maintainers.

a. Name the item by its number and send what was found, with the report's printed or PDF page, the figure, and the
   value as printed or its pixel position on the scan, so that it can enter the record with a citation like every
   other number here.
b. A printed copy of AM-68-1 (Bendix, 1968, both volumes), or a scan at 300 dpi or better, would settle item 6 and
   could help items 2, 4 and 22, where the scan is the obstacle.
c. Anyone who took part in the 1968 tests (at Bendix, or the direct shear tests at the University of Notre Dame) or in
   drawing their figures, or who knows who did, can help with items 3 and 9.
