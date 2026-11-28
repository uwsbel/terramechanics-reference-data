# Data organization and conventions

This document describes the files of the Terramechanics Reference Data set: the folders, each data file's columns
and the values a column may take, the identifiers, the units, and the status words that say how each value was
checked. It is updated in the same commit as any change to a file layout, a column or a vocabulary. How the files are
rebuilt, the working files that each batch (a group of figures, tables or pages read together) keeps under `qa/`, the
details of the human audit and the rules of this website are in a separate document, `docs/MAINTAINING.md` in the
repository, which is not shown on the website. The download of version 1.0.0 predates `docs/MAINTAINING.md`; in that
download, the same instructions are part of `docs/DATA-ORGANIZATION.md`.

## Purpose, in one paragraph

This repository recovers physical soil-test data from Apollo-era NASA contractor reports, read from scanned pages
into machine-readable files in SI units. With each value the files record where in the report the value came from
and how precisely the value could be read from the page (its reading bound, defined below). The experimental
uncertainty is known only where the report shows repeat tests. The aim is that anyone with a simulator can set up
these tests as virtual experiments, as far as the recorded setup allows, and judge the simulator against the
measurements. The first such use is the evaluation of Project Chrono's soil models, in separate repositories since
2026-11-18 (project decision D-046; "Terms used here" explains the numbers). The page transcriptions and indexes under `corpus/` also let an AI agent answer questions from
the report with page citations.

## Where to find what

1. **The list of all records**: `data/experiments/index.csv`, one row per record (a test, a series of tests or a
   printed value), with the setup quantities as printed in the report (inches, pounds per cubic foot).
2. **Points read off a figure**, in SI: `data/experiments/<record id>/observations.csv`, with `series.json` beside it
   for the units and conversion factors of each panel (one set of axes of a figure). 192 records have such points at version 1.0.0.
3. **Runs of a printed table of runs**, in SI: `data/experiments/<record id>/runs.csv`, with `runs.json`. Three
   records have such runs at version 1.0.0; version 1.1.0 adds the seven WES wheel tables (records `wes1-*` and
   `wes2-*`).
4. **The test soils**, in SI: `data/materials/materials.csv` (Table 2-3 of Volume I) and
   `data/materials/specifications.csv` (the soil specifications of Volume II, Appendix A); for the WES wheel tests,
   `data/materials/wes-soil-conditions.csv` (Table 1 of WES Report 2).
5. **The setup of a test in SI** (bed, penetrator, rate, gravity): no single data file holds it at version 1.0.0.
   For the three records with runs, `runs.csv` gives some setup fields of each run in SI, such as the bed's relative
   density, unit weight and bulk density. The web page of each record assembles the setup in SI where the report
   gives it, in its table "Reproduce this test" (on the web page of the pilot record `b68-lpt-024`, the table
   "Virtual experiment card"); `tools/build_site.py` computes that table from the row of `index.csv`, the soil tables and the page
   transcriptions. A per-record file `setup.json` is planned to hold the setup in SI; no record has one at version
   1.0.0.
6. **The report itself**: page transcriptions under `corpus/`, and the scanned PDF files, which the public copy links
   rather than copies (see Folder layout).

## Terms used here

1. **report**: the 1968 report "Lunar Module Soil Mechanics Study", AM-68-1, Volumes I and II, written by the Bendix
   Corporation (Energy Controls Division) for NASA (`bendix-1968-vol1` and `bendix-1968-vol2` in
   `sources/register.csv`), unless another source is named. LM stands for the Apollo Lunar Module. A page of the
   report is a "printed page" (the number printed on it, such as 2-35) or a "PDF page" (its place in the PDF file;
   see Page identity); a "web page" is a page of this website.
2. **record**: one entry of the data set, that is, one row of `data/experiments/index.csv`, with its record id
   (column `experiment_id`; the file and folder names say "experiment" for the same thing) and its own web page. In
   the record id `b68-lpt-024`, `b68` stands for the 1968 Bendix report and `lpt-024` for load-penetration test
   No. 24. The column `kind` says what a record is; kind `single` is one physical test.
3. **AI reading**: the set of values that one AI system, Claude (made by Anthropic) or Codex (made by OpenAI), read
   from the report for one batch without seeing the other system's result; for a figure, the points that one system
   read off it. "The other reading" is the other system's AI reading of the same figure or table. The files name the
   two systems `claude` and `codex`, and call each one an "agent" or a "reader".
4. **submission**: the files one AI system delivered for one batch, kept unchanged under
   `extractions/<agent>/<batch>/`; a correction goes into a later batch. An **inventory** is a submission that lists
   the report's figures and tables (for the figures index) or its tests (for `index.csv`).
5. **batch**: a group of figures, tables or pages read together, with its own folder under `extractions/` and `qa/`.
   A batch name says what was read, where, and which batch of that kind it is: `curves-s2-b3` is the third batch of
   points read off figures (`curves`) of Section II of Volume I (`s2`), and holds Figs. 2-42 and 2-44. The first part
   is `pages` (page transcriptions), `inventory` (the figures index), `experiments` (rows of `index.csv`), `curves`
   (points off figures), `tables` (runs of printed tables), `materials` (Table 2-3) or `leads-screen` (candidate
   sources). The middle part names the part of the report: `s2`, `s3s5`, `s4`, `s5`, `s6` for sections of Volume I;
   `vol2`, `vol2ab`, `vol2c`, `vol2-ab`, `appa`, `appb`, `appc` for Volume II or its Appendices A, B and C; `drag` and
   `t5-3` for the drag tables and Table 5-T3. `materials-b1` has no middle part (it read one table). In the batches
   `pages-pilot-b1` and `curves-pilot-b1` the word `pilot` replaces the middle part; `curves-pilot-b1` read Fig. C-1B
   of Volume II, the first figure read. Three folders of `qa/` are not batches: `qa/specifications/` (a report of
   `tools/build_specifications.py`), `qa/adjudication-<date>/` (one round of blind adjudication, defined under
   `observations.csv`) and `qa/audits/` (the human audit).
6. **canonical reading**: for each panel of a figure (one set of axes), the AI reading whose points
   `tools/diff_curves.py` keeps, whether the two readings agree on a point or not. The other reading's value replaces
   a canonical point only where a settlement says so, and points that only the other reading holds are added. The rule
   that chooses the canonical reading is given under `series.json` below.
7. **decision**: either the recorded settlement of one disagreement between the two AI readings (a row of a batch's
   decisions file, `qa/<batch>/decisions*.csv`; called a settlement below) or a project decision `D-nnn` of
   `docs/decisions.csv`. This document cites project decisions by number, as in D-025; the Decisions web page lists
   them. A row decision is a settlement that keeps or drops a whole row that only one AI system listed.
8. **reading bound**: a half-width (plus or minus): how precisely a value could be read off the printed figure, not
   the uncertainty of the experiment (`observations.csv` columns `x_read_bound`, `y_read_bound` in the units of the
   plot, `x_bound_si`, `y_bound_si` in SI).
9. **status**: the word in a row's `status` column. The same word can mean different things in different files; the
   next section lists every status column.
10. **sidecar**: a JSON file beside a CSV file with the same base name (`index.json` beside `index.csv`), which
    records the units, the conversion factors, the rules applied and the status of each cell.
11. **human reviewers**: the four human reviewers who check a sample of the values against the scanned page (the audit).
    The public copy names each by a code, R1 to R4. The audit cuts its sample into chunks of about 60 points; each
    reviewer of a chunk receives the chunk as a packet, and each reviewer's packets are lettered A, B, C and so on. **The project lead** is Dan Negrut, who decides the questions the
    two AI systems leave open.
12. **repository** and **public copy**: the repository is the full set of files kept in git by the project; the public
    copy is the file tree published for each version of the data set, which leaves out some working files (Folder
    layout says which).

## Status words, file by file

A status word belongs to its file. In particular `confirmed` has three meanings: a point status of
`observations.csv`, a pair outcome (the combined answer of two human reviewers on one point, computed by
`tools/ingest_review.py` and written into the point's `note` in `observations.csv` and the totals of `series.json`),
and the answer a person gives on a cell of `materials.csv` in
`qa/materials-b1/confirmed.csv`. This document names which one it means every time.

| File and column | Values | Defined under |
|---|---|---|
| `data/experiments/index.csv`, `status` (index row status) | `agreed`, `resolved`, `one-sided`, `pending-review` | Experiments, `index.csv` |
| `observations.csv`, `status` (point status) | `agreed`, `resolved`, `one-sided-verified`, `one-sided`, `pending-review`, `audited`, `confirmed` | Experiments, `observations.csv` |
| `runs.csv`, `status` (run status) | `agreed`, `pending-review` | Experiments, `runs.csv` |
| `qa/audits.csv`, `outcome` (one human reviewer's answer) | `ok`, `problem`, `cannot tell`, `unreadable` | Reviewer audits |
| pair outcome (computed from `qa/audits.csv`; written into the point notes and the `series.json` totals) | `confirmed`, `flagged`, `split`, `cannot-tell`, mixes such as `ok + cannot tell`, `single (...)` | Reviewer audits |
| `corpus/<source>/figures.csv`, `status` (figures index row status), and cell statuses in `figures.json` | `agreed`, `resolved`, `provisional`, `pending-review`, `one-sided-verified`; cells also `vocabulary-resolved`, `convention`, `rule` | Figures index |
| `data/materials/materials.csv`, `status` (materials row status), and cell statuses in `materials.json` | rows `agreed`, `resolved-with-notes`, `partial`; cells `agreed`, `typography-resolved`, `uncertain`, `pending-review` | Cell and row status vocabulary |
| `data/materials/specifications.csv`, `status` (the source page's status) | `agreed`, `resolved` | Corpus pages |
| page files `corpus/<source>/pages/pNNNN.md`, `review_status` | `agreed`, `resolved`, `pending` | Corpus pages |
| `sources/register.csv`, `status` (register status) | `lead`, `located`, `acquired`, `screened`, `eligible`, `extracted`, `not-located` | Source identifiers |

## Calibration and validation are the user's choice, not a property of the data (D-028)

Almost any test can serve to calibrate a model or to validate it; the choice belongs to a particular study, claim and
model. The data therefore assigns no such roles. For every record it gives the facts that any split into calibration
and validation sets needs:

1. **What kind of test the record is.** In an element test the soil is in a nearly uniform, known state: direct
   shear (`ds` in the column `test_type`), triaxial (`tx`), density limits (`dens`), grain size (`gs`) and sonic
   modulus (`sonic`). In a boundary-value test the response mixes many soil properties: static load-penetration
   (`lpt`), dynamic penetrometer (`dpt`), footpad impact (`imp`), footpad drag (`drag`) and the drops of a 1/6-scale
   model of the Lunar Module (`mdrop`). No column stores this class; it follows from `test_type`. A record of kind
   `derived-series`, `averaged-series` or `correlation` is drawn from other tests, and a record of kind `summary` is a
   value printed in the text or a table (the values of `kind` are under Experiments).
2. **What was measured and how well.** The setup and how complete it is (`setup_status`), the response, and its
   uncertainty: the reading bound of each point. No scatter of repeat tests is stored, and no column groups repeat
   tests; where the report gives repeat tests one by one, their records share the soil number, the bed state and the
   test type, and the scatter can be computed from those records.
3. **How records depend on each other.** Records can share the soil (`soil_no`), the bed state (`state_printed`) and
   the source (`source_id`). The hard dependencies are in `relation`: `same-as` (one test printed in two places) or
   `derived-from` (a reduction of other records), with the other record ids in `relation_target`. A link is written
   on one of the two rows only, so a split looks for a record id in both columns, `experiment_id` and
   `relation_target`, and keeps records joined by `relation` on the same side of the split.

What a test can and cannot pin down depends on the model: for example, a direct shear peak constrains a continuum
model's friction coefficient, through a model-specific conversion, but not its stiffness, while a load-penetration
test mixes friction, density, stiffness and dilation. At version 1.0.0 no file collects such notes. Example splits
belong to studies, never to the data files.

## Folder layout

The public copy is the tree published for each version on Zenodo and GitHub; the last column says what it keeps.

| Folder or file | Holds | In the public copy |
|---|---|---|
| `README.md`, `CHANGELOG.md`, `CITATION.cff` | What the data set is, the notes of each version, how to cite it | yes |
| `AGENTS.md` | How an AI agent finds, answers and cites from this repository | no |
| `docs/` | This document, `docs/MAINTAINING.md`, the reading and transcription rules (`CURVE-READING.md`, `PAGE-TRANSCRIPTION.md`), open questions, the project decisions (`decisions.csv`), the guide the human reviewers read (`audit/AUDIT-GUIDE.md`), the roadmap, and the maintainers' manual of the audit (`audit/README.md`) | yes, without the roadmap, the audit manual and the e-mails to reviewers; `decisions.csv` without its `who` and `note` columns |
| `sources/` | `register.csv` (sources acquired or screened, rights evidence, checksums); `leads.csv` (every candidate source found, graded for rights, data form and how much of the setup can be recovered, with both AI systems' grades and `found_by`); `searches-log.csv` (every search run, including those that found nothing) | yes |
| `nasa-reports/` | The source reports and data sets, each with its rights evidence in `sources/register.csv`, and the project lead's planning note | only the Planetary Data System (PDS) bundles, public-domain data sets of the Apollo 15 and 16 soil mechanics measurements; the reports from NASA's Technical Reports Server (NTRS) are linked, not copied (D-054) |
| `corpus/<source>/` | Per report volume (`1968` for Volume I, `1968-vol2` for Volume II): `page-map.csv`, page transcriptions `pages/pNNNN.md`, and the indexes `contents.csv`, `symbols.csv`, `figures.csv`, `equations.csv`, `glossary.csv` (Volume I only); `images/` rendered pages. The WES reports (`wes-m71-10-rpt1`, `wes-m71-10-rpt2`) have `page-map.csv`, `page-map-corrections.csv`, `tables.csv` and `table-notes.csv`, no page transcriptions (see Source identifiers) | yes, without `images/` (rendered again by `tools/render_pages.py`) |
| `insights/` | Short cited notes on the judgment, caveats and recommendations the report's authors wrote, and on the project's checks of figures against tables | yes |
| `extractions/<agent>/<batch>/` | The submissions of each AI system (`claude`, `codex`), exactly as delivered | yes |
| `data/materials/` | The test soils (see Materials) | yes |
| `data/experiments/` | `index.csv` and `index.json`, and one folder per record whose numbers have been read (see Experiments) | yes |
| `data/derived/` | Reductions and conversions computed from `data/experiments` by scripts in `tools/`; planned, holds only `.gitkeep` at version 1.0.0 | yes |
| `qa/<batch>/` | Review files of one batch: overlays, differences between the two AI readings, decisions, canonical points, what a human reviewer is told about each figure | yes, without images |
| `qa/audits.csv`, `qa/audits/` | The human reviewers' answers (`qa/audits.csv`), the answers voided (`qa/audits/voided.csv`), and the audit program's working files | `qa/audits.csv` and `qa/audits/voided.csv` only |
| `schemas/` | JSON Schema for the sidecars and the CSV column contracts; empty at version 1.0.0 | yes |
| `paper/notes/` | The data paper's plan and findings | no |
| `site/` | The website's pages, generated by `tools/build_site.py` | yes |
| `tools/` | All scripts; nothing in `data/` is produced by hand | yes, without the audit packet tool |

The PDF page numbers of this data set refer to the PDF files the project downloaded. `sources/register.csv` gives,
for each report, its NTRS link (`url`), the local file name (`local_file`) and its SHA-256 checksum (`sha256`), so a
copy downloaded from NTRS can be checked against the file the project read.

## Source identifiers

`source_id` in `sources/register.csv` is a short name such as `bendix-1968-vol1`, `bendix-1968-vol2` or
`mdac-1970-cr66914` (a 1970 McDonnell Douglas report, NASA CR-66914). A source's corpus folder is named by year, and by volume where needed: `corpus/1968/`
(Volume I), `corpus/1968-vol2/` (Volume II).

A source added from 2026-11-25 on (D-057) has its corpus folder named by its `source_id`. The first two are
`corpus/wes-m71-10-rpt1/` and `corpus/wes-m71-10-rpt2/`: Reports 1 and 2 of Technical Report M-71-10 of the U.S. Army
Engineer Waterways Experiment Station (WES), the single-wheel tests of Lunar Roving Vehicle wheels. The record ids of
the two reports begin with `wes1` and `wes2`. Each of the two folders holds:

1. `page-map.csv` and `page-map-corrections.csv` (see "Page identity"); the corrections are the page labels that both
   AI readers of batch `inventory-wes-b1` read from the page images, where the OCR script found none.
2. `tables.csv`, the index of the report's numbered tables, one row per table: `id` (`W<report>-T<table>`, as `W2-T8`
   for Table 8 of Report 2), `kind`, `title_as_printed`, `printed_page` (`none`: the table sheets carry no printed page
   number), `pdf_page` (the first sheet), `pdf_pages` (all sheets, `a to b`), `sheets`, `status` and `notes`. The file
   is written by `tools/build_wes_tables_index.py` from the two AI readers' lists of the tables (batch
   `inventory-wes-b1`); `status` is `agreed` when the two titles are the same after typography (a subscript written
   `LSS_4` or `LSS₄` is `LSS4`) and `checked` when they differ and the title was read again on the page.
3. `table-notes.csv`, the inconsistencies of the printed tables themselves that the batch reviews found (for example a
   printed average that differs from the lines above it), one row each: `table, line, column, note, found_by, where`.

`corpus/wes-m71-10-setup-facts.md` lists the facts of both WES reports needed to set up a virtual experiment of a
wheel test. Each fact is one sentence with its citation and a tag: `[both]` when both AI readers' notes state it,
`[one: claude]` or `[one: codex]` when one reader's notes do, `[checked]` when the readers differed and the fact was
settled on the page, `[page]` when the agent that reconciled the notes read it on the page. The file then lists what
the reports do not print and the conflicts settled. The website renders it at `sources/wes-setup`.

Register statuses (`sources/register.csv`, column `status`) record how far the acquisition of a source has come, in
order: `lead` (identified, not located), `located` (found, not in hand), `acquired` (file in `nasa-reports/`,
checksummed), `screened` (contents inspected and summarized), `eligible` (holds data in scope), `extracted` (data read
into the data set). A dead end is kept with status `not-located` and a note of where was searched. At version 1.0.0
the register holds 8 rows `lead`, 19 `located` and 7 `acquired`, and no other status. The register status was not
advanced after acquisition: the two volumes of the report, whose data are in this data set, are still `acquired`.

### Source register: the website columns

Since 2026-11-28 the register also says how the website and the citations name each source, so that a new source
(a report, a paper, a contributed data set) needs a register row, not new code. The columns are filled for every
source that holds records of the data set; the site generator stops with the row named when one is empty. Other rows
leave them empty.

| column | content |
| --- | --- |
| `work_id` | the work a source document belongs to; the volumes of one work share it (`bendix-1968` for both volumes of AM-68-1); a single document uses its own `source_id` |
| `kind` | `report`, `paper`, `thesis`, `data-bundle` or `contributed-data` |
| `work_label` | the short name shown on the website, for example `AM-68-1 (Bendix, 1968)` or `Smith and Lee (2015)` |
| `work_citation` | the full reference of the work, as the Sources page prints it |
| `doi` | the work's DOI when it has one (papers); empty otherwise |
| `volume_label` | the volume of a multi-volume work (`Vol. I`), empty otherwise |
| `scope` | the parts of the work that the records draw on, as the About page prints it (the same on every row of one work) |
| `locator` | how a place in the source is cited: `printed-and-pdf-page` (printed page and page of the PDF file), `table-and-pdf-page` (table or figure number and page of the PDF file, for a source without printed page numbers on its tables), `page` (printed page only), `figure-table` (figure or table number only), `file-row` (file and row of contributed data) |
| `method` | how the numbers were obtained, not whether people checked them (each record's page reports the recorded checks): `two-ai-readings` (read twice off the scans by two AI systems and compared), `transcribed` (transcribed from published tables and figures by a maintainer), `supplied` (supplied by the contributor in the data set's format) |
| `page_images` | `yes` if the source's rights allow the website to show images of its pages (public-domain NASA reports), `no` otherwise (a copyrighted paper: the data are facts and may be used, the page images may not be shown) |
| `data_license` | the terms under which the source's data may be redistributed (for a NASA report, its NTRS public-use determination; for contributed data, the license the contributor grants) |
| `contributor` | who added the source's data, for a source whose data were supplied or transcribed outside the two-reading method |
| `first_version` | the version of the data set in which the source's records first appeared |

The BibTeX entries of a work are in `sources/bib/<work_id>.bib`, one file per work. The site generator checks, for
every source that holds records, that these columns are filled and in their vocabulary, that each `source_id` appears
once, that the rows of one work agree on `work_label`, `work_citation`, `kind` and `first_version`, and that the work's
BibTeX file exists.

## Page identity

Every page of a source has two identities, and a citation gives both: the PDF page (the page's number, from 1, in
the PDF file) and the printed page (the label printed on the page, for example `2-35`). The map between the two is
`corpus/<source>/page-map.csv`, with the columns:

1. `pdf_page`: the PDF page.
2. `printed_label`: the label that `tools/page_map.py` found in the OCR text of the scan (OCR, optical character
   recognition, is the machine reading of the scanned image's text), or `unknown`.
3. `label_source`: where the tool found the label, such as `section-bottom` (a section-style label like 2-35 at the
   bottom of the page), `roman-bottom`, `plain-top`, `no-match` (no label found), `blank-ocr` (no OCR text), or
   `corrected` (a label read from the page image, listed in the source's `page-map-corrections.csv`; Volume II and the
   two WES reports have one, Volume I has none).
4. `inferred_label`: the printed page to cite. Within a section the printed number advances one per PDF page, so the
   section's most common offset between the printed page number and the PDF page number outvotes OCR misreads (PDF 41 of Volume I: `printed_label` `ii`,
   `inferred_label` `2-16`).
5. `appendix_heading`: the appendix heading printed on the page (such as `APPENDIX A`), on the few pages that carry
   one.

A citation reads: `AM-68-1 Vol. I, Fig. 2-21, printed 2-43, PDF 68`.

## Units

SI is canonical: analyses use the SI columns. Beside each SI value, a `*_native` column (in `runs.csv`, a column named
by its unit, such as `gamma_pcf`) keeps the value it came from, for checking against the report only: a number as
printed, or, for a point read off a plot, the value in the units of the plot; a unit column or the sidecar names its
unit. The exceptions:

1. Angles stay in degrees and grain sizes in millimeters, also in columns otherwise in SI (their conversion factor
   is 1): the `y_si` of a friction-angle chart (record `b68-ds-fa-48`, for example) is in degrees, and the grain sizes
   of `data/materials/` (`value_si` of `specifications.csv`, the `_mm` columns of `materials.csv`) are in millimeters.
2. In `materials.csv`, `percent_passing_200` keeps the printed text, numbers such as `11%` as well as `<3%`, with no
   fraction column, and `uniformity_coeff` keeps the word `large` that the report prints for soils 10 and 11.
3. A run-table value printed in an SI unit, in degrees or without a unit has a single column, with no `*_native`
   twin (in the model-drop tables `tau_s`, the time from release to touchdown in seconds, `Dr` and `phi_deg`).
4. The `*_printed` columns of `index.csv` keep the printed text, to find and match records.
5. Relative density Dr is a fraction from 0 to 1 (0.65, not 65) in `materials.csv`, `specifications.csv` and
   `runs.csv`; `dr_printed` in `index.csv` keeps the printed decimal, and a record id writes it in hundredths
   (`dr50-57` for Dr 0.50 to 0.57).

The conversion factors are those of `tools/to_si.py`, which the build tools use. Every factor is exact; the table
rounds the two pcf factors.

| From | To | Factor |
|---|---|---|
| inch | m | 0.0254 |
| ft | m | 0.3048 |
| lbf | N | 4.4482216152605 |
| lb (mass) | kg | 0.45359237 |
| psi | Pa | 6894.757293168 |
| ksi (kips/in.^2) | Pa | 6894757.293168 |
| psf | Pa | 47.880258980336 |
| pcf (unit weight) | N/m^3 | 157.08746 |
| pcf (as mass density, dividing by g = 9.80665) | kg/m^3 | 16.018463 |
| in/min | m/s | 0.0254 / 60 |
| in/s | m/s | 0.0254 |
| ft/s | m/s | 0.3048 |
| in/s^2 | m/s^2 | 0.0254 |
| g (standard gravity, as a unit of acceleration) | m/s^2 | 9.80665 |
| ms | s | 0.001 |
| s | s | 1 |
| mm | m | 0.001 |
| mm | mm | 1 |
| mil (thousandths of an inch) | m | 0.0000254 |
| deg (angle) | deg | 1 |
| deg/s (angular rate) | deg/s | 1 |
| none (dimensionless, e.g. relative density Dr) | none | 1 |
| percent (e.g. percent finer) | none (a fraction) | 0.01 |

Unit weight and mass density are distinct quantities. The report's unit weight gamma in pcf (pounds per cubic foot)
becomes a unit weight in N/m^3 or, under standard gravity, a mass density in kg/m^3, and the column name says which
(`unit_weight_N_m3`, `bulk_density_kg_m3`).

A normalized quantity keeps the report's definition. Besides relative density, the data set has two dimensionless
ones: the drag tables' F_D/(d gamma A_ft) and V_H/sqrt(d g), defined in `runs.json`; the report prints no formula for
the frontal area A_ft. `glossary.csv` holds abbreviations, not these definitions.

## Materials (`data/materials/`)

`materials.csv`: one row per soil number of the report (soils 1 to 12; a soil number is a material in a density
state), read from Table 2-3 of Volume I (printed 2-16, PDF 41) by both AI systems; the sidecar `materials.json` gives
units, factors and each cell's status. Columns: `soil_no, bendix_designation, description_verbatim, family, state,
relative_density, unit_weight_native, unit_weight_unit, unit_weight_N_m3, bulk_density_kg_m3, friction_angle_deg,
elastic_modulus_native, elastic_modulus_unit, elastic_modulus_Pa, mean_grain_size_mm, uniformity_coeff,
percent_passing_200, d95_mm, read_flags, source_locator, status`. Families are the report's: RS (red crushed volcanic
scoria, narrowly graded), RC2 (the same scoria, broadly graded), PS (white crushed pumice), SS (white silica sand),
RSM (RS and crushed marble), LSM (scoria and air-floated clay). The two RSM mixtures differ: RSM-a (soil 5) is five
parts of RS and seven parts of crushed marble by weight, RSM-b (soil 12) one part of RS and three parts of marble.
Both have `family` RSM in `materials.csv`; `bendix_designation` and `soil_no` tell them apart. `source_locator` names
table, printed page, PDF page and row; `status` is defined under "Cell and row status vocabulary".

`specifications.csv`: the soil specifications of Volume II, Appendix A (PDF 2 to 98), in long form, one row per soil
and quantity, built by `tools/build_specifications.py` from the page files, each page transcribed by both AI systems
and reconciled; a row's `status` is the `review_status` of the page it came from (`agreed` or `resolved`). Columns: `soil_no, quantity, qualifier, value_native, unit_native,
value_si, unit_si, printed_text, source_locator, status`. Quantities: `bendix_designation`, `relative_density`,
`friction_angle` (and `friction_angle_band_low/high` for LSM), `elastic_modulus` (qualifier `about`, `as printed` or
`estimated, not measured`), `modulus_confining_pressure`, `placement` (the printed sentence), `roller_count`
(qualifier `passes` or `rollings`, as printed), `mix_ratio_by_weight`, `d50/d10/cu/d95_average` and `_range` (from
the inset of the grain size chart), `gamma_min_label_k` and `gamma_max_label_k` (k = 1 to 3 numbers the chart's lines: unit weights printed at
the ends of the density chart's lines, in pcf and kg/m^3). Each soil's values come from its own specification sheet.
The chemical analyses printed with the specifications are not in `data/materials/` at version 1.0.0; their text is in
the page transcriptions of Volume II.

Table 2-3 and the specification sheets disagree in some cells, for example soil 12's friction angle: 48 degrees in
Table 2-3, about 37 in its specification. The data set keeps both, each with its source, and prefers neither.
`tools/build_specifications.py` also writes `qa/specifications/table23-vs-appendix-a.md`, which sets every Table 2-3
cell beside the specification and lists every disagreement.

`wes-soil-conditions.csv` (from 2026-11-26, D-057): the soil conditions of the WES wheel tests, as Table 1 of WES
M-71-10 Report 2 prints them, measured before the wheel passed. `tools/build_wes_soils.py` writes the file from the two
AI transcriptions of batch `tables-wes-b2`. One row is one condition (`LSS4`, `LSS5`, `YUMA`) and one printed property
line. Columns: `source_id, soil_no, soil_no_printed, quantity, method_or_location_printed, n, min_si, max_si, avg_si,
unit_si, n_printed, min_printed, max_printed, avg_printed, unit_printed, qualifier_printed` (a printed `≈`),
`normal_stress_Pa` and `footnote_printed` (the footnotes of the friction angles), `source_locator, status, unresolved,
human_check, audit, record_check_status`. The rows are statistics of many soil measurements (the number of measurements
and their minimum, maximum and average), not one test, so they stay out of the experiment index; a wheel record names
its condition in `soil_no`. A friction angle stays in degrees; a percent becomes a fraction. `human_check` says whether
a person has checked the row, and `record_check_status` repeats the sentence of the sidecar `wes-soil-conditions.json`
(key `check_status`) that counts the values people have checked. Report 2 Table 2 (the soil data per test and pass) and
the soil conditions of Report 1 are not yet transcribed.

## Experiments (`data/experiments/`)

The folder holds the index of all records, `index.csv`, with its sidecar `index.json`, and one subfolder
`<experiment_id>/` for each record whose numbers have been read from the report (195 of the 348 records at version
1.0.0). A record without a subfolder is an index row alone: for example a value printed only in the text, or a table
of runs not yet transcribed.

### `index.csv`: one row per record

`tools/build_experiments.py` builds the index from two inventories of the report's tests, one by Claude and one by
Codex, each made without seeing the other, one pair per batch. The batches are stacked in this order:

1. `experiments-s2-b1`: Volume I, Section II.
2. `experiments-vol2c-b1`: Volume II, Appendix C.
3. `experiments-vol2ab-b1`: Volume II, Appendices A and B (grain-size and density charts, friction-angle charts,
   sonic moduli).
4. `experiments-s3s5-b1`: Volume I, Sections III to V searched; its nine rows come from Sections IV and V: seven
   footpad impact runs with plotted histories and the two model drops with histories, NASA Tests No. 1 and 2.
5. `experiments-drag-b1`: Volume I, Section IV: the 13 subscale drag tables, which the report prints as Figs. 4-6a to
   4-16 although each is a table of runs. One of the 13, Fig. 4-6a, has its runs transcribed at version 1.0.0.
6. `experiments-t5-3-b1`: Volume I, Section V: Table 5-T3, the "detail correlation drops": the eight drops of the
   1/6-scale LM model (NASA Drops No. 1 to 8) whose measured histories the report compares in detail with its computed
   ones (Section VI). Section V says "NASA Test No." and Section VI "NASA Drop No." for the same numbering, and
   Fig. 6-10 prints the same eight drops as Table 5-T3. The rows were listed in the same blind pass that transcribed
   the table's cells (2026-11-20).
7. `experiments-wes-b1`: WES M-71-10 Report 2, Tables 4 and 8, the first WES records, `wes2-wstat-t4` and
   `wes2-wheel-t8` (D-057, 2026-11-26).
8. `experiments-wes-b2`: Report 2 Table 7 and Report 1 Tables 5 and 4: `wes2-wheel-t7`, `wes1-wheel-t5`,
   `wes1-wstat-t4` (2026-11-27).
9. `experiments-wes-b3`: Report 2 Tables 5 and 6: `wes2-wheel-t5`, `wes2-wheel-t6` (2026-11-27).

Batches 4 and 5 come from D-050 (2026-11-19), the decision to read every test family of the report. Batches 7 to 9
come from D-057 (2026-11-25), the decision that the WES wheel tables enter the data set before any human check,
labeled as such.

The tool compares the two inventories cell by cell, after normalizing spelling (units, `approx` for the printed
approximately sign, leading zeros, ranges as `a to b`), in every column except the descriptive ones. The descriptive
columns are taken from one inventory: `state_printed` and `test_label_printed` from Codex's, `apparatus`, `loading`
and `measured_channels` from Claude's, on every row listed by both. The exceptions are the two rows of batch
`experiments-t5-3-b1`, whose `apparatus`, `loading` and `measured_channels` were checked on the page
(`qa/experiments-t5-3-b1/resolutions.csv`), and the rows listed by one inventory only, whose cells all come from that
inventory. The sidecar `index.json` gives the other inventory's text for every descriptive cell that differs: 1,014
entries, covering 988 of the 1,565 descriptive cells of the 313 rows that both inventories listed (a row printed in
both volumes can have one entry from each batch). The sidecar also records each cell's status, and `qa/<batch>/`
holds the settlements (`resolutions.csv`, `row-decisions.csv`, `id-aliases.json`).

When a later batch lists a record already in the index (the same test or series printed again), its row merges into
the earlier row: its evidence is added, the earlier cells stand, and `index.json` lists the cells that differ
(`merged_rows`). A differing `soil_family`, `soil_no`, `dr_printed`, `unit_weight_printed_pcf` or `gp_printed_g` is
also noted in `notes_claude`, whichever inventory supplied it: the tool writes that note into `notes_claude`.

The 28 columns, in file order:

| Column | What the column holds |
|---------------------------|----------------------------------------------------------------------|
| `experiment_id` | The record id (scheme below). |
| `source_id` | The source document: the report volume `bendix-1968-vol1` or `bendix-1968-vol2`, or the WES report `wes-m71-10-rpt1` or `wes-m71-10-rpt2` (`sources/register.csv`). |
| `kind` | The kind of record (seven kinds, below). |
| `test_type` | The test type: the code in the record id (below), except for a bin sample (id code `smp`), whose `test_type` lists the analyses made on it, `gs;dens` (grain size and density). |
| `test_label_printed` | The test's label as printed (`LPT 27`, `NASA Test No. 1`). |
| `soil_family` | `RS`, `PS`, `RSM-a`, `RSM-b`, `RSM` (mixture not recorded), `RC2`, `SS`, `LSM`, or `all` (every soil); for the WES records, `LSS` (the crushed-basalt lunar soil simulant) or `YUMA` (Yuma sand), empty for a static wheel table. |
| `soil_no` | The soil number of Table 2-3 (1 to 12: a family in a density state); empty when unknown or none of the twelve. For a WES record, the printed soil condition (`LSS4`, `LSS5`, `YUMA`, the rows of `data/materials/wes-soil-conditions.csv`), with `soil_no_status` `reported`; empty when the table covers several conditions (Report 1 Table 5, whose lines give the condition in `runs.csv`). |
| `soil_no_status` | `reported` (printed), `inferred` (both AI systems assigned it in their inventories from the family and the printed state), `unknown`, or `conflict`: the report gives two different states or soil numbers in two places (LPT 26 and LPT 27 of Volume I are captioned Dense in one figure and Intermediate in another). |
| `state_printed`, `dr_printed`, `unit_weight_printed_pcf`, `gp_printed_g` | The bed state, relative density, unit weight (pcf) and dynamic-penetrometer reading G_p (a peak deceleration, in multiples of g), as printed. `unit_weight_printed_pcf` is empty unless the source prints pcf: the WES reports print a density in other units, and the notes give it with its unit. |
| `apparatus`, `penetrator_printed` | The apparatus in words; the penetrator or footpad and its size, as printed. |
| `bin_printed_in` | The bin or bed, in its printed order of dimensions, normalized to `A by B` in inches, or to `A by B [by C] ft` when the report gives feet (the model-drop bed, the full-scale pit): despite the `_in` in its name, the column can hold feet, and then says `ft`. Other text is kept as printed. The WES records keep the printed unit here and in `loading` and `rate_printed`. |
| `loading`, `rate_printed` | How the load was applied, in words; the rate as printed (a push rate as `<v> in/min`). |
| `start_depth_printed_in` | The depth below the surface where the test started, in inches (0 at the surface). |
| `measured_channels` | What was recorded, in words (`load vs penetration`). |
| `evidence` | Figure and table ids, semicolon separated, or `text <printed page> (PDF <n>)`. |
| `setup_status` | As judged by both AI systems in their inventories: `complete` (setup printed fully enough to reproduce the test; 4 records), `setup_incomplete` (the notes say what is missing), or `pending` (a series whose underlying tests are not identified). |
| `mcc_relevant`, `priority` | Two judgments made by both AI systems in their inventories, under the rules given under Figures index: whether the record shows a soil response that depends on loading history, as the Modified Cam-Clay (MCC) soil model would need to describe (`yes`, `maybe`, `no`), and how much the record matters for the first comparisons of a simulator with the tests (1 most, 3 context only). |
| `relation`, `relation_target` | `same-as` or `derived-from` (or empty), and the semicolon-separated ids the relation points to. A `derived-from` row is the result and its targets are its inputs. The link is written on one row only (empty on the Section II rows, filled from the Volume II batch on). |
| `status` | The index row status: `agreed` (every compared cell agreed), `resolved` (a cell was settled by a rule, a resolution or the joining of the two evidence lists), `one-sided` (listed by one inventory only, kept by a row decision in `qa/<batch>/row-decisions.csv`, which gives the reason), or `pending-review` (a cell not settled; no row has it at version 1.0.0). |
| `notes_claude`, `notes_codex` | Each inventory's notes; `notes_claude` also holds the tool's note on a merged row (above). A record of kind `summary` has no value column: its printed value is usually in these notes, and always on the report page named in `evidence`. |

The `*_printed` columns hold the value as printed beside the test (caption, legend, inset, or the paragraph
describing the figure), never inferred from another test; they serve to find and match records. Where the setup is
in SI is said under "Where to find what".

The values of `kind`:

1. `single`: one physical test.
2. `averaged-series`: a curve the report says is averaged from several tests.
3. `derived-series`: a reduction the authors drew from identified tests, such as a failure envelope.
4. `correlation`: a fit drawn without the underlying points.
5. `summary`: a value printed as a number, in the text or in a table, with no plotted points.
6. `sample`: a bin sample analyzed for grain size and minimum and maximum density.
7. `run-table`: a printed table of separate runs of one test type, one physical test per row, with its runs in
   `runs.csv`. The drag tables of Figs. 4-6a to 4-16 have one record per printed table page. Table 5-T3 has one
   record per soil family of its beds, `b68-mdrop-t5-3-rs` and `b68-mdrop-t5-3-ss`, because the index and the website
   group records by soil family and the table mixes RS and SS beds (six RS drops, two SS drops). NASA Tests No. 1 and 2 are the drops that Bendix
   numbered 10 and 11, with records `b68-mdrop-10` and `b68-mdrop-11` for their time histories; the Table 5-T3 record
   that holds them carries `relation` `same-as` with those two ids, so a split keeps them together. A WES wheel table
   is one record per printed table, and a row of its `runs.csv` is one printed line, not always one physical test:
   the column `row_kind` says what the line is (a pass of a test, an average line, and so on; see the record's folder
   below).

**The record id** is `<source alias>-<test_type>-<label>`, lower case, hyphens only. The alias `b68` stands for the
1968 Bendix report, both volumes. Test types: `gs` grain size, `dens` density (minimum and maximum, compaction, in
place), `ds` direct shear, `tx` triaxial, `lpt` static load-penetration, `spt` static penetrometer (no record uses
it), `dpt` dynamic penetrometer, `imp` footpad impact, `drag` footpad drag, `mdrop` drop of the 1/6-scale LM model
(Section V), `sonic` sonic modulus, `smp` bin sample. The WES wheel reports (D-057) add the aliases `wes1` and
`wes2` (Reports 1 and 2) and the test types `wheel` (single-wheel performance tests) and `wstat` (static wheel data);
their soil conditions are the reports' own labels, `LSS1` to `LSS5` for conditions of a crushed-basalt lunar soil
simulant, and Yuma sand. A figure id in a record id is written in lower case without
the "Fig.": `f2-21` is Fig. 2-21 of Volume I, `fc-7b` Fig. C-7B and `fa-20` Fig. A-20 of Volume II, `t2-3` Table 2-3.
The label is:

1. the report's test number when one is printed: `b68-lpt-027`, `b68-lpt-064a` (LPT 64A), `b68-dpt-r53958` (the
   dynamic penetrometer record numbered 53958 in the report), `b68-smp-ssd-4-18` (sample of subscale drag test
   4-18); `b68-imp-<run>` for subscale impact runs (`b68-imp-ii-1` for run II-1), `b68-imp-fs<n>` for full scale;
   `b68-mdrop-<Bendix drop number>`;
2. for a direct shear test, the figure id and the normal stress in psf (`b68-ds-f2-21-n3520`), or in psi with `p`
   for the decimal point (`b68-ds-fc-7b-n27p1psi`: 27.1 psi); for a Volume II envelope, the printed Dr range in
   hundredths (`b68-ds-fc-1a-dr50-57`);
3. for a series without a printed number, the figure id, alone (`b68-ds-fa-20`) or with a sequence number in legend
   order (`b68-lpt-f2-36-s01`) or the legend label (`b68-dpt-f2-55-rs`);
4. for a table value, the table id and soil number (`b68-sonic-t2-3-4`); for a value only in the text, `p` and the
   printed page (`b68-dens-p2-110-soil-10`); for a run-table, the figure or table id (`b68-drag-f4-6a`,
   `b68-mdrop-t5-3-<soil family>`), and for a WES table `t` and the table number (`wes2-wheel-t8` is Table 8 of
   Report 2).

### The record's folder

`<experiment_id>/` holds `observations.csv` and `series.json` when points were read off a figure, and `runs.csv` and
`runs.json` when a table of runs was transcribed. A planned `setup.json` is to hold the setup in SI, grouped as
material and state, preparation, geometry, boundaries, loading, measurement, and the meaning of each series, each
field as `{value, unit, status, source}`, with `status` in `reported | derived | inferred | unknown` and `source` a
page locator; no record has one at version 1.0.0.

- `observations.csv`: the points read off the report's figures for this record. One row is one point read off a
  plotted figure on the scanned page. Each figure is read by two AI systems, Claude and Codex, each without seeing
  the other's result, and for each panel of a figure `tools/diff_curves.py` selects one of the two AI readings as the
  canonical reading. `tools/build_observations.py` writes the file from the canonical reading's points, together
  with the points that only the other reading recorded.

  The 20 columns, in file order:

  | Column | What the column holds | Unit or type |
  |------------------|------------------------------------------------------------|----------------------|
  | `experiment_id` | The record id; the same in every row of the file. | text |
  | `series_id` | The plotted series (one curve, or one set of symbols) that the point belongs to. | text |
  | `panel` | The number of the panel that the point is plotted in, counted within this record. `series.json` gives each panel's figure, quantities, units and conversion factors. | integer |
  | `point_kind` | The kind of point: `marker` (a plotted symbol), `trace` (a point on the drawn line, at an x value the AI system chose), `gridline` (the place where the drawn line crosses a vertical grid line) or `feature` (the first point, the peak, a knee or the last point of a drawn line). | text (one of the four words) |
  | `sequence` | The point's number in the AI reading named by `source`. In a `trace` row (and a `gridline` row) the number is the point's place in the drawing order along the trace in that reading, never sorted by x; in a `marker` or `feature` row it only numbers the point within that reading. Where `source` ends in `-interp`, `sequence` is the number of the canonical reading's sample (see the values of `source` below). | integer |
  | `x_si` | The point's x value (the quantity on the plot's x axis) in SI units, converted from `x_native` by the factor in the Units section. | named for the panel in `series.json` (`x_unit_si`) |
  | `y_si` | The point's y value (the quantity on the plot's y axis) in SI units, converted from `y_native` by the factor in the Units section. | named for the panel in `series.json` (`y_unit_si`) |
  | `x_bound_si` | The reading bound of the x value, in SI units. | same unit as `x_si` |
  | `y_bound_si` | The reading bound of the y value, in SI units. | same unit as `y_si` |
  | `x_native` | The point's x value in the units of the plot. Kept for traceability only. | named in `x_unit_native` |
  | `y_native` | The point's y value in the units of the plot. Kept for traceability only. | named in `y_unit_native` |
  | `x_read_bound` | The reading bound of the x value, in the units of the plot. | named in `x_unit_native` |
  | `y_read_bound` | The reading bound of the y value, in the units of the plot. | named in `y_unit_native` |
  | `x_unit_native` | The unit of the plot's x axis, under the name that `tools/to_si.py` gives the unit (for example `inch`, `mil`, `psf`). | text |
  | `y_unit_native` | The unit of the plot's y axis, under the name that `tools/to_si.py` gives the unit. | text |
  | `pixel_u` | The point's distance from the left edge of the page image. `pixel_u, pixel_v` locate the point on the unrotated 300 dpi rendering of the PDF page that holds the panel's figure; `pixel_frame` in `series.json` names the figure, and the figures index gives its PDF page. | pixel |
  | `pixel_v` | The point's distance from the top edge of the same page image. | pixel |
  | `status` | The point status: how the point was checked; the seven values are listed below. | text (one of the seven words) |
  | `source` | The AI reading whose value the row keeps; the values are listed below. | text |
  | `note` | Free text about the point: remarks from the reading and the comparison, then any decision note (after `decision:`), then any audit result (after `audit:`). | text |

  **How a reading bound is computed.** The four bound columns hold reading bounds, not standard deviations. Each AI
  system records a point's position on the page image together with a pixel bound in each direction, so the point
  lies within a small box of pixels (the point's pixel box). The AI system also marks the printed lines of constant
  value of the panel (grid lines and tick marks, each with its printed value), and a tool keeps a line only if it
  finds the line on the ink of the page (a verified line). A piecewise map, used for every panel of version 1.0.0,
  turns a pixel position into a plotted
  value by interpolating between the two verified lines on either side of the point. The reading bound is the
  largest change of the plotted value over a finite set of evaluations: the point at the center and at each of the
  four corners of its pixel box, and, at each of these five positions, the two lines around it shifted to the ends
  of their location-error intervals (a line's location error is how precisely the line was located on the page
  image) (the method `interval` of `tools/calibrate_axes.py`; D-025). Every record of version 1.0.0 uses this rule.

  **The point statuses** (`observations.csv`, column `status`). The first five come from the comparison of the two AI
  readings and from the decisions that followed it. The last two, `audited` and `confirmed`, record that two human
  reviewers also checked the point.

  1. `agreed`: both readings hold the point, and the two readings matched within the sum of the two readings'
     bounds. For a trace sample, the other reading is first interpolated at the x value (the displacement, on a
     shear-test plot) of the canonical reading's sample.
  2. `resolved`: the two readings disagreed on the point, and a re-reading of the scanned page settled the
     disagreement: in most batches two AI adjudicators, a new session of Claude and a new session of Codex, compared
     the two readings on the scan without knowing which reading was whose (a blind adjudication). On Fig. C-1B of
     Volume II, the first figure read, Claude settled the disagreements alone, and on a few points a written reading
     rule settled them. The batch's decisions file says which reading was right.
  3. `one-sided-verified`: only one of the two readings holds the point, and the other AI system (the one whose
     reading lacks the point) checked the point and confirmed it, usually in a new session on the scan. The
     exception is Fig. C-1B of Volume II, the first figure read, where Claude checked these points itself, some
     against its own traced curves or against symbols already verified (`qa/curves-pilot-b1/review.md`); the Methods
     overview web page ("How each point was read and checked") gives the counts.
  4. `one-sided`: only one of the two readings holds the point, and the other AI system has not corroborated it.
  5. `pending-review`: the two readings disagree on the point (the values do not match within the sum of the
     bounds, or the two readings file one plotted symbol under different series), and the disagreement has not been
     settled.
  6. `audited`: the two readings had agreed on the point (status `agreed`), and then two human reviewers each
     answered `ok` on the point.
  7. `confirmed`: the point had any status other than `agreed`, and then two human reviewers each answered `ok` on
     the point. At version 1.0.0 the 256 `confirmed` points were earlier 167 `one-sided-verified`, 74 `resolved` and
     15 `one-sided`; none was `pending-review`, although the rule would also apply to a `pending-review` point.

  A point that a decision excludes (for example an interpolation across a visible gap in the drawn line, an estimate
  and not a reading) is removed from the file; `excluded` is therefore not a status of `observations.csv`. A
  decision can also keep a point's value and widen its reading bounds to cover the other reading's value (a peak on a
  flat crest, whose time is not well defined; D-030).

  The statuses `audited` and `confirmed` exist from 2026-10-30. The human reviewers' answers are rows of
  `qa/audits.csv`. Two `ok` answers on one point make the pair outcome `confirmed` (see Reviewer audits), which leads
  to the point status `audited` or `confirmed`, as items 6 and 7 say. The point status that the AI readings gave the
  point is kept in the `note` column after `audit:` (as `was <status>`). Any other pair outcome is written in the
  note and leaves the point status unchanged. A human reviewer's answer on a reading that a decision has since replaced at
  that sample (a row whose `source` ends in `-interp`) is written in the note as superseded and is not applied.
  `tools/build_observations.py --audits` applies these rules.

  **The values of `source`.** `source` names the AI reading whose value the row keeps: `claude` or `codex`. A third
  form, `<reader>-interp` (`claude-interp` or `codex-interp`), is used where a decision kept the other reading's trace
  instead of the canonical reading's trace: the value was interpolated on that reading's trace at the x value (the
  displacement) of the canonical reading's sample numbered `sequence`.

  **The order of the rows.** Points of both readings can be in one series (a marker or a curve end that only the
  non-canonical reading recorded), and `sequence` numbers the points of each reading separately. Within a panel and a
  series, the rows therefore keep the order of the canonical points file that `tools/diff_curves.py` writes, which is
  drawing order for the trace rows; sorting the trace rows by `sequence` or by x does not give the drawn curve. Two
  rows in drawing order may share an x value (two samples read at one time on a steep flank), so x is not strictly
  increasing.

- `series.json`: what is needed to interpret the points. `tools/build_batch_records.py <batch>` writes it, with
  `observations.csv`, for every record of a curve batch (a batch whose figures are read point by point). Its keys:

  1. `experiment_id`, `source` (the report volume), `figure_id`, `batch`, and `reading_rules` (the dated revision of
     `docs/CURVE-READING.md` the readings followed).
  2. `method`, which states how the points were read and compared, and the rule that chose the canonical reading of
     each panel: the reading with more verified lines, then the one whose lines lie closer to the ink, then, when the
     ink cannot separate the two, the first submission, which is Claude's. Every record of version 1.0.0 uses
     piecewise maps; an affine map (one straight-line map from pixels to values fitted to the panel's whole grid)
     served only as a check and chose no canonical reading.
  3. `panels`: each panel's quantities, units in the plot and in SI, and conversion factor. A panel entry may carry
     `relation` (a panel that re-plots another: Fig. 4-20 is derived from Fig. 4-19) and `note` (what a user of the
     panel's values must know, such as a misprinted axis label); a note may hold several sentences, one per line,
     and the record's web page gives a sentence shared by several panels once.
  4. `calibrations`: for each AI reading and panel, the residuals of its affine calibration (the root-mean-square and
     the largest misfit between the marked positions of printed values and one straight-line map), the anchor count `n_anchors` (the number of
     marked positions of printed values used in the fit), and `map`: the verified lines used, with their location
     errors, the lines not found on the ink, and the number of recovered lines (lines the AI reading left out, which a
     tool measured afterwards on the page).
  5. `points` (counts in total, by point status, by kind, by panel) and `audit` (the points human reviewers sampled,
     by pair outcome).
  6. `bounds` and `pixel_frame`: what the bound columns and the pixel columns mean, and which page image the pixels
     refer to.
  7. On some records only: `printed_labels` (text printed on a line, such as the unit weights at the ends of a density
     chart's lines; a label is not a point and has no row in `observations.csv`), `figures` and `breaks` (next two
     entries).

- A record from several figures (D-050). A vertical impact run, for example, has its force and displacement against
  time in Fig. 4-19 and its force against displacement in Fig. 4-20. Such a record numbers its panels across the
  figures: `panel` in `observations.csv` is the record's panel. Its `series.json` adds `figures` (`figure_id` is the
  first), gives each panel its `figure_id` and `figure_panel` (the panel number on the printed figure, which audit
  objects and `qa/<batch>/` files use), and keys the calibrations by figure and panel (`F4-20/cal-p1`). A one-figure
  record whose panel is renumbered is described the same way: each dynamic penetrometer record of Fig. 2-54 is its
  own panel 1, from the figure's panel 1, 2 or 3.
- `series.json` `breaks`: the explicit breaks of a drawn line, where the scan has no ink and both AI readings stopped
  (the dropout on Fig. 4-20). Each break gives the record `panel`, the `series_id`, the line samples `after` and
  `before` it (`source`, `sequence`) and the `reason`. The plots do not draw the line across a break, the record's
  web page names the break, and the comparison of the two readings never interpolates across it.
- A log or reciprocal axis (D-027: the Appendix A grain-size curves on log paper, the density charts with unit weight
  on a reciprocal scale): points are written in the printed unit; a reading bound on such an axis is the larger half
  of the interval mapped back from the plotting scale, and the SI conversion applies to the value, never to its
  logarithm or reciprocal.
- `runs.csv` and `runs.json` (kind `run-table`): written by `tools/build_run_table.py <batch>` from the cells on which
  two AI transcriptions of the table, Claude's and Codex's, agreed (`qa/<batch>/agreed.csv`, from
  `tools/diff_tables.py`). One row of `runs.csv` is one printed run, one physical test. A table not yet transcribed
  has no folder (at version 1.0.0, the drag tables of Figs. 4-6b to 4-16). The drag-table columns (`--family drag`,
  the default), in order:

  1. `experiment_id, run_number`.
  2. In SI: `D_m, d_m, VH_m_s, gp_bar_m_s2, Dr, unit_weight_N_m3, FD_N, FV_N, alpha_deg`, the derived
     `FD_over_d_gamma_Aft` and `VH_over_sqrt_dg` as printed, `FD_over_Aft_Pa`, `FV_over_Apt_Pa`,
     `bulk_density_kg_m3`. The symbols are the report's: footpad diameter D and depth d, horizontal velocity V_H, the
     bed's mean dynamic-penetrometer peak deceleration g_p bar (`gp_bar`; in `index.csv` a single reading is G_p,
     `gp_printed_g`), relative density D_r, unit weight gamma, drag and vertical loads F_D and F_V, pitch angle alpha,
     and the pad's horizontal and vertical frontal areas A_ft and A_pt.
  3. As printed: `D_in, d_in, VH_fps, gp_bar, gamma_pcf, FD_lb, FV_lb, FD_over_Aft, FV_over_Apt`, named by their
     printed unit (an exception to the `*_native` names of `observations.csv`). A column kept as printed in SI is not
     repeated.
  4. `status`, the run status: `agreed`, or `pending-review` where a cell has no agreed value or an unreadable digit
     (kept as `?` in the printed column, with the SI cell empty).
  5. `check`: the row's failures in the arithmetic check of the derived columns (`tools/check_drag_table.py`, report
     `qa/<batch>/arithmetic.md`): values outside the printed rounding, and heuristic flags on the footpad areas the
     row implies (a place to look, not an error). Empty when there are none.
  6. `audit`: the run's cells the human reviewers checked, in printed order, as `<printed column> <pair outcome> by
     <reviewer> (<chunk>)`; empty until a cell is audited (empty on every run at version 1.0.0). The run's `status` stays as the transcriptions left it,
     since the reviewers check only a few of its cells. `runs.json` `audit` counts the record's cells, the cells
     sampled and the cells two reviewers confirmed.

  A transcribed number carries the precision of its printing (half a unit of its last digit), not a reading bound;
  the diameters D and depths d are nominal set points, taken as exact. `d` is measured from the soil surface to the
  bottom of the pad at zero pitch (Fig. 4-4), held by locking the loading piston; whether the pad's pivot was free or
  clamped is not stated per run. The units of the two pressure columns are not printed; the batch's review
  (`qa/tables-s4-b1/review.md`) infers psi from their magnitudes and the other columns.

  Table 5-T3 (`--family mdrop --soil-family <RS|SS>`) has its own columns: `experiment_id, run_number` (the printed
  NASA Test No.), `bendix_drop_no`, `same_test_as` (the `single` mdrop record of the same drop's time histories,
  labeled with that NASA Test No., or empty), in SI `VV_m_s, Vh_m_s` (vertical and horizontal touchdown velocities,
  sign as printed; the `h` is lower case here, unlike `VH_m_s` of the drag tables), `tau_s` (time from model release
  to touchdown), `Dr`, `unit_weight_N_m3`, `phi_deg` (friction angle), `bulk_density_kg_m3`, then `soil_printed` and
  the printed `VV_in_s, Vh_in_s, gamma_pcf`, then `status`, `check` and `audit`. Here `check` stays empty: the
  verdicts of `tools/check_mdrop_table.py` (vertical velocity against g times tau, with Earth's gravity) are in `runs.json`, not on the
  runs. A column kept as printed (`tau_s`, `Dr`, `phi_deg`) keeps the printed digits, a leading decimal point
  included (`.298`), and a `?` the transcriptions could not read.

  `runs.json` names the figure, the method, the columns with their units and factors, the definitions of the derived
  columns or the table's legend as printed, the audit counts, and the arithmetic check's summary (for a drag table,
  the common factor between the two pressure columns and the runs flagged).

- `runs.csv` and `runs.json` of a WES wheel table (kind `run-table`, from 2026-11-25, D-057): written by
  `tools/build_wheel_table.py`, a builder apart from `tools/build_run_table.py` because the WES tables print blanks,
  dashes and average lines. The table id `W<report>-T<table>` (`W2-T8`) names the table in audit objects and in
  `qa/<batch>/` files without colliding with a table id of the 1968 report. Codex reviewed the design. How a table is
  read:

  1. Two AI transcriptions of the table, Claude's and Codex's, are compared token by token
     (`tools/diff_tables.py --mark-disputed --literal`): `.45` and `0.45` count as different readings, and a repeated
     key or a column that one transcription lacks stops the comparison. The number of lines on each sheet must equal
     the agreed inventory of the sheets (`qa/inventory-wes-b1/agreed-sheets.csv`).
  2. A disputed cell is read again by two fresh readers who see neither original transcription
     (`tools/settle_cells.py packet`); `qa/<batch>/settled-<table>.csv` keeps all four readings. A value counts when at
     least two of the four readings agree on it, at least one of them fresh, and no other value has as many; otherwise
     the cell stays unresolved and its SI value empty.

  The columns of `runs.csv`, in order:

  1. `experiment_id`, `line` (`<sheet>-<line on the sheet>`), `sheet_pdf_page`.
  2. `row_kind`: `pass` (one pass of the wheel in one test), `portion` (a further portion of a pass that has its own
     line elsewhere: the second groups of Report 2 Table 5, and the sand portions in Report 2 Table 6 of runs whose
     LSS portions are in Table 5), `pooled-pass` (a pass whose values average several tests, listed in
     `pooled_tests`), `average` (a printed average line, kept as printed; which lines it summarizes is not inferred),
     `load-case` (one load of a wheel in a static table), `heading` (a line that names a wheel, in Report 1 Table 5) or
     `unknown` (the transcriptions did not agree on what the line is).
  3. `test` (a wheel table) or `wheel` (a static table), then `identity_basis`: `printed` (the full test number is
     printed on the line); `abbreviation` (an abbreviated number such as `-064-6`, completed with the prefix of the
     full number printed at the head of its group, the nearest full number above on the same sheet); `continued` (a
     blank line directly below a pass of the same test with the pass number one higher, or a static table's line within
     its printed group); `second-group` (a blank-numbered pass right after the average line that closes a single test's
     group, which repeats that test's passes, with row kind `portion`); empty when the line's test is not identified.
     `identity_anchor` is the line where the full number is printed. Report 1 Table 5 adds `wheel`, `soil` (the soil
     condition) and `soil_basis`.
  4. `marks_printed` (the asterisks printed on the line) and `value_marks` (marks printed on single values, by
     column); where the table's footnotes give the marks a meaning, `marks_meaning`. Report 2 Tables 7 and 8 add
     `fender`: `yes` when a line of the identified test carries the mark that the footnote gives for a fender, `no` when
     the test's number is printed and no line of it is marked, `unknown` otherwise. Report 2 Table 5 adds
     `pooled_tests`, and Table 6 adds `same_run_as` (the record and line of the same run in Table 5).
  5. The values in SI, each a finite number or empty. Report 2 Tables 7 and 8: `speed_m_s, accel_m_s2, load_N`, the
     towed point `tow_PT_W, tow_slip, tow_sinkage_m`, the self-propelled point `sp_PN, sp_slip, sp_sinkage_m`, and at
     20 and 50 percent slip `s20_slip, s20_P_W, s20_M_Wre, s20_PN, s20_sinkage_m` and the same with `s50`. Report 2
     Table 5 has no load column (its caption gives 253 N) and two blocks of x-percent slip, `x1_` and `x2_`, in place of
     `s20_` and `s50_`; Table 6 has the speed and two constant-slip portions, `c1_` and `c2_`. Report 1 Table 5 prints no
     speed, load or sinkage, and adds `pn15_PN, pn15_slip` (the power number at the 15-degree point) and the
     constant-slip test block `cs_slip, cs_P_W, cs_M_Wre, cs_PN`. A static table of Report 2: `load_N, b_m, d_m, re_m,
     rr_m, h_m, h_loaded_m, deflection_m, delta, contact_pressure_Pa`; Report 1's static table adds the tire print
     `print_length_m, print_width_m, contact_area_m2` and has no width b. Slip is a fraction (the printed percent is in
     `*_slip_pct_printed`); P/W is the pull coefficient, M/(W r_e) the torque coefficient and PN the power number, as
     the reports define them; `runs.json` names each column's quantity.
  6. `si_empty`: why a value is empty, by column: `dash` (printed where no value is given), `unreadable`,
     `unresolved`, `text` (words printed in a value column, such as "-- No Go --") or `not-a-number` (a malformed
     number, such as "0 55" printed without its decimal point); a blank cell is not listed.
  7. Every transcribed cell as printed, in `<column>_printed`.
  8. `status` (`agreed`; `resolved` when every disputed cell was settled; `pending-review`), `unresolved`,
     `human_check` (whether a person has checked the line), `audit`, and `record_check_status`, the record's check
     sentence.

  `runs.json` adds the identity and average rules, the marks with their footnote meaning, and `check_status`: counts
  over the numeric value cells (blanks, dashes and identifiers excluded, unresolved cells included), the cells people
  checked (any recorded answer) and the cells two people confirmed, and the sentence that every web page of the source
  shows: "Two independent AI transcriptions, compared. Human check pending. People have checked k of N values (c
  confirmed by two people); K values unresolved." The data record no calibration or held-out roles for these tests
  (D-028).

## Figures index (`corpus/<source>/figures.csv`)

The figures index has one row per figure or table of the report (one row per scanned page for an item printed over
several pages): `corpus/1968/figures.csv` for Volume I, `corpus/1968-vol2/figures.csv` for Volume II.
`tools/build_figures.py` builds each file from two inventories (the lists of figures and tables that Claude and Codex
each made from the page images without seeing the other's list) and a resolutions file (`qa/<batch>/resolutions.csv`:
id, column, value, status, note) for the cells on which they differ. The sidecar `figures.json` lists the rules, each
cell's status and note, and the other AI system's text for every descriptive cell that differs.

Columns of `corpus/1968/figures.csv`, in order: `id, kind, title_as_printed, printed_page, pdf_page, section,
test_type, soils, states, apparatus, rate_or_dynamics, data_form, panels, curves, trace_classes, x_quantity, x_unit,
x_unit_as_printed, x_axis_type, y_quantity, y_unit, y_unit_as_printed, y_axis_type, legend_entries, rotation,
in_scope, transcribe, priority, mcc_relevant, relation, relation_target, status, notes_claude, notes_codex`.
Volume II has `appendix` (A, B, C) in place of `section`. In Volume I, `section` (III to VI) and the two relation
columns are empty on the Section II rows: the first inventory batch, of Section II, had no such columns. Most columns are free text in words: `soils` and `states` (the soils and
bed states shown), `apparatus`, `rate_or_dynamics` (the loading rate, or whether the test is quasi-static or
dynamic), `legend_entries` (the legend as printed), and the notes. `panels` counts the sets of axes, `curves` the
response series (convention below), and `rotation` gives the angle in degrees (0 or 90) by which the item is printed
sideways. `test_type` here holds words (`load penetration`), not the codes of `index.csv` (`lpt`).

**Ids.** In Volume I a figure is `F<section>-<n>` and a table `T<section>-<n>`; the printed `TABLE 5-T2` is `T5-2`.
In Volume II (`corpus/1968-vol2/`) a numbered figure keeps its printed number with the appendix letter (`FA-12`,
`FC-1B`). Appendix B reproduces a report by the IIT Research Institute (IITRI) of Chicago, to which Bendix
subcontracted the sonic modulus tests; its figures, numbered 1 to 8 there, are `FB-1` to `FB-8`. An unnumbered table
is identified by the page locator `TA-pNNN`, NNN being the PDF page where the table starts (the chemical analyses and
normative mineral tables of the soil specifications). An item continued over several scanned pages has one row per
page: the first keeps the printed id, the others add `-pNNN` (`T5-2-p309`, the continuation of Table 5-T2;
`F5-2-p285`, the second frame of a foldout).

**Relations.** `relation` and `relation_target` (targets separated by `;`) link a row to rows of either volume, with
the vocabulary `same-as` (the same test or tests), `reproduces` (the same content printed again, as the four figures
printed again under another soil or in the other volume), `derived-from` (the row's data came from the target: FC-16 derives from the
five figures it names), `unresolved` (a plausible but unconfirmed link) and `none`. When one inventory says `none` and
the other states a relation, the stated relation stands (absence is not a reading), cell status
`vocabulary-resolved`. Every link between the volumes sits on a Volume II row. The `reproduces` links between the
volumes are: FA-3, FA-7, FA-19, FA-23, FA-27 and FA-39 `reproduces` F2-17, FC-1B `reproduces` F2-21 and FC-23
`reproduces` F2-23. The `derived-from` links between the volumes follow.

Eleven cross-volume `derived-from` links point the wrong way, from an input to its result: the six Appendix A average
grain-size curves (FA-2, FA-6, FA-18, FA-22, FA-26, FA-38) carry `derived-from` F2-14, and the five IITRI sonic
figures FB-3 to FB-7 carry `derived-from` T2-3 (`qa/inventory-vol2-b1/review.md`). Read these eleven links backward:
Volume I's Fig. 2-14 (the average grain-size curves of the six basic soils) is drawn from the Appendix A curves, and
the moduli of Table 2-3 come from the IITRI figures. The fault is in these rows of `corpus/1968-vol2/figures.csv`, not
in the definition of `derived-from`; a later version of the data set is to correct them. The `derived-from` links of
`data/experiments/index.csv` point from the result to its inputs.

**Volume I, Sections III to VI** (read under D-050). Section VI prints its four tables as numbered figures (Figs. 6-4,
6-6, 6-8, 6-10: kind `figure`, data_form `table`). Each of the eight detail correlation drops (NASA Drops No. 1 to 8,
see Experiments) has two four-sheet figures, one row per sheet: measured histories with the report's computed curves
(Figs. 6-11 and 6-13 to 6-19), and computed curves alone at a higher strut damping (Figs. 6-12 and 6-20 to 6-26). A
history sheet is `in_scope` yes and `same-as` Fig. 6-10, the table of the eight drops (the drop's NASA and Bendix
numbers are in the row's notes), and, for NASA Drops 1 and 2, `same-as` the Section V figures of the same channels;
here `same-as` means the same test and channel, not the same trace, since the two printings have not been compared
and can differ. The computed-only sheets are `derived-from` Fig. 6-10 and `in_scope` no; Figs. 6-4, 6-6 and 6-8
reprint rows of Table 5-T2 and are `reproduces`, `in_scope` no. Batch `inventory-s6-b1` (Figs. 5-40 to 5-47 and 6-1
to 6-27, PDF 345 to 440) asked both AI systems for the controlled unit codes listed below, so `x_unit_as_printed` and
`y_unit_as_printed` are empty on its rows (`--unit-codes`); the printed form of the unit is in the notes.

**Vocabularies.**

- `x_axis_type`, `y_axis_type` (sidecar key `axis_type`): `linear | log | normalized | reciprocal | n/a`
  (normalized: a dimensionless quantity on a linear scale; reciprocal: the 1/gamma scale of the unit weight charts;
  `n/a`: no axes, as on a table or photograph).
- `x_unit`, `y_unit` (sidecar key `unit`):
  `inch | lb | psf | psi | pcf | g | s | mm | percent | deg | ksi | none | n/a`, with
  `ms | ft_s | in_s | in_s2 | deg_s | ustrain` added with the batches of Sections III to V (milliseconds, feet and inches per
  second, inches per second squared, degrees per second, microinches per inch) and `deg_s2` added with Section VI
  (degrees per second squared, the vehicle pitch acceleration). `lb` is pound-force (a load). `g` is acceleration in multiples of the acceleration
  of gravity (the dynamic penetrometer decelerations of Figs. 2-54 and 2-55), never gram. `none` marks a dimensionless
  axis, and two panels in different units give one unit per panel (`psf;inch` on FC-1B). The printed spelling is kept
  in `*_as_printed` (except on the rows of batch `inventory-s6-b1`, above). An axis multiplier such as "x 10^-3",
  "(x 10^1)" or a leading "1,000" belongs to the quantity: it is stripped before the unit is normalized, and the
  printed spelling in `*_as_printed` keeps it. When the build compares the two inventories' printed spellings, a
  value with an underscore (`in_s`) is a controlled code, never a printed spelling.
- `test_type`: `grain size | density | bed preparation | direct shear | triaxial | load penetration | dynamic
  penetrometer | drag | impact | model drop | sonic | soil model | soil properties | apparatus | other` (`model
  drop`: the 1/6-scale LM model landings of Section V).
- `data_form`: `table | curve | schematic | photo | text | mixed`.
- `trace_classes`, one or more separated by `;`: `measurement-markers | recorded-trace | author-fit | computed |
  schematic | setup-evidence`, or `n/a` (the twelve unnumbered tables of Appendix A).

Three columns carry judgment. Both AI systems assigned them in their inventories, under rules fixed on 2026-10-07, and the
build reconciled the two:

- `in_scope` (`yes | maybe | no`): whether the item carries numbers to extract into `data/` (`maybe`: undecided; the
  scope rule says no more).
  `transcribe` is `yes` on every row, so photographs and conceptual charts reach the page transcriptions without
  being "in scope" for extraction.
- `priority`: 1 = needed for the first comparisons of a simulator with the tests (the direct shear tests,
  load-penetration tests with a known bed state, the dynamic penetrometer records and their correlation, the soil
  tables); 2 = needed to set up or interpret those tests (bed preparation, effects of the bin and its walls, series
  at different rates, the change of a soil with reuse); 3 = context only.
- `mcc_relevant` (`yes | maybe | no`; MCC: the Modified Cam-Clay soil model, which carries loading history): `yes`
  only when the figure shows the same material after different loading or handling histories with a different
  response, plus the figures that give the bed states needed to read those figures; `maybe` for the dilation panel
  of a direct shear data sheet. The column answers one question:
  whether any test demands a history-dependent model.

Conventions fixed in the Volume II batch (2026-10-07) and applied from then on:

1. A photograph has 0 panels, 0 curves and priority 3.
2. A plot with an inset table of numbers or printed fit parameters is `mixed`; a data sheet whose legend lists the
   test identities is `curve`.
3. A figure or table that reproduces another is `in_scope` no and priority 3 (the first printing holds the numbers;
   the page is still transcribed). Exceptions: the eight Volume II rows that reproduce a Volume I figure (see
   Relations) are `in_scope` yes, priority 1, since their Volume II printing is the one read into `data/`. TA-p035 and
   TA-p090, chemical analyses printed again, are `in_scope` yes (priority 3) against this convention: both
   inventories marked them in scope and no rule changed that; no data file uses them.
4. A chemical analysis is priority 2 (material identity, not a simulation input).
5. A normative mineral analysis of a reference rock is not soil data (`in_scope` no, priority 3).
6. A per-soil summary curve derived from primary figures is priority 2 when the primaries are 1.
7. A computed curve is `in_scope` no, except Fig. 6-27 (`in_scope` maybe), which plots computed minus measured
   footpad penetration depth for the eight detail correlation drops.

Curve-count convention: every drawn line is a trace, including each boundary of a shaded or bracketed range; markers
and the fitted line through them are one response series (range bars on a marker are part of the marker);
construction guides are not counted.

The figures index row status (`status`): `agreed` (every reconciled cell agreed), `resolved` (some cells settled by a
vocabulary rule, a page re-read, a convention or a scope rule, each recorded in the sidecar), `provisional` (a count
or grade to be done again at extraction or decided by the project lead), `pending-review` (a cell left empty for lack
of a resolution; the tool then fails, so no committed row has it), and `one-sided-verified` (a row that only one
inventory listed, verified against the page image and entered by a row decision). Cell statuses in the sidecar:
`agreed`, `vocabulary-resolved`, `resolved`, `convention`, `rule`, `provisional`, `pending-review`,
`one-sided-verified`.

**Known quirks of the report** (printed slips and naming traps a user of the data meets), with what the data set did
about each:

1. "SS" in a soil designation is silica sand, but "SS Drag Tests" (Fig. 2-60, printed 2-102, PDF 127) and the test
   numbers "SSD" mean subscale drag. The record ids use `ssd` for subscale drag tests.
2. LPT 27 is captioned RS Dense in Fig. 2-29 (printed 2-55, PDF 80) and RS Intermediate in Fig. 2-43 (printed 2-78,
   PDF 103).
   Record `b68-lpt-027` has `soil_no_status` `conflict` and no soil number.
3. The ordinate of Fig. 2-34 (printed 2-65, PDF 90) is printed "Lbs. x 100" although the ticks and the printed slope
   are in pounds. Records `b68-lpt-087` and `b68-lpt-088` read the ticks as pounds and ignore the "x 100".
4. Table 1-1 (printed 1-6, PDF 20) prints the unit weight of soil 4 as 50.5 pcf where Table 2-3 prints 50.6. `materials.csv`
   holds Table 2-3's 50.6; Table 1-1 is not read into `data/`.
5. Volume II binds the Appendix C computer plots out of order (PDF 147 is printed C-35, PDF 148 is C-34, PDF 149 is
   C-33), and Appendix B keeps the IITRI report's own page numbers. `corpus/1968-vol2/page-map-corrections.csv` gives
   the right printed page for each.
6. Fig. A-45 (printed A-91, PDF 92), captioned "Photomicrograph RSM Soil" under soil 12 (RSM-b), is the same
   photograph as Fig. A-17 (printed A-35, PDF 36) under soil 5 (RSM-a). The figures index marks FA-45 `reproduces`
   FA-17; no data come from photographs.
7. The chemical analysis of Volcalite (the source name the specifications give the red scoria of RS) is printed seven times, with two different typesetting
   slips: printed A-72 (PDF 73) drops the MgO line and prints 5.58 against CaO, and printed A-81 (PDF 82) prints MgO
   1.61 and drops Na2O. The analysis of the clay is printed twice, with iron oxide 1.1 (printed A-72) against 1.2
   (printed A-81). The page transcriptions keep each printing as printed; the chemical analyses are not in `data/`.
8. The computer-fitted envelopes (Figs. C-8 to C-15, printed C-24 to C-37) print an inset with "Angle of Friction",
   "Tan Theta" and "Cohesion", and their axis numbers are in tens of psf ("PSF (x 10^1)"). The data set multiplies
   the axis numbers by 10, so `x_native` and `y_native` hold psf.
9. The data sheets of Figs. C-7B and C-7C (RSM-b, printed C-22 and C-23) give loads in psi, where the other data
   sheets of Appendix C use psf, and have no dilation record; the report does not say whether another apparatus was
   used. The records keep psi as the unit of the plot and convert to Pa.
10. The SS series at Dr .30, .48 and .77 in Figs. C-5A and C-20 are credited to Bendix report MM-65-2 (as printed on
    printed C-15, PDF 129), not to this study. Their records (`b68-ds-fc-5a-dr30`, `-dr48`, `-dr77`) name MM-65-2 in
    `apparatus` and in the notes.
11. The sonic moduli of soils 5, 10 and 12 in Table 2-3 are estimates, not measurements (printed A-41, A-79 and A-93;
    PDF 42, 80 and 94). `specifications.csv` marks them with the qualifier `estimated, not measured`;
    `materials.csv` gives Table 2-3's values without that mark.
12. The specification text gives the friction angle phi of soil 11 as about 38.3 degrees (printed A-84, PDF 85) and
    of soil 12 as about 37 degrees (printed A-93, PDF 94), where Table 2-3 prints 42 and 48. The data set keeps both
    (Materials).
13. Soil 12 was rolled "10 passes per two inch layer" according to its specification (printed A-93, PDF 94), where
    Volume I says "twenty-four passes" (printed 2-113, PDF 138). `specifications.csv` holds the 10 passes; the Volume
    I text is in its page transcription.

## Reading bounds and agreement

A reading bound is a half-width in the units of the plot: how precisely a point could be read off the printed
figure, not the uncertainty of the experiment, and not a standard deviation. Each AI system gives each point a pixel
bound (2 px for a clean marker center, half the line thickness on a trace, half the symbol size where symbols
overlap, wider where a symbol sits on another mark; `docs/CURVE-READING.md`); the piecewise map turns that pixel box
and the location errors of the two verified lines around the point into the reading bound ("How a reading bound is
computed" under `observations.csv` above).

`tools/diff_curves.py` compares the two AI readings point by point on the values in the units of the plot, log axes
included (their bounds are already mapped back from the log scale). Matched markers and gridline points agree when
`|xA - xB| <= bxA + bxB` and `|yA - yB| <= byA + byB` (`bxA`: reading A's x bound). A trace sample agrees with the
other reading's trace, interpolated at the same x, when `|y - y_interp| <= byA + byB + |slope| (bxA + bxB)`, so the x
bounds count on steep curves. A peak is compared in y only. Before the comparison, a mechanical check removes any
trace sample that has no ink of its own line within 2 px (the off-ink check, D-031, D-032). Printed numbers (tables)
must agree exactly after typography normalization (spacing, dash and quote glyphs, a leading zero, thousands
separators; `tools/diff_tables.py`).

Agreed points take the point status `agreed`. A curve disagreement is resolved (`resolved`: a re-reading of the scan
settled the point), excluded (the point is removed) or left pending (`pending-review`); the `observations.csv`
passage defines all seven point statuses. Readings are never averaged; the canonical reading of each panel is the one
named by the rule recorded in `series.json`. Human reviewers then check a sample of the points, drawn figure by
figure. A point the two AI readings agreed on becomes `audited` when two human reviewers answer `ok` on it; any
other point becomes `confirmed` the same way.

### Reviewer audits (`qa/audits.csv` and `qa/audits/`)

`qa/audits.csv` holds one row per human reviewer and point actually checked by that reviewer, with the columns:

1. `batch`: the batch of the point.
2. `object`: the point, as `<figure_id>/<panel>/<series_id>/<point_kind>/<source>/<sequence>`. `sequence` numbers
   the points of the AI reading named in `source`, so an audit stays with its point when a later run of the comparison
   changes the canonical reading. A cell of a transcribed table is `<table>/1/<column>/cell/agreed/<row key>` (D-050; no
   such row at version 1.0.0).
3. `column`: what was asked: `position` for a curve sample or a compare row (below), `position+identity` for a
   symbol (its place and which test it belongs to), `position+value` for a table cell. A symbol whose identity answer
   was voided (listed in `qa/audits/voided.csv` for that chunk) keeps only `position`; its identity question was asked
   again of another reviewer, so the file never holds the same object and reviewer twice.
4. `auditor`: the reviewer (initials in the repository, a code R1 to R4 in the public copy).
5. `date`.
6. `outcome`: the reviewer's answer: `ok`, `problem`, `cannot tell`, or `unreadable` (a returned answer that could
   not be read as one of the other three; not the same as a value the report prints illegibly).
7. `note`: the chunk and the reviewer's packet, then the reviewer's comment. In `chunk W1-07 (R1-D)`, `W1-07` is
   chunk 07 of wave 1, `R1` the reviewer (initials in the repository, the code in the public copy) and `D` the
   letter of that reviewer's packet.

The file is append-only. At version 1.0.0 it holds 3,360 answers: 2,834 `ok`, 219 `problem`, 298 `cannot tell` and 9
`unreadable`.

A point's pair outcome combines all its reviewers' answers. It is computed by `pair_outcome` of
`tools/ingest_review.py` when a report is made and when the data files are built: `tools/build_observations.py` writes
it into the point's `note` in `observations.csv` (`audit: <pair outcome> by <reviewers>`) and counts it in
`series.json` (`audit`, `by_pair_outcome`), and `tools/build_run_table.py` writes a cell's pair outcome into the
`audit` column of `runs.csv` and counts it in `runs.json`. The pair outcomes are: `confirmed` (two or more answers, all ok), `flagged` (two or more
answers, all problem), `split` (at least one ok and at least one problem), `cannot-tell` (two or more answers, all
cannot tell; the pair outcome is hyphenated, the single answer is not), a mix
named by its answers, such as `ok + cannot tell` (the definite answers agree, and another reviewer could not tell or
gave an unreadable answer), or `single (<answer>)` (one answer so far; one problem answer alone is `single
(problem)`, not `flagged`, and one cannot tell answer alone is `single (cannot tell)`). The pair outcome `confirmed` is not the point status `confirmed`.

**How points are sampled.** The audit runs in waves, each one round of packets to the human reviewers.
`tools/make_audit_packet.py plan` samples the figures of the batches named for the wave, taking from each figure, in
this order:

1. Compare rows: points ranked by the absolute difference in y between the two AI readings divided by the canonical
   reading's y reading bound; the 6 highest, plus all the remaining points whose ratio is above one. The reviewer
   says which reading lies on the printed mark.
2. Every point whose point status is then `resolved`, `one-sided` or `pending-review`.
3. Up to 10 `one-sided-verified` points, spread over the figure's series.
4. `agreed` markers and trace samples, spread over the series, until the figure's quota is reached.

Feature points (first, last, peak and knee points) are never sampled, also under item 2. A figure's quota is
proportional to the square root of its point count, never below the number of points items 1 to 3 select, and the
quotas add up to the wave's budget: the number of chunks of new points times about 60 points per chunk. Each chunk also carries
seeded attention checks whose answers are known; a return that misses one is recorded only
if the project lead accepts it. Each figure has so far been sampled in one wave only; a later wave samples figures not
sampled before and repeats chunks for second reviews, but draws no new sample from a figure already sampled, so a point that took its status after its figure was sampled is in the sample
only if it had been drawn before.

Of the 11,688 points of version 1.0.0, 1,079 had the point status `resolved`, `one-sided` or `pending-review` from the
AI readings, the statuses that item 2 samples in full; the other points were `agreed` or `one-sided-verified`, which
items 1, 3 and 4 sample in part. The table counts those 1,079 points by that status (a point human reviewers have since
confirmed counts under its earlier status) and by whether a human reviewer has answered on them:

| Points | `resolved` | `one-sided` | `pending-review` |
|---|---|---|---|
| all | 217 | 836 | 26 |
| with at least one human reviewer's answer | 111 | 45 | 12 |
| without one: feature points, never sampled | 79 | 24 | 12 |
| without one: batch not yet in a wave (`curves-appa-b2`, `curves-s2-b4`, `curves-s4-b1`, `curves-s5-b1`) | 19 | 221 | 2 |
| without one: sampled in wave 6 (answers due 2026-12-01) | 5 | 12 | 0 |
| without one: status taken after wave 1 or 2 sampled the figure, mostly through the off-ink check of 2026-10-30 (D-032), which removed a sample of one AI reading and so left the matching sample of the other reading `one-sided` | 3 | 534 | 0 |

For 3 of the 111 `resolved` points with a human reviewer's answer, the answers concern an earlier AI reading that a later
decision replaced; they are noted on the point and not applied, and the Methods overview web page counts these 3
apart. A point with two or more answers whose pair outcome is not `confirmed`, and a point whose single answer is
`problem`, are to go to a new blind adjudication by two AI systems on the scan (D-023); some of these points still
await it, and the data files do not record how many. The working detail of the audit (waves, chunks, voided answers, the files of
`qa/audits/`) is in `docs/MAINTAINING.md`.

### Typography rule for text cells

The rule applies to the text cells of `data/materials/materials.csv` (Table 2-3, the twelve test soils), built by
`tools/build_materials.py`. When the two AI systems' transcriptions of a text cell differ only by a hyphen or a space at a printed line
break (for example "Wedron 4040 narrowly graded" against "Wedron 4040-narrowly graded"), the kept text has the printed
hyphen and no wrap space, and the cell is marked `typography-resolved`. Each such cell is listed in the review packet
`qa/materials-b1/review.md` for a person to confirm the rule's result; the answer column of
`qa/materials-b1/confirmed.csv` is still empty. Any other text difference is a disagreement for review.

### Cell and row status vocabulary

Cell statuses of `data/materials/materials.csv`, recorded in the sidecar `materials.json`: `agreed` (identical after
typography normalization), `typography-resolved` (rule above), `uncertain` (identical readings, but both AI systems
flagged the glyph; listed for review), `pending-review` (readings differ; the cell is left empty in `data/`). The
materials row status (`status`): `agreed` when every cell is agreed; `resolved-with-notes` when some cells are
typography-resolved or uncertain; `partial` when any cell is pending review. The review packet asks a person to
confirm a listed cell or, where the scan does not support one value, give an interval (answers `confirmed` or
`interval` in `qa/materials-b1/confirmed.csv`; this `confirmed` is neither the point status nor the pair outcome). No
answer has been given yet, and no tool writes such answers into `data/`, so no cell carries either word.

## Corpus pages (`corpus/<source>/pages/pNNNN.md`)

One file per page of the report (NNNN: the PDF page), transcribed under `docs/PAGE-TRANSCRIPTION.md`: Claude and
Codex each type the page from its 300 dpi image, `tools/diff_pages.py` compares the two, and each difference is
settled by a re-reading of the page, recorded in `qa/<batch>/decisions.csv` (page, diff_id, use, note; `use` is `a`
for Claude's transcription, `b` for Codex's, or `text` for a text the decision gives). The page is written from
Claude's transcription (or Codex's, where a decision says so) with the decisions applied.

YAML header, in order: `source, pdf_page, printed_page, sections, figures, tables, equations, rotation, image,
review_status, transcribers, batch, differences`. `review_status` is `agreed` (the two transcriptions matched),
`resolved` (every difference settled by a decision) or `pending` (a difference in a number, a reference, a symbol or
the header not yet settled; no page file has it at version 1.0.0). `transcribers` names both AI systems;
`differences` counts the differences found. Body: the page text as Markdown with LaTeX math; tables as Markdown
tables; per figure a block with `caption`, `axes` (label and unit verbatim per axis), `legend`, `description`. Curve
values are never in page files.

### Corpus indexes (`corpus/<source>/{contents,equations,symbols,glossary}.csv`)

Built from the page files by `tools/build_indexes.py` (deterministic; `--check` compares a fresh build with the
committed files). Every row carries `source`, `pdf_page`, `printed_page` and the page's `review_status`, so a row is as
trustworthy as the page it came from.

- `contents.csv`: `section, title, level` per printed heading (section numbers as printed; an unnumbered appendix
  title carries its letter). Inside an appendix, a section lettered on the page is prefixed with the appendix letter
  (`B/C` is section C, RESULTS, of the IITRI report reproduced as Appendix B, not Appendix C), and each Appendix A soil
  sheet is `A/soil n`. A page with no printed number has `printed_page` empty (the cover and title pages of the IITRI
  report); `unknown` is not used, because the absence is known.
- `equations.csv`: `number, latex, context` per display equation; `number` is the printed number beside it or empty;
  `context` is the end of the sentence that introduces it. Printed duplicates stay (Vol. I Section II numbers two
  different equations 3-1, printed 2-40 and 2-60).
- `symbols.csv`: `symbol, meaning, units, equation` per entry of a printed "where" list (`X = meaning`, or `X is the
  meaning` as in Appendix B); `equation` is the numbered equation the list follows, when there is one.
- `glossary.csv`: `term, definition` from the report's own list of abbreviations (Vol. I 2.1.1); a definition printed
  without its term keeps `term` empty (the "Dense" entry on printed 2-2).

## Insights (`insights/`)

Five Markdown files of cited notes, each citation beside its finding in the form given under "Page identity". Two
mainly collect the judgment, caveats and recommendations of the report's authors:
`1968-section-2-soil-selection-and-control.md`, `1968-vol2-appendices-soil-specifications-and-shear.md`. Three compare
figures read into `data/` with the numbers the report prints:
`1968-vol2-appendix-a-grain-size-curves-against-their-tables.md`,
`1968-vol2-appendix-c-computer-plots-against-printed-fits.md`, `1968-vol2-appendix-c-envelopes-against-data-sheets.md`.
Each note ends with a section `## About this note` (who wrote it, whether a person has reviewed it, the evidence it
rests on); `tools/build_site.py` requires that section and shows it first on the note's web page.
