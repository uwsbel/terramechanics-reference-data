# Blind index rows for two printed tables: WES M-71-10 Report 2, Tables 5 and 6 (batch experiments-wes-b3)

You are one of two independent readers. The other reader works elsewhere; do not look for or use any other reading.
Your rows will be compared with the other reader's cell by cell, and disagreements are settled from the page images.
Read carefully, quote what is printed, and say what the report does not say rather than infer it. US English; no
em-dashes or en-dashes; SI units where you convert, but the `*_printed` fields are exactly as printed, with their units.

Work only inside this workspace (the folder holding this file); write everything under `out/`. Do not open any other
folder on the machine, in particular no repository, no `extractions/`, `qa/` or `.agent-related/` folder.

## The source

K.-J. Melzer, "Performance of the Boeing LRV wheels in a lunar soil simulant. Report 2: Effects of speed, wheel load,
and soil", U.S. Army Engineer Waterways Experiment Station, Technical Report M-71-10, Report 2 (NASA CR-129612), 1971.

## Evidence (folder `packet/`)

- `pages/pNNNN.png`: 300 dpi images of every PDF page (97). The tables are printed sideways.
  - Table 5 (PDF 83 to 86): Phase I, the GM XIII wheel on soil condition LSS4, wheel load 253 N.
  - Table 6 (PDF 87 to 88): Phase I, the sand (Yuma) portions of the same tests.
  - Table 1 (PDF 68): the soil conditions. Tables 2 and 3 (PDF 69 to 81): soil data per test.
  - The text (roughly PDF 1 to 60) describes the wheels, the soil, the facility, the test techniques and the results.
- `page-labels.csv`: the printed page label of every PDF page (agreed by two readers).
- `agreed-sheets.csv`: every sheet of every numbered table, with its PDF page (agreed by two readers).
- `index-conventions.csv`: rows of the project's experiment index as an example, including the WES rows already in it
  (Report 2 Tables 4, 7, 8 and Report 1 Tables 4, 5): follow their form.
- `experiments-conventions.md`: the index's columns, kinds, test types and id scheme, including the rules for the WES
  wheel tables (read the paragraphs on `wheel`, `wstat` and the WES soil conditions).

## Output: `out/experiments.csv`

Two rows, in this order, with these columns:

```
experiment_id,source_id,kind,test_type,test_label_printed,soil_family,soil_no,soil_no_status,state_printed,dr_printed,unit_weight_printed_pcf,gp_printed_g,apparatus,penetrator_printed,bin_printed_in,loading,rate_printed,start_depth_printed_in,measured_channels,evidence,setup_status,mcc_relevant,priority,relation,relation_target,notes
```

1. `wes2-wheel-t5` (Table 5) and `wes2-wheel-t6` (Table 6). `source_id` `wes-m71-10-rpt2`; `kind` `run-table`;
   `test_type` `wheel`.
2. `test_label_printed`: the table's caption as printed after the table number.
3. Table 5: `soil_family` `LSS`, `soil_no` `LSS4`, `soil_no_status` `reported`; Table 6: `soil_family` `YUMA`, `soil_no`
   `YUMA`, `soil_no_status` `reported`; `state_printed` the condition as printed in the caption or table. `dr_printed`: the relative density of that condition as
   printed in the report (with where, in `notes`), empty if none. `unit_weight_printed_pcf` and `gp_printed_g`: empty
   unless printed in those units; a printed density goes in `notes` with its unit and location.
4. `apparatus`: the test facility and the carriage or rig, as the report names them. `penetrator_printed`: the wheel(s)
   as printed (designation, and fender where the table marks it). `bin_printed_in`: the soil test section's dimensions
   as printed, with the printed unit; empty if not printed. `loading`: the wheel loads of the table's tests, as printed,
   with the unit. `rate_printed`: the range of speeds printed in the table, with the unit, and the test techniques
   (the Type of Test codes) as printed. `start_depth_printed_in`: empty.
5. `measured_channels`: in words, what the table gives for each test and pass, and which other figures or tables of the
   report show these tests (name them).
6. `evidence`: `W2-T5` or `W2-T6`, plus any other table ids (`W2-T1`, `W2-T3`) and `text <printed page> (PDF <n>)` where the text
   adds a fact used in the row, separated by `;`.
7. `setup_status`: `complete` only if the setup is printed fully enough to reproduce the tests (wheel geometry and
   construction, the bed and its preparation and state, the load, the speed and the slip program, the gravity);
   otherwise `setup_incomplete`, and say in `notes` what is missing.
8. `mcc_relevant`: `no` unless the report says beds were reused or reloaded (say so). `priority`: 1. `relation`,
   `relation_target`: Table 5 `derived-from` `wes1-wheel-t5` (its first block reprints averages of Report 1's tests 026-6
   to 028-6); Table 6 `same-as` `wes2-wheel-t5` (the sand portions of the same tests).
9. `notes`: short; the number of tests and passes printed, the soil condition's printed properties with their units and
   locations, anything printed differently in two places.

Quote every field that contains a comma.

## Also: `out/notes.md`

A section "Setup": each setup fact you used, with its printed page and PDF page (cite as `WES M-71-10 Rpt. 2, printed
<n>, PDF <n>`), and what a simulator user setting up these tests as virtual experiments would still have to assume.

When you finish, report briefly: the two rows written, the setup facts the report leaves out, and anything you could
not do.
