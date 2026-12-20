Flow Restoration and Thermal Shutdown in a Simulated Immersion-Cooled Rack
Reproduction notes for author review

Source at https://github.com/Chirag-R-Karanth/EL_5th_Sem/tree/04d7c1a4954fcd2624d3a6cebd4ec2f50a80dbd5/datacenter%20cooling/workbench
Project files retained here for private verification. Verify permissions and figure origin before redistribution.

Use Node.js (tested with 24.24) and Python with pandas, NumPy and SciPy. Run in a working copy of this directory. Compare regenerated CSV files with the supplied versions.
node delay.js > full.csv
python analyze.py
node residual.js > residual.csv
mkdir out
python conjugate.py

analyze.py prints grouping, trip count, first trip delay, last surviving delay and monotonicity. A missing bound means every run tripped or none did. The value -1 in trip_s means no latch. Positive times are absolute seconds from startup. Subtract 600 for time from fault onset. The residual table already reports elapsed time.
The solver in model.js is unchanged. The residual script varies only the zero-flow bound in memory. The new scripts and tables are AI-assisted and require author review. They are separate from the original GitHub revision.

Tables 1–2 follow model.js. Tables 3–4 use archived pump and convergence data. Table 5 uses full.csv. Tables 6–7 use scenarios.csv. Tables 8–9 use cht.csv and cycling.csv. Table 10 uses residual.csv. Figure 1 uses hall.png, Fig. 2 the plot on page 1 of ThermoTwin.pdf, Fig. 3 the plots on page 3 of thermal_studies.pdf. Full original reports are included for context.
The rack cases, original standby grid and 7 duct runs were rerun. The 9 CalculiX simulations were read from project records. To repeat them separately, install CalculiX ccx and run python cycling.py after conjugate.py. The package temperatures do not originate from the rack transient.

Before submission
Confirm full author names and order, email addresses, corresponding author, institutional approval, funding, conflicts and permissions. Verify all reused artwork against SSRG policy. Complete the declaration with actual author oversight and review the methods and solver independently. Check the current Word template at https://www.internationaljournalssrg.org/IJECE/submit-article.html
AI policy https://www.internationaljournalssrg.org/forauthors/ai-policy-for-authors.html
Public exact-phrase searches and comparison with earlier drafts do not cover closed publisher or institutional databases. No Turnitin, iThenticate or AI detector report is included.
