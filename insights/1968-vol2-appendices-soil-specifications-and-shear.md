# Volume II appendices: soil specifications, shear tests and sonic moduli

Bendix Corporation's 1968 report for NASA, "Lunar Module (LM) Soil Mechanics Study" (AM-68-1), set out to relate soil
properties to the forces on the lunar module's footpads. Its Volume II (NASA CR-92215) holds three appendices: Appendix
A, a specification of each of the twelve test soils; Appendix B, the report of the Illinois Institute of Technology
Research Institute (IITRI report M6175) on moduli measured with stress waves; and Appendix C, the direct shear test
data. This note gives the caveats the appendices record, and Claude's comparisons of the appendices with Volume I.
Citations give printed page and PDF page of Volume II unless Volume I is named: "A-46, PDF 47" is printed page A-46,
the 47th page of the PDF file; a figure is always written "Fig." or "Figure".

The twelve soils of Volume I, Table 2-3 are: 1 RS loose, 2 PS loose, 3 RS intermediate, 4 RS dense, 5 RSM-a loose, 6
RC2 loose, 7 SS loose, 8 SS intermediate, 9 SS dense, 10 LSM intermediate, 11 LSM dense, 12 RSM-b dense. RS is red
crushed volcanic scoria, narrowly graded; PS white crushed pumice; RC2 red crushed volcanic scoria, broadly graded; SS
white silica sand. The mixtures are specified by weight: RSM-a, RS and crushed marble 5:7; RSM-b, RS and crushed marble
1:3; LSM, RC2-type cinders and a kaolin-type clay 1:1. RSM-a and RSM-b are different materials, not two densities of one
(A-34, PDF 35; A-73, PDF 74; A-82, PDF 83; A-90, PDF 91). A state refers to the relative density Dr, 0 at the
material's minimum density and 1 at its maximum.

## What a simulation needs to know about the twelve soils

Three moduli of Volume I, Table 2-3 are estimates, although the table's footnote says its moduli were "Measured by sonic
means at 4 psi confining pressure". Soil 5 (RSM-a loose) was not measured; its specification estimates 7,800 psi (54
MPa) "based on data for the other soils". Soil 10 (LSM intermediate) was not measured; its specification estimates
4,000 psi (28 MPa), below the 5,000 to 6,000 psi (34 to 41 MPa) measured on LSM at Dr 0.77. Soil 12 (RSM-b dense) was
not measured; its specification estimates "in the vicinity of 20,000 psi" (138 MPa). (A-41, PDF 42; A-79, PDF 80;
A-93, PDF 94; Vol. I Table 2-3, printed 2-16, PDF 41.)

Loose and dense LSM gave about the same friction angle in direct shear, 40 to 45 degrees, because the loose specimens
densified under the normal load before shearing. The authors give a band, "the estimated range of φ for Dr values
ranging from .40 to 1.00", instead of a curve; their chart of friction angle against Dr for LSM (Fig. C-21) draws it
as a hatched band between 40 and 45 degrees. The dilation
panel of the loose LSM data sheet (Fig. C-6B) shows the compression: at the highest normal load, 4,695 psf (225 kPa),
the specimen has contracted about 0.265 inch (6.7 mm) before shearing starts, and stays at 0.265 to 0.280 inch while it
shears. Volume I gives the diameter of the shear box, 2-1/2 inches (64 mm) (Vol. I printed 2-40, PDF 65); this note
found no specimen height in the report, so the contraction cannot be given as a strain. Claude's interpretation, not
the report's: a model that sets LSM's strength from the density as placed will misjudge it. (A-79, PDF 80; A-88, PDF
89; Figure C-6B, printed C-18, PDF 132; Figure C-21, printed C-43, PDF 157.)

The grain-size curves and densities of RC2 (soil 6) spread widely between samples, because particle sizes segregated
within and between beds, not because grains broke down: RC2 was moved with shovels, not through the vacuum system. Its
average grain-size curve combines used and unused soil. (A-49, PDF 50.)

The RS specifications warn that RS breaks down under handling and testing and ask for periodic sampling of the beds; the
SS specifications say SS was not appreciably altered; LSM and RC2 were moved with shovels. The specifications also
record how each soil's beds were rolled, and they use the word "pass" in two senses. This note says crossing for one
trip of the roller along the bin and round trip for a trip there and back. Appendix A gives "passes" for five soils: soil 3,
2 per layer; soil 4, 16; soil 8, 8; soil 9, 24; soil 12, "10 passes per two inch layer" (51 mm). For soils 10 and 11 it
counts crossings and names round trips: "rolled two times (one pass back and forth in the bin)", "six times (three
passes back and forth)". For soils 3, 4 and 8, Volume I gives the same numbers as crossings ("sixteen times (eight
passes back and forth)" for soil 4), so Appendix A's "passes" of those soils are crossings. For soils 9 and 12 neither
volume says which is meant, and the number of crossings is uncertain by a factor of 2. (A-24, PDF 25; A-32, PDF 33;
A-63, PDF 64; A-70, PDF 71; A-79, PDF 80; A-88, PDF 89; A-93, PDF 94; Vol. I printed 2-110 and 2-113, PDF 135 and
138.)

## Where Volume I's Table 2-3 and the specifications differ

The data file `data/materials/specifications.csv` holds every specification value with its page, and the generated
comparison `qa/specifications/table23-vs-appendix-a.md` sets six quantities of Table 2-3 (Dr, friction angle, modulus,
mean grain size, uniformity coefficient Cu, and D95, the size than which 95 percent of a sample by weight is finer) beside the specification's value for each of the twelve soils: 26 of the
72 pairs differ in the printed value. Claude also computed the Dr that each Table 2-3 unit weight gives on the soil's own density chart (Vol.
I equation 2-2): it matches the table's Dr within 0.04 for every soil except soil 7 (SS loose), whose 94.7 pcf (1,517
kg/m³) lies below every minimum density on the SS density chart (95.0 to 95.8 pcf) and gives Dr -0.05 (A-54, PDF 55).

Friction angles. The specifications give about 41 degrees for soil 1, 43.9 for soil 3, 47.9 for soil 4 and 29.8 for
soil 7, where Table 2-3 gives 40, 44.5, 47.3 and 29. They give about 38.3 for soil 11 and 37 for soil 12, where the
table gives 42 and 48. For soil 12 the curve of Figure A-48 supports the table (this data set's AI readings of the
curve give about 48 degrees at Dr 0.75 and 50 at Dr 1.0); for soil 11 the difference is unexplained. Soil 12's
placement also differs: 10 roller "passes" per two inch layer in Appendix A, "twenty-four passes" in Volume I. (A-5,
PDF 6; A-20, PDF 21; A-28, PDF 29; A-52, PDF 53; A-84, PDF 85; A-93, PDF 94; Figure A-48, printed A-96, PDF 97; Vol. I
printed 2-113, PDF 138.)

Grain size. Dxx is the grain size than which xx percent of the sample by weight is finer, and the uniformity
coefficient Cu is D60/D10. Table 2-3 prints one gradation for all four RS and PS rows: mean size 1.8 mm, Cu 1.7, D95
2.7 mm. The Appendix A charts give RS a mean size (D50) of 2.2 mm and a D95 of 2.8 mm, and PS a Cu of 1.6. For RC2 the
chart prints the average Cu as "2 5", which cannot be read as one number, with a range of 15 to 25, and a D95 of 5.0
mm; Table 2-3 gives a Cu of 17.0 and a D95 of 4.7 mm. The three SS charts (one chart printed three times) give a Cu of 1.5 and a
D95 of 0.6 mm (range over the samples 0.58 to 0.62 mm); Table 2-3 gives 1.3 and 0.52 mm. Table 2-3 heads its column "Mean Size μw", the charts
"Mean Size D50". Both name one quantity: Volume I defines the mean grain size (by weight) as D50 and says Table 2-3's
gradation parameters come from the averaged curves of its Figure 2-14 (Vol. I printed 2-26 and 2-28, PDF 51 and 53), so
the two volumes differ in value, not in definition. This data set's AI readings of the drawn curves (note "Appendix A
grain-size curves compared with their printed parameter tables") side with Appendix A on the RS mean size and D95, the
PS Cu and the SS and RC2 D95; for SS the drawn D60/D10 is 1.67, which matches neither source. (A-6, PDF 7; A-13, PDF 14;
A-46, PDF 47; A-53, PDF 54; A-60, PDF 61; A-67, PDF 68; Vol. I Table 2-3, printed 2-16, PDF 41.)

## What the shear data are

Appendix C credits its direct shear tests to the University of Notre Dame, with one exception noted on Fig. C-5A. Its
15 data sheets (Figs. C-1B to C-7C) hold 85 tests, each sheet one group of tests on one soil at one density range. A
data sheet plots shear stress and dilation against shear displacement, with each test's normal stress and unit weight in
the legend. The appendix adds hand-drawn failure envelopes (Figs. C-1A to C-7A, printed C-2 to C-21) and envelopes
fitted and plotted by computer (Figs. C-8 to C-15). Only one group (RS at Dr .50 to .57, Figure C-1B) is also in Volume
I, as Figure 2-21. The computer plots print "Avg. Density", "Angle of Friction", "Tan Theta" and "Cohesion"; several
cohesions are large (700 psf, 33.5 kPa, for dense RS) or negative (LSM loose). Claude's interpretation: the computer fits force a
straight line through peak stresses that are not linear in normal stress, and the hand-drawn envelopes are the authors'
own judgment, made by hand, of where the trend through the same peaks runs. (C-1, PDF 115; Figures C-8 to C-15, printed C-24 to C-37, PDF 138 to 151.)

The exception noted on Fig. C-5A: three of its four SS groups of the envelope Fig. C-5A (Dr .30, .48 and .77) have no data sheets and are
not among the 85 tests; the figure credits them to the Bendix interim report MM-65-2 on lunar landing dynamics, a source
of silica sand strength in its own right. The two RSM-b data sheets (Figs. C-7B and C-7C, 12 of the 85 tests) give
loads in psi and have no dilation record; the report does not say whether another apparatus was used. (C-1, PDF 115;
Figure C-5A, printed C-15, PDF 129; Figures C-7A to C-7C, printed C-21 to C-23, PDF 135 to 137.)

## What the sonic modulus data are

IITRI's modulus is E = ρc², with ρ the mass density and c the velocity of a stress wave along a triaxial specimen
confined by partial vacuum, at confining pressures up to about 14 psi (97 kPa). RS, PS, SS and RC2 (which IITRI's
Figure 6 labels "RC") were tested loose and dense, LSM at Dr 0.77, 0.995 and 1.04; neither RSM mixture was tested. The
loose states are not Dr 0: RS 0.30, PS 0.22, SS 0.26, RC2 0.02. IITRI calls the LSM results questionable, because the
soil's low permeability prevented a uniform confining pressure, and notes that E = ρc² neglects the Poisson's ratio
factor f(ν), an error under 10 percent for ν below 0.20. (IITRI report M6175, printed 1 to 3, PDF 104 to 106; Figures 3
to 8, printed 6 to 11, PDF 109 to 114.)

The "elastic modulus" of Table 2-3 is therefore a wave-velocity modulus, and IITRI warns that static triaxial moduli
"will generally differ by an order of magnitude" and dynamic stress-strain moduli "may differ by as much as a factor of
4". The wave's peak stress was "somewhat less than 2 psi" (14 kPa); loose specimens were poured through a slotted
funnel, dense ones vibrated. Claude's interpretation: a simulation that takes E from Table 2-3 uses a small-strain wave
modulus, not a static one. Claude's reading of IITRI's equations (2) and (3): ρc² is the modulus of a soil with no lateral
strain (the constrained modulus), and the general E = ρc² f(ν) has f(ν) at most 1 for ν from 0 to 0.5, so ρc² is an upper bound on E. (Printed 1
to 3, PDF 104 to 106.)

The Table 2-3 moduli of RS at Dr 0, 0.45 and 0.80 were not measured at those densities: IITRI tested RS only at Dr 0.30
and 0.99. This data set's AI readings of IITRI's Figure 3 (records `b68-sonic-fb-3-dr30`, `b68-sonic-fb-3-dr99`) give,
at 4 psi (28 kPa) confining pressure, 7.4 kips/in.² (51 MPa) at Dr 0.30 and 12.5 kips/in.² (86 MPa) at Dr 0.99. A
straight line in Dr through them gives 5.2, 8.5 and 11.1 kips/in.² (36, 59 and 76 MPa) at Dr 0, 0.45 and 0.80, close
to the table's 5,500, 8,600 and 10,900 psi (38, 59 and 75 MPa). Claude's inference: the table's RS moduli look
interpolated and extrapolated in Dr from IITRI's two curves; the report does not say how they were obtained. (Figure 3,
printed 6, PDF 109; Vol. I Table 2-3, printed 2-16, PDF 41.)

## Printing slips in the appendix pages

On IITRI's Figure 3 (RS) the modulus tick label between 9 and 7 is printed "3" where 8 belongs, so an axis calibration
must not use it. On Figure 5 (SS) the dense label reads "o.84", with a lowercase o, and the loose label's "0." is
broken (the value is 0.26). Figure 7 (LSM) includes a specimen at Dr = 1.04, denser than the maximum-density test.
(Printed 6, 8 and 10, PDF 109, 111 and 113.)

Each specification in Appendix A has four figures (photomicrograph, grain-size curves, density chart, friction-angle
chart), and the soils of one material reprint the same four figures under new figure numbers (soils 1, 3 and 4 for RS;
7, 8 and 9 for SS; 10 and 11 for LSM). The "RSM" photomicrograph under soil 12 (RSM-b) is the soil 5 (RSM-a)
photograph reused, though the two are different mixtures.

Two chemical analyses are reprinted with slips. Volcalite is the trade name of the red volcanic cinders (the RS and
RC2 material). On A-72 and A-81 its table has rows shifted, so that an oxide carries another oxide's values and one
oxide is missing. The clay's table gives iron oxide as 1.1 percent on A-72, which matches that table's total of 100.0
percent, and 1.2 percent on A-81. A value should be quoted from each table's first printing: Volcalite on A-2, pumice
on A-10, silica sand on A-50, clay on A-72 (that page carries the first printing of the clay table and a reprint of the
Volcalite table). (A-2, PDF 3; A-72, PDF 73; A-81, PDF 82; A-91, PDF 92.)

## About this note

Claude, an AI system made by Anthropic, wrote this note from the transcriptions of the pages of the three appendices
(`corpus/1968-vol2/pages`), which Claude and Codex (an AI system made by OpenAI) each made and then reconciled, and from
this data set's AI readings of the figures it names (the points that Claude and Codex each read off a figure without
seeing the other's result). No person has reviewed the transcriptions or the note. A sentence that begins "Claude's
interpretation" or "Claude's inference" gives Claude's judgment, not the report's.
