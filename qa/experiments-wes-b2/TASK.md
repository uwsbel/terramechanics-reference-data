# Blind index rows for two printed tables: WES M-71-10 Report 2 Table 7 and Report 1 Tables 5 and 4 (batch experiments-wes-b2)

You are one of two independent readers. The other reader works elsewhere; do not look for or use any other reading.
Your rows will be compared with the other reader's cell by cell, and disagreements are settled from the page images.
Read carefully, quote what is printed, and say what the report does not say rather than infer it. US English; no
em-dashes or en-dashes; SI units where you convert, but the `*_printed` fields are exactly as printed, with their units.

Work only inside this workspace (the folder holding this file); write everything under `out/`. Do not open any other
folder on the machine, in particular no repository, no `extractions/`, `qa/` or `.agent-related/` folder.

## The sources

1. Report 1: A. J. Green and K.-J. Melzer, "Performance of Boeing LRV wheels in a lunar soil simulant. Report 1:
   Effect of wheel design and soil", U.S. Army Engineer Waterways Experiment Station, Technical Report M-71-10,
   Report 1 (NASA CR-127695), 1971. Pages in `packet/rpt1/pages/pNNNN.png` (86 pages): Table 4, "Wheel Data", PDF 67
   (printed in inches, pounds and psi); Table 5, "Wheel Performance Data", PDF 68 to 71; Tables 1 and 2, the soil
   conditions and the soil data per test, PDF 54 to 65; the text roughly PDF 1 to 30.
2. Report 2: K.-J. Melzer, "Performance of the Boeing LRV wheels in a lunar soil simulant. Report 2: Effects of speed,
   wheel load, and soil", same series, Report 2 (NASA CR-129612), 1971. Pages in `packet/rpt2/pages/pNNNN.png` (97
   pages): Table 7, the flight-type wheel GM XV on LSS4, PDF 89 to 92; Table 1, the soil conditions, PDF 68; the text
   roughly PDF 1 to 60.

## Evidence (folder `packet/`)

- `rpt1/pages/` and `rpt2/pages/`: 300 dpi images of every PDF page. The tables are printed sideways.
- `rpt1/page-labels.csv`, `rpt2/page-labels.csv`: the printed page label of every PDF page (agreed by two readers).
- `rpt1/agreed-sheets.csv`, `rpt2/agreed-sheets.csv`: every sheet of every numbered table (agreed by two readers).
- `index-conventions.csv`: rows of the project's experiment index as an example, including the two WES rows already
  in it (`wes2-wheel-t8`, Report 2 Table 8, and `wes2-wstat-t4`, Report 2 Table 4): follow their form.
- `experiments-conventions.md`: the index's columns, kinds, test types and id scheme, with the rules for the WES
  wheel tables (read the paragraphs on `wheel`, `wstat` and the WES soil conditions).

## Output: `out/experiments.csv`

Three rows, in this order, with these columns:

```
experiment_id,source_id,kind,test_type,test_label_printed,soil_family,soil_no,soil_no_status,state_printed,dr_printed,unit_weight_printed_pcf,gp_printed_g,apparatus,penetrator_printed,bin_printed_in,loading,rate_printed,start_depth_printed_in,measured_channels,evidence,setup_status,mcc_relevant,priority,relation,relation_target,notes
```

1. `wes2-wheel-t7` (Report 2 Table 7), `wes1-wheel-t5` (Report 1 Table 5) and `wes1-wstat-t4` (Report 1 Table
   4). `source_id` `wes-m71-10-rpt2` or `wes-m71-10-rpt1`; `kind` `run-table`; `test_type` `wheel` or `wstat`.
2. `test_label_printed`: the table's caption as printed after the table number.
3. The wheel tables: `soil_family` `LSS`; `soil_no` the printed condition label when every test of the table is on one
   condition (Table 7: LSS4), else empty with `soil_no_status` `unknown`; `soil_no_status` `reported` when it is set;
   `state_printed` the condition label(s) as printed, in printed order, separated by `; `. `dr_printed`: the relative density of that condition as
   printed in the report (with where, in `notes`), empty if none. `unit_weight_printed_pcf` and `gp_printed_g`: empty
   unless printed in those units; a printed density goes in `notes` with its unit and location. Report 1 Table 4: soil
   columns empty (say in `notes` what the report says about how the static data were measured).
4. `apparatus`: the test facility and the carriage or rig, as the report names them. `penetrator_printed`: the wheel(s)
   as printed (designation, and fender where the table marks it). `bin_printed_in`: the soil test section's dimensions
   as printed, with the printed unit; empty if not printed. `loading`: the wheel loads of the table's tests, as printed,
   with the unit. `rate_printed`: the range of speeds printed in the table, with the unit, and the test techniques
   (the Type of Test codes) as printed. `start_depth_printed_in`: empty.
5. `measured_channels`: in words, what the table gives for each test and pass, and which other figures or tables of the
   report show these tests (name them).
6. `evidence`: `W2-T7`, `W1-T5` or `W1-T4`, plus any other table ids (`W2-T1`, `W1-T1`) and `text <printed page> (PDF <n>)` where the text
   adds a fact used in the row, separated by `;`.
7. `setup_status`: `complete` only if the setup is printed fully enough to reproduce the tests (wheel geometry and
   construction, the bed and its preparation and state, the load, the speed and the slip program, the gravity);
   otherwise `setup_incomplete`, and say in `notes` what is missing.
8. `mcc_relevant`: `no` unless the report says beds were reused or reloaded (say so). `priority`: 1. `relation`,
   `relation_target`: empty.
9. `notes`: short; the number of tests and passes printed, the soil condition's printed properties with their units and
   locations, anything printed differently in two places.

Quote every field that contains a comma.

## Also: `out/notes.md`

A section "Setup" per row: each setup fact you used, with its printed page and PDF page (cite as `WES M-71-10 Rpt. 1
(or 2), printed <n>, PDF <n>`), and what a simulator user setting up these tests as virtual experiments would still have to assume.

When you finish, report briefly: the three rows written, the setup facts the report leaves out, and anything you could
not do.
