Thermal Shutdown in Immersion-Cooled Racks under Flow Loss and Uneven Power Distribution

The workbench contains the data-center project at revision 04d7c1a4954fcd2624d3a6cebd4ec2f50a80dbd5 plus the delay, residual convection and verification scripts used for this paper. The GDS file is omitted pending library redistribution checks. Keep this bundle for author review. The standalone web viewer requires the parent repository's vendor directory. See workbench/README.md and STUDIES.md for build details and external solver dependencies.

Run in workbench on a working copy. Keep the original output files for comparison.
python check_paper.py
node delay.js > regenerated.csv
node residual.js > regenerated_residual.csv
python analyze.py
The analysis script reads full.csv and requires pandas. Compare regenerated.csv with full.csv, and regenerated_residual.csv with residual.csv. Trip time -1 means the latch remained open to service. In full.csv times are absolute. Residual delays are relative to 600 s.

Source map
Figures 1 and 8 use hall.png and carrier.png in out.
Figures 2, 4, 7, 10, 11 and 14 use the original chart panels of ThermoTwin.pdf pages 1, 2, 3, 7, 4 and 5.
Figures 3, 12 and 13 use thermal_studies.pdf pages 3, 1 and 2.
Figures 5, 6 and 9 use engineering.pdf pages 5, 4 and 1.
Tables 1–2 follow model.js. Tables 3–4 use pump.csv and convergence.csv. Table 5 uses full.csv. Tables 6–7 use scenarios.csv. Tables 8–9 use cht.csv and cycling.csv. Tables 10–11 use residual.csv and sensitivity.csv. Tables 12–16 use setup.rpt and hold.rpt, mapping.csv, channel.csv, cfd.csv and boiling.csv. Table 17 explains the model boundaries.
The archived OpenROAD, OpenFOAM, KiCad, ngspice and CalculiX results were inspected. Those toolchains were not rerun for this revision. The power mapping and inventory calculations were rerun using couple.js on copies of the source reports. The independent MAC check uses the CSV trace. No physical experiments or Ansys runs are claimed.

Before submission confirm full author names and contact emails, corresponding author, affiliations, funding, conflicts, code and artwork rights, figure provenance and the extent of human review in the AI declaration. Compare against the latest journal Word template. No similarity score or AI-detector result is included.
