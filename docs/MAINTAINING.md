# Maintaining the data set

This document is for the people and AI agents who change the Terramechanics Reference Data set: how a source enters
the register, which working files a reading batch keeps under `qa/`, how the student audit runs, the rules of the
website, and the order in which the tools rebuild the files. The files themselves, their columns, identifiers, units
and status words are described in `docs/DATA-ORGANIZATION.md`, whose "Terms used here" section defines the words used
here (report, record, batch, AI reading, submission, canonical reading, decision, reading bound). This document is not
shown on the website. The AI agents' own working records (plans, run folders, consultation records) are in
`.agent-related/`, which git does not track.

Two rules hold for every change. Nothing in `data/` is edited by hand: a change goes into an extraction or a tool, and
the tool regenerates the file. A change to a file layout, a column or a vocabulary updates
`docs/DATA-ORGANIZATION.md` in the same commit; a change to a procedure, a hand-written input or a website rule updates
this document in the same commit.

## Acquiring a source

A lead (a candidate source, listed in `sources/leads.csv`) moves into the register `sources/register.csv` through a
screening batch, in two steps:

1. `tools/promote_leads.py <screened.csv> <leads.csv> <register.csv> --agent <who> --date <when>`
   writes one `located` row per screened lead: the identity fields as the screening confirmed or
   corrected them against the archive record, the lead's relation to the Bendix study, and in
   `notes` the screening verdict (`acquire | acquire-with-caveat | lead-only`) with the setup and
   text-layer assessment (whether the PDF carries a usable text layer, or only scanned images).
2. `tools/acquire_source.py <source_id> <url>... [--crawl] --date <when>` downloads the files into
   `nasa-reports/<source_id>/` (a Planetary Data System bundle is crawled from its directory
   listing, keeping its relative paths), writes the SHA-256 digests, page counts and local path
   into the row and sets the status to `acquired`. A later run of `promote_leads.py` keeps these
   fields.

A single file's digest goes in the row. A bundle gets `nasa-reports/<source_id>/SHA256SUMS.txt`
(one line per file) and the row holds the digest of that manifest. Videos and high-resolution
scans inside a bundle are not tracked by git (`.gitignore`) but are in the manifest, so the
acquisition can be repeated and checked. The screening submission lives under
`extractions/<agent>/leads-screen-b<n>/`, its review in `qa/leads-screen-b<n>/review.md`.

## Adding a source to the data set

A source is any document whose test data enter the data set: a report, a published paper, a thesis, or data that a
contributor supplies. Adding one, for example a paper found in the literature:

1. **Register row.** Add the paper to `sources/register.csv` (status `acquired` once the file is in hand), with its
   bibliographic fields, its rights evidence and its checksum (`tools/acquire_source.py`, or by hand for a file
   obtained otherwise).
2. **Website columns.** Fill `work_id`, `kind`, `work_label`, `work_citation`, `doi`, `volume_label`, `scope`, `locator`,
   `method`, `page_images`, `data_license`, `contributor` and `first_version` (docs/DATA-ORGANIZATION.md, "Source register: the website
   columns"). For a copyrighted paper, `page_images` is `no`.
3. **BibTeX.** Write `sources/bib/<work_id>.bib`.
4. **Records.** Add one row per physical test to `data/experiments/index.csv` with the new `source_id`, and the data
   files of each record, by the method named in `method` (the two-reading method for a scanned report; a checked
   transcription or the contributor's files otherwise).
5. **Build.** `tools/build_site.py` names the source on every record page and lists it on the Sources page and in
   the home page's table from the register.

Limit: the register removes the source's name from the code, not the 1968 report's structure. The figures index
(`corpus/1968/`, `corpus/1968-vol2/`), the soil table (`data/materials/materials.csv`) and the record pages still
assume that report's layout, so a source of another shape also needs work in the generator.

## Files of a curve batch

A curve batch is a batch whose figures are read point by point into `observations.csv` (batch names starting with
`curves-`).

**Written by tools, never edited:**

1. `tools/reconcile_curves.py <batch>` re-derives each submission (D-025) into
   `qa/<batch>/rederived/<reader>/<figure>/points-p<n>-native.csv` (the reader's pixels on its piecewise map, with
   `cal_model`) and, in the same folder, `cal-p<n>/` (`calibration.json` as submitted, `anchors.csv` with any
   recovered line, and `knots.json`: per axis the lines used, their tilt, location error and distances from the ink,
   and the lines rejected with the reason). It also writes `qa/<batch>/calibration-sensitivity.md` (affine against
   piecewise values per canonical series). Before 2026-10-14 (D-025) a reading bound was the pixel bound times the
   local scale of the axis (the plotted value per pixel at the point), plus the calibration residual (the misfit of
   one affine map from pixels to values, fitted to the whole grid of the panel); every record of version 1.0.0 was
   re-derived under the later rule.
2. `qa/<batch>/canonical-<figure>-p<n>.csv` and `qa/<batch>/canonical.csv`, the canonical points: the point's columns
   as read (`figure_id` to `cal_model`), then `status`, `source`, `other_x_native`, `other_y_native`,
   `decision_note`, `other_pixel_u`, `other_pixel_v`. The last two, added 2026-11-18, give the other reading's place
   on the page, which audit packets draw.
3. `qa/<batch>/ink-checks.csv`, written by `tools/check_trace_ink.py` (D-031; columns figure_id, panel, reader,
   series_id, point_kind, sequence, pixel_u, pixel_v, verdict `eligible | excluded | review`, line_ink_px, symbol,
   reason, image_sha, params). This is the off-ink check: a trace sample with no ink of its own line within 2 px is
   excluded. `tools/reconcile_curves.py` reads the file by default since 2026-10-30 (D-032): a sample of either
   reading marked `excluded` leaves the comparison as a hand exclusion would, its note starts with `D-031 ink check`,
   and the diff report lists every hand decision it overrides. `review` samples stay.

**The decisions files.** A curve batch's per-point decisions are in `qa/<batch>/decisions-<figure>-p<n>.csv`, one
file per figure and panel (the pilot batch's files were renamed to this pattern on 2026-10-14), with the columns
`panel, series_id, point_kind, sequence, source, status, use, note`. A row names one point of one AI reading; `source`
names the reading, and an empty `source` means the canonical reading. `status` is the point's new status: `resolved`,
`one-sided-verified`, `pending-review`, or `excluded`, which drops the point (for example an interpolation across a
visible gap in the drawn line, which is an estimate and not a reading). `use` says which value the point keeps:

1. Empty: the value of the reading the row names.
2. `claude` or `codex`, the other reading: that reading's value replaces the canonical one. For a trace sample the
   value is interpolated on the other reading's trace, and `source` becomes `<reader>-interp`.
3. `span` (2026-10-27, D-030): the value stays, and its reading bounds widen to take in the other reading's value
   and bound. It is used for a point on which neither reading could be shown to be right, and for a peak on a flat
   crest, where the peak's time is not well defined and serves only to locate the peak. The widened bound is rounded
   up to the printed precision of the bound columns (from 2026-11-19).

`tools/build_observations.py` appends the decision note to the point's `note` after ` | decision: `.

**Blind adjudication.** Many decision rows come from a blind adjudication: two AI adjudicators, a new session of
Claude and a new session of Codex, judged the disputed points on the scan without knowing which reading was which.
The round's apply script (in the round's folder `qa/adjudication-<date>/`) writes the decision rows from their
answers and from the key that maps the neutral labels back to the readings. For a run of trace samples an
adjudicator may answer `some` (some samples are off the drawn line) and list the off-line samples in a comment. Those
samples are taken from the round's `off-lists.csv`, never from the comment text: two independent transcriptions of
each comment, made by Claude and Codex and diffed, give each sample a verdict (columns item, adjudicator, sample_px,
verdict `off`, `on` or `unclear`). An `unclear` sample stays undecided (D-039).

**Inputs written by hand,** besides the decisions files:

1. `qa/<batch>/overlays.csv`: one row per figure panel (`figure_id, panel, image, box, points_a, points_b, name`;
   `points_a` is Claude's points file, `points_b` Codex's), with optional `cal_a`, `cal_b` (a reading's calibration
   directory when it is not `cal-p<n>` next to its points file) and the comparison settings documented in
   `tools/reconcile_curves.py`.
2. `qa/<batch>/series-map.csv` (the record each plotted series belongs to) and `qa/<batch>/panel-map.csv` (each
   panel's quantities and units; `record_panel`, `relation` and `note` when needed; a `figure_id` column when a
   batch's figures differ in units).
3. `qa/<batch>/knots.csv` (figure_id, panel, reader, x_value, y_value, u, v, x_source, y_source, note): a line a
   reader left out, measured on the page (a recovered line).
4. `qa/<batch>/feature-roles.csv` (figure_id, panel, reader, series_id, sequence, submitted_role, role, reason; from
   batch curves-s5-b1, 2026-11-19): a feature whose note names its role by another convention than the batch's
   (there, a compression panel's peaks and minima named by the curve as drawn instead of by the signed value).
   `tools/reconcile_curves.py` checks every row against the submissions before writing anything and stops on any
   failure: the figure, panel and reader must exist; `role` and `submitted_role` must be two different words of the
   five role words `knee, minimum` (one role, written with a comma), `knee`, `peak`, `first` and `last`; there is one
   row per feature; and the submitted note opens with exactly `submitted_role`. The tool then writes the rederived
   note as `<role> (role renamed by qa/<batch>/feature-roles.csv; submitted note: <the note verbatim>)`, so that the
   two readings pair by role. The submission is not touched.
5. `qa/<batch>/breaks.csv`, written during the batch's review: the explicit breaks of a drawn line, where the scan
   has no ink and both AI readings stopped (the dropout on Fig. 4-20). Columns: figure_id, panel (the figure's
   panel), series_id, after and before (written `source|sequence`; two consecutive trace samples of the series in
   drawing order), the optional `gap_u1`, `gap_v1`, `gap_u2`, `gap_v2` (from batch curves-s5-b1: the pixel positions
   of the gap's two ends on the page), and reason. `series.json` carries each break under `breaks`. The comparison
   does not interpolate the non-canonical reading across a break (from 2026-11-19): `tools/reconcile_curves.py` maps
   the gap's ends on each reading's own calibration and passes the spans to `tools/diff_curves.py --break-a`,
   `--break-b`; for a break without pixels it passes the span between the two named samples, `--break`. A sample
   beside a break is compared with the other reading's nearest sample on an intact stretch, within both bounds,
   never through the break.

**Log and reciprocal axes (D-027).** A calibration of a log or reciprocal axis records `x_transform` or `y_transform`
(`log10`, `reciprocal`; absent means linear) in `calibration.json` and `knots.json`. Its anchors keep the printed
values, while `ax`, `ay` (the fitted scale factors of the map), the residuals and `x_per_px`, `y_per_px` are in the
plotting coordinate q = T(value). The tools count the points whose two halves of the interval mapped back from q
differ by more than 10 percent.

## Figures index: how it is built

Where the two inventory submissions used different ids, `qa/<batch>/id-aliases.json` maps the first submission's
(Claude's) ids to those of the index before the comparison (recorded in the sidecar); an alias `<id>@<pdf_page>`
separates the pages of a submission that gave several pages one id. `qa/inventory-s6-b1/corrections.csv`, like
`qa/inventory-vol2-b1/corrections.csv`, changes cells both inventories agreed on, each with its page evidence; a
changed row has the status `resolved`. A one-sided row enters through `qa/<batch>/row-decisions.csv` (id, decision,
status, note saying how the row was verified against the page image). Batch `inventory-s3s5-b1` (2026-11-19, D-050)
appended Section III, Section IV to Fig. 4-22 and Section V to Fig. 5-39; batch `inventory-s6-b1` (2026-11-20, D-050)
the rest of Section V and Section VI.

## Student audit: working detail

The audit runs in waves, each one round of packets to the student reviewers with one deadline. A wave's sample is cut
into chunks of about 60 points, one packet each. In waves 1 to 6 each chunk of new points goes to two reviewers, who
check each point against the scan; a second-review chunk gives an earlier chunk's points that lack a second answer
(the partner left, or a return was declined) to one more reviewer. Wave 7 (D-050) gives the grain-size curves and the
dynamic test families (footpad impact, model drop and dynamic penetrometer records) one reviewer per chunk; their
second reviews follow in a later wave and a later version of the data set. Each reviewer's chunks are lettered in
the order the reviewer received them, and the letters continue across waves.

Every chunk also carries seeded attention checks whose answers are known. A return that misses one is recorded only
if the project lead accepts it; a
declined return is never recorded, and its points go to another reviewer in a later wave. An answer a reviewer could
not give fairly (for example on a figure the packet showed upside down) is listed in `qa/audits/voided.csv`: the
reviewer's row in `qa/audits.csv` keeps only the part of the answer that stands (column `position`), and the voided
question is asked again of another reviewer in a later wave. The blind adjudication on the scan (D-023) is to take
every point with two or more reviews that is not confirmed, and every point a single reviewer marked as a problem;
some of these points still await it. A point with one review that is not a problem waits for its second review.

The working files of the audit are under `qa/audits/`: `reviewers.csv`, `assignments.csv` (chunks, pairs,
deadlines), `sample.csv`, `keys/` (answer keys, never sent), `table-controls.csv`, `returns/`, `returns-log.csv`,
`voided.csv`, `withdrawn.csv`, `status.md`, `reports/` and `digests/`; the answers themselves are in `qa/audits.csv`.
The public copy keeps only `qa/audits.csv` and `qa/audits/voided.csv`. The program's manual (`docs/audit/README.md`),
its packet tool (`tools/make_audit_packet.py`) and its answer keys stay out of the public copy while the audit runs.
The manual lists the files under `qa/audits/` and their columns, among
them the reviewer's `left` date in `reviewers.csv`, the `repeats` column of `assignments.csv` (a second-review chunk,
one reviewer, D-037) and the controls vocabulary of `returns-log.csv` (`passed | accepted | missed | declined`).
`table-controls.csv` holds the seeded control questions that the `plan` step of `tools/make_audit_packet.py`
chooses for chunks of table cells; it is never sent to a reviewer, and it is absent until such chunks exist.

`qa/<batch>/audit-meta.json` carries, per figure, what a reviewer is told about the figure: the series labels and
symbols, panel names and axis types, rotation, a short hint on reading the legend, and the notes that the packet's
`about-the-figures.txt` shows. The packet tool drafts it from the batch's maps and the figures index, and it is then
edited by hand. A table batch (one with `agreed.csv` and no `canonical.csv`) has a hand-written `audit-meta.json`
(kind `table`: the page image, its rotation, the key column, every printed column with its heading, aliases by which
the readers' notes name a column, and the arithmetic checks and verdicts that flag a column, `check_columns` and
`flag_verdicts`) and `qa/<batch>/cell-layout.csv`, written by `tools/locate_table_cells.py`: one row per box
(`figure_id`, `key`, `column`, `role` cell, key or header, `x0 y0 x1 y1` in the upright, straightened frame, `u v`
the center on the scan, `bu bv` half its size there, `deskew_deg`), so a packet can show a reviewer the cell, its row
key and its column heading.

## Website (`site/`)

The website is a Quarto website that `tools/build_site.py` generates from the repository's files (decided
2026-10-07, D-012 to D-014 in `docs/decisions.csv`). Rules:

1. **Every web page is generated; no fact is typed into a page.** `tools/build_site.py` writes every `.qmd` file
   under `site/`, the pages that show a repository document (such as `docs/DATA-ORGANIZATION.md`) included. The
   source of each page ends with a note for the maintainers that names the page's input files and the command that
   regenerates it. The note is an HTML comment, so a reader of the website does not see it (on every page since
   2026-11-28; until then it was visible outside `PILOT_PAGES`, rule 9). The generated `.qmd` files are committed,
   so that a change in what the website says appears in `git diff` beside the data change that caused it.
2. **The generator is deterministic** (sorted keys, fixed formatting, LF, UTF-8) and writes nothing time- or
   commit-dependent into a page body. `python tools/build_site.py --check` generates every page into a temporary
   folder and compares each with `site/` byte for byte; any difference, a missing page, or a `.qmd` under `site/`
   that the script did not write (names starting with `_` excepted) fails the check, so hand edits cannot survive a
   build. The build and the check both stop when the image cache under `work/site-cache/` is incomplete, since the
   pages would silently lose their image links (`--allow-missing-images` overrides this, for a trial).
3. **Rendering.** `tools/render_site.py` runs the generator, writes the footer `site/_footer.html` (repository
   revision, a flag for uncommitted changes, render date) and the recent-changes list `site/_changes.md` (the 12
   latest commits, from `git log`), both ignored by git, runs `quarto render site` (or `--preview`), and copies the
   data files the pages link into `site/_site/files/`. `site/_site/` and `site/.quarto/` are build outputs and are
   not tracked. The public release (`tools/make_public_release.py --render`) writes its own footer and takes the
   recent changes from `CHANGELOG.md`, since old commit subjects name the student reviewers. Do not leave
   `--preview` running while `build_site.py` rewrites the sources: on 2026-11-19 it rendered changed pages beside
   their sources (193 stray files under `site/`). To look at the website, render it and serve `site/_site/` as
   static files.
4. **After every change that affects pages, the rendered pages are visited before the work is called done**
   (2026-11-19, Dan Negrut, the project lead). `python tools/check_site_layout.py --shots` loads every rendered page
   in headless Edge at 1280 px and 390 px wide and reports any table that crosses the "On this page" column, reaches
   past the text column, is wider than the column without a scrolling box, is clipped by a box that does not scroll,
   or squeezes a cell narrower than 7 em to 6 lines or more, and any page that scrolls sideways or is empty. It exits
   1 on any of these. With `--shots` it also saves screenshots of one page of each kind (`work/site-check/shots/`),
   which whoever made the change looks at by eye.
5. **Every table goes in a box that scrolls sideways** (`site/table-wrap.lua`, a Pandoc filter, so the pages
   copied from `docs/` are covered too; Quarto's listing tables scroll by `site/site.css`). The same filter sets each
   table's column widths from its content, the same in every browser. A column's share is its preferred width in
   characters: its longest cell, capped at 28 so long text wraps, never less than its longest unbreakable piece. The
   table is as wide as the text column, or wider, scrolling in its box, when the columns do not fit side by side at
   their least widths: the longest unbreakable piece, and on a phone also the longest cell up to 20 characters, so
   that a text column scrolls rather than wrapping to a word per line. Pandoc's equal widths from the dashes of a
   pipe table stay off (`tbl-colwidths: false`); the virtual experiment card keeps its own widths. A long code with
   no spaces in a plain-text cell gets line-break opportunities after `_`, `;` and `,` (`table()` in
   `tools/build_site.py`). (2026-11-20, Dan's look at the Materials page: left to the browser, a short column could
   be as wide as a text column.)
6. **Every factual display carries its provenance and a status.** A missing value is written as `not reported`,
   `not yet extracted`, `unreadable`, `conflicting evidence` or `not applicable` (defined in the Glossary), never
   as a blank or a zero. Counts that measure different things (indexed records, single tests, complete setups,
   extracted series, recorded audits) are shown separately, on the Project records page.
7. **A record page carries only what a user of the data needs.** Every record page but the pilot's holds, in this
   order: (a) a descriptive title and an opening paragraph: what the record is, the soil, the report; (b) buttons to
   download the data file and to go to the setup table; (c) one note on trust and completeness: for points read off
   a figure, who read them (two AI systems, Claude and Codex, independently), how many CSV rows the two AI readings
   matched on, and how many rows students checked and confirmed, with links to the Glossary's status words and to
   the provenance page; for a printed table of runs, the same for its cells; on every record page, the setup
   quantities the report does not give; (d) the data: the plot in SI units, with the other records read off the same
   figure in gray; the curve's key values (such as its highest point); what one row of the data file holds (the
   Download page describes the other columns once, for every record); the median reading bounds; a link to the scan
   check on the Figures page; (e) the setup table, "Reproduce this test": value in SI units, value as printed, where
   in the report; rows by kind and test type; a missing quantity shown as missing; an inference (a soil number
   matched by this data set) said to be one; (f) the family (when there is one), the source pages, and how to cite
   the record: the version of the data set (full reference under "How to cite" on the About page), the record id and
   the source.

   Conventions (Dan, 2026-11-20): the bounds line says "reading bounds" (the precision of our reading of the
   figure, not the test's uncertainty); a dimensionless value is written without a unit, and a percent stored
   as a fraction is shown in percent; gravity is the report's value for Earth, 32.2 ft/s^2 (9.81456 m/s^2;
   glossary, printed 2-2, PDF 27), on every record page except grain size analyses (until 2026-11-20 the pages
   said, wrongly, that the report does not state it). Every record plot is drawn as the pilot's was
   (`tools/figures/plot_observations.py --readable`; Dan, 2026-11-21): an SI prefix that keeps the tick labels short
   (mm, kPa, MPa for a modulus, kN/m^3), a long axis title wrapped onto two lines, the title in words, and no
   caption in the image, since the page's caption says what the markers and error bars mean. Everything written for
   the maintainers (index-row reconciliation, point status counts, calibration residuals, the agents' notes, audit
   status) is on the record's provenance page `review/<record>.qmd`, linked from the record page (D-019,
   2026-10-08).
8. **The decision log** is `docs/decisions.csv` (id, date, question, options, decision, who, note); an empty
   `decision` means the question is open. Ids are stable (`D-001`, ...). The public release carries a curated log
   under the same ids, with the columns id, date, question, options and decision (D-052). Its source is
   `docs/decisions-public.csv` (id, publish, question, options, decision), one row per decision: `publish` is
   `as-is` (the other fields empty) or `edited` (each field gives its public text, or `=` to keep the original).
   Edited decisions leave out the people and the logistics of the review. `tools/make_public_release.py` builds the
   log and refuses a decision with no row, a doubled id, a row of the wrong width, a `publish` word other than these
   two, an `as-is` row with text, an `edited` row with an empty field or with `=` in every field, and a release
   that cites a decision id the public log lacks. Whether each decision still applies is a website input kept apart
   from the log, `docs/decision-status.csv` (id, status, detail), one row per decision: `status` is `in force`,
   `amended`, `superseded`, `historical`, `moved out` (simulation work, D-046) or `open`, and `detail` names the later
   decision and the part it changes ("by D-058 (...)"). The Decisions page shows it; `tools/build_site.py` refuses a
   decision with no row or an unknown status word (2026-11-28).
   The people credited as the data set's contributors are a website input too, `docs/contributors.csv` (name, role,
   first version, in family-name order): the landing page lists them, and the release keeps their full names there
   and in that file only (`CONTRIBUTOR_FILES` in `tools/make_public_release.py`); the Zenodo record of each version
   names the same people (D-055).
9. **Reader pages** (plan v3 Part A, approved 2026-11-05: the website plan's part on reader pages) are written for a
   junior mechanical engineering undergraduate: impersonal and timeless wording, no internal words. Every code (soil,
   test, symbol) carries its definition: a span of class `term` with the definition as its title, shown on hover
   and, through `tabindex`, on tap or keyboard focus (`term()` in the generator). The build checks this only on the
   pages of `PILOT_PAGES` (home, About, Contribute, Glossary, Simulate a test, Project records, the pilot record):
   it fails (`undefined_terms()`, plan item A2.3) when such a page has a definition span whose text is not a code of
   `TERMS` or whose title is not that code's definition, or uses a code whose first use, in reading order over the
   title, the subtitle and the body (link text and image descriptions included; code spans, link targets,
   attributes and comments left out), is neither a definition span nor written in parentheses after its plain name
   (`define()`: "red scoria (RS)").

Navigation (plan v3, item A5.1): Find a test (`experiments/`), Soils (`materials/`), Simulate a test (`simulate/`),
Glossary (`glossary/`), Download (`downloads/`), About (`about/`), plus search. The footer links About, Contribute
(`contribute/`) and Project records (`records/`). Project records holds the maintainers' material, public but off
the reader's path: decisions, review, open questions, methods, insights, figures and sources (and the roadmap on
the maintainers' own build; the public release leaves it out, D-052), with the record-id policy, the coverage
matrix, the five counts, the open decisions and the recent changes. The landing page (`index.qmd`) carries the
approved wording, a "Start here" walk through one test (load-penetration test 24) from setup to citation, a counts
line generated from the data, and the soils by code and name.

Only the pilot record `PILOT_RECORD` (`b68-lpt-024`) has a page built around the virtual experiment card (below);
the other record pages follow rule 7 until the pilot is approved, then all move to the card.

### Virtual experiment card

The card of a test lists what one would need to set up the same test in a simulator (plan v3, item A3).
It is organized in groups that fit a tool test and will also fit a vehicle on terrain, so a later
kind of test fills the same groups rather than starting a new format:

| Group | Shown as | Holds, for a tool test | For a vehicle test (later) |
|---|---|---|---|
| `terrain` | Soil | the soil, its state in the test, reference properties of the soil | the same |
| `domain` | Bed | container size, the container itself, how the bed was prepared | test course, its preparation |
| `body` | Tool | tool shape and size, how it is driven | chassis, mass properties, wheels or tracks, tires, suspension |
| `motion` | Motion | start depth, rate, extent of the record | speed, slip, steering, driver inputs |
| `environment` | Environment | gravity, laboratory or field | the same (Earth or Moon) |
| `measured` | Measured quantities | what was recorded, with which instrument | the same |
| `choices` | Left to the user | each input the report does not give, with what it says around it | the same |

Each group is its own table on the page (since 2026-11-28, when the fresh page text replaced one table of
sentences), with columns Input, Entry, Mark and Source; the table of `choices` has no Mark column and names its count.
Every entry is a record with `kind`, `input` (the name of the input), `entry` (what the report gives, or for `choices`
what the report says about the input) and `where` (the citations); entries of `choices` also carry `item`, the input
as Simulate a test lists it in step 5, and some carry `key`, by which Simulate a test finds one entry. `kind` is one
of three, each shown with a visible tag:

1. `test`, tag "reported": given by the report for this test or its apparatus, or for the procedure of these tests
   in general, which the text then says.
2. `ref`, tag "soil reference": a property of the soil from another table of the report, for the soil's nominal
   state (Codex, 2026-11-05: a nominal density at one relative density must not read as the measured state of a bed
   at another).
3. `choice`, tag "left to the user": an input the report does not give, with what the report says around it.

An empty group is shown with a row *not given*, never dropped, and a row without a citation says "no source". `where printed` gives the figure, table or section with the
printed and the PDF page, as a link to the page image (`page_link()`; the images come from
`tools/render_pages.py` into the thumbnail cache, and `copy_thumbs()` reports any that is missing). A figure is
cited for a value only when it prints that value for this test: `printed_in()` looks first in the figure legend's entry
that names the test, then anywhere on the figure's page, and leaves the citation empty when no page prints it. The card is built
by `card_lpt()` in `tools/build_site.py` (load-penetration tests only) from the index row, the report's soil table (Table 2-3),
the figures index, the record's points, the page transcriptions and the report's density chart of the soil
(`DENSITY_CHART`, which has a chart for RS only). No record has a `setup.json` at version 1.0.0 (2026-11-27); once
written, `setup.json` (described under Experiments in `docs/DATA-ORGANIZATION.md`) is to carry the same groups and
kinds, as typed values with units.

## Regeneration

The tools, in an order in which each tool runs after the tools whose output it reads:

1. `tools/render_pages.py <pdf> <out_dir> --pages <list> --dpi 300` renders PDF pages to PNG images with
   Ghostscript; the images are not tracked by git.
2. `tools/page_map.py` builds the page map, overlaying `page-map-corrections.csv` (pdf_page, printed_label, note:
   labels read from the page image where OCR and inference both fail) when that file sits next to the output.
3. `tools/build_figures.py <claude.csv> <codex.csv> <resolutions.csv> <out.csv>` rebuilds a `figures.csv` from the
   two inventory submissions and the resolutions file. Volume II is one step, with `--aliases`, `--row-decisions`,
   `--corrections`, `--batch inventory-vol2-b1` and `--source` added. Volume I is built in three steps,
   so no build reads its own output: Section II into `qa/inventory-s2-b1/figures.csv` (the four positional
   arguments only); then Section III, Section IV to Fig. 4-22 and Section V to Fig. 5-39 into
   `qa/inventory-s3s5-b1/figures.csv` with
   `--base qa/inventory-s2-b1/figures.csv --aliases --row-decisions --batch inventory-s3s5-b1 --codex-model "gpt-6.2-sol high" --source`;
   then the rest of Section V and Section VI into `corpus/1968/figures.csv` with
   `--base qa/inventory-s3s5-b1/figures.csv --batch inventory-s6-b1 --codex-model "gpt-6.2-sol high" --corrections qa/inventory-s6-b1/corrections.csv --unit-codes --source`.
   The arguments of each step are in its sidecar's `submissions`, `resolutions`, `source` and `method` (the Codex
   model), the earlier steps nested under `base`.
4. `tools/build_indexes.py` rebuilds `contents.csv`, `symbols.csv`, `equations.csv` and `glossary.csv` from the
   page files.
5. `tools/build_materials.py` rebuilds `data/materials/materials.csv`; then `tools/build_specifications.py`, which
   reads it, rebuilds `data/materials/specifications.csv`.
6. `tools/build_experiments.py` rebuilds `data/experiments/index.csv`.
7. Per curve batch, `tools/reconcile_curves.py <batch>`, then `tools/build_batch_records.py <batch>`, which writes
   the records' `observations.csv` and `series.json` with the audits of `qa/audits.csv`.
8. `tools/build_run_table.py`, per printed table of runs, writes `runs.csv` and `runs.json`; it reads
   `data/experiments/index.csv` and `qa/audits.csv`. A row of Table 5-T3 without an agreed Soil stops the build
   rather than fall out of both soil-family records.
9. `tools/promote_leads.py` rebuilds the screened rows of `sources/register.csv`.
10. `tools/figures/build_plot_cache.py` (plots and overlays into `work/site-cache/`), `tools/build_site.py`, then
    `tools/render_site.py`.

Each tool is deterministic: rebuilding from the same inputs gives the same content. Some tools
(`tools/build_figures.py` among them) write CRLF line ends, which Git normalizes to LF (`.gitattributes`), so their
output equals the committed file in `git diff`, not byte for byte on disk. Before committing a rebuilt file, whoever
rebuilt it checks that `git diff` shows only the intended change; `tools/build_indexes.py`,
`tools/build_specifications.py` and `tools/build_site.py` also make the comparison themselves with `--check`.
`data/derived/` holds no file at version 1.0.0 (2026-11-27); a file placed there is to name in its sidecar the script
that rebuilds it.

The unit table of `docs/DATA-ORGANIZATION.md` copies `FACTORS` in `tools/to_si.py` (where `in` and `lbm` mean inch
and pound mass); the two must be kept identical.
