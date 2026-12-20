# ThermoTwin design workbench

[Field transfer and refinement](out/refinement.pdf) · [Boiling playback](out/wall_boiling.gif)

[Thermal studies](STUDIES.md) · [CHT, boiling and package cycling report](out/thermal_studies.pdf)

Open **studio.html** in a WebGL-capable browser for the six-tank facility.
Select pump loss, press Fault −5 s, then Play. Repeat with Standby after 1 s.
The plan, tank and overview cameras share the CAD dimensions. Drag to orbit.
The same single-rack trace drives all six tanks. The CAD uses rectangular pipe
envelopes and indicates service space, without representing a hydraulic network.

Read out/engineering.pdf for the floorplan, carrier drawing and signal checks.
Read out/ThermoTwin.pdf for the stress cases, model limitations and CFD.
The outputs are tracked here. To refresh them from the independent results branch, copy
the results without switching the source branch.

```sh
git -C ../.. -c core.autocrlf=false archive --format=zip -o 'datacenter cooling/workbench/results.zip' thermotwin-results
unzip -o results.zip -d out
```

Keep the parent repository intact. The viewer uses the local Three.js and
OrbitControls files in immersion_cooling/web_app/vendor.

## Rack lab

Open index.html directly. The page runs offline. From this directory run
`node run.js` (tested on Node 26), then `Rscript --vanilla validate.R`,
`Scilex -nb -quit -f validate.sce`, and `matlab -batch validate_matlab`
where installed. Start with an empty out directory for new studies. Each
validator writes its own result only on success. Use git show
thermotwin-results:scenarios.csv to read the results branch without switching
the parent repository away from its source tree.

## Model and output dictionary

The rack model uses the project immersion_params.m constants for heat
capacities, flow, conductance, pump, PID, fluids and limits. It is a separate
Euler model with 16 equal-capacity zones sharing one well-mixed bath and one
exchanger. No lateral conduction or resolved fluid velocity. Initial temperatures
40/35/30 C, ambient 25 C. Peak demand from 300 to 1500 s. Faults affect
600 to 1200 s. The healthy case has no disturbance. Preview uses the schedule
60 seconds ahead. PID uses a bath sensor, whereas the shutdown latch assumes
independent, ideal junction and bath measurements. 75 C throttles demand by
20 percent. 82 C junction or 52 C bath latches IT off. These are study
settings only. Cooling continues after a trip except during an outage.

The hotspot gets 1.6 times average demand. The remaining zones get 0.96.
Assumed leakage is 5 percent at 40 C with exponential coefficient 0.015/K.
Residual convection at zero flow uses 8 percent of nominal h. These assumptions,
sensor drift, derating, imposed flow and failure durations need calibration.
Cooling power is accounted separately from the IT thermal balance. Pump
consumption uses actual flow cubed, a poor approximation for blocked pumps.

- scenarios.csv contains 30 minute tests at 0.5 s steps. peak is requested W,
  maxJ/maxB are C, trip is seconds from start (-1 means none), warning is
  seconds at or above 75 C, stress is MPa for ideal biaxially restrained silicon,
  it and cooling are kWh, served_pct is the percentage of integrated requested load served before leakage, residual is maximum absolute energy imbalance per step
  in joules. Compare energy together with throttling and trips.
- Named traces sample EC100 PID every five seconds and more often near onset.
  t is seconds, hot/b/x and T0..15 are C, flow kg/s, power/overhead and W0..15
  watts, g aggregate W/K, mpa restrained stress. Rows precede each update.
- convergence.csv varies the Euler step. Threshold overshoot depends on step size.
- benchmark.csv uses a separate one-second pump-loss run. R, Scilab and MATLAB
  recompute the thermal states from exported forcing. This tests numerical
  consistency only. It does not independently validate controls or physical accuracy.
- stack.csv uses benchmark temperatures and an interpolated middle layer for a
  fixed-ended 1D silicon/solder/copper bar with assumed constants. Negative axial
  stress is compression. This differs from the biaxial screening metric.
- channel.csv benchmarks a separate steady laminar parallel-plate flow calculation
  against the analytical solution. It does not supply rack flow.
- comparison.pdf shows IT energy and peak temperature by controller and fault.

## External solver handoffs

Source pdn.tcl inside OpenROAD after loading the design, libraries, activity,
power grid and supply settings. Set POWER_NET to the supply net. Prepare a
tab-separated power file with a header and two columns, instance and watts,
from matching instance-level power estimates. Run
`node import.js placement.tsv power.tsv`. Only listed instances contribute.
The importer converts normalized placement into four by four bins and rescales
the relative power distribution to rack demand as a sensitivity experiment.
A sparse design can give unrealistic temperatures. No PDK or chip data is bundled.
Run `ngspice -b rail.cir` for a separate illustrative supply transient.

The reference circuits and cube ran in the Debian workflow below. The separate
pdn.tcl importer remains for custom designs. The reference flow uses chip.tcl.

Run `ccx silicon` to compare the restrained silicon cube at 75 C with
the analytical in-plane stress of -23.4722 MPa. sensitivity.csv sweeps
exchanger UA in W/K and demand in W for healthy EC100 PID operation.

## Reproducing the reference design

The Windows host uses Node 26, R 4.6.2, Scilab 2027 and Edge. Linux commands
ran in Debian 13 under WSL. Run from this workbench directory. Scripts regenerate
named outputs and CAD files, so preserve manual edits before rebuilding.

1. Run `node run.js`, R and Scilab as above. Run `node facility.js` to export
   facility.scad from the shared geometry and check standby delays. Run
   `node browser-test.js` on Windows to test Edge playback and save the two views.
2. In Debian run `bash solvers.sh` and `bash timing.sh`. Required packages include
   octave, yosys, iverilog, ngspice and calculix-ccx. The local isolated ccx and
   libspooles fallback is under /opt/ttccx. The MATLAB-compatible script ran
   under GNU Octave 9.4. Native MATLAB remains untested.
3. Run `bash chip.sh`, `klayout -b -r layout.py` and then `node couple.js` on the
   host. The OpenROAD binary v2.0-17598-ga008522d8 is under /opt/twin/usr/bin.
   The platform directory /opt/twin holds NangateOpenCellLibrary.tech.lef,
   NangateOpenCellLibrary.macro.lef and NangateOpenCellLibrary.lib (the typical
   Liberty file), cells.gds and tech.lyt (FreePDK45.lyt). These files come from
   The-OpenROAD-Project/OpenROAD-flow-scripts, flow/platforms/nangate45. The local
   binary uses private OR-Tools, Python 3.10 and Tcl libraries stored there.
   Check reference library terms before distributing generated geometry.
4. Run `bash board.sh` with KiCad 9 and its pcbnew bindings. For the facility,
   use `openscad -o out/facility.stl facility.scad`. Dimensions are millimetres.
5. Run `python3 cfd.py` and `python3 cfd.py --tank` using Debian OpenFOAM 1912,
   NumPy and scikit-learn. Both studies solve laminar 3D velocity and then
   transport heat on frozen flow. The empty 833 L envelope differs from the
   650 L active volume of the rack model. Mesh dependence prevents sizing
   from these tests. The surrogate uses 0.02 and 0.04 m/s as training examples
   and holds out 0.03 m/s. The phase table is an energy balance only.
6. Run `python3 engineering.py` with matplotlib and trimesh. This regenerates
   both review PDFs and checks timing, dimensions and accumulator arithmetic.

## Electrical boundary

The 8-bit unsigned MAC accumulates modulo 2^24 on rising edges with synchronous
active-high reset. Icarus compares RTL and generic zero-delay synthesized gates,
checks the testbench stimulus window, and exports signals.vcd. Use GTKWave to
inspect it. The 100 MHz timing check is a single typical-corner OpenSTA estimate
with ideal clock, input delays 0.2–1 ns, output delays −0.02–1 ns, a five-unit
output load and estimated global-routing parasitics. No extracted SDF or PCB
signal-integrity test was performed. A final route check is distinct from LVS.

J1 and J2 are two hypothetical 1×24 socket strips. J3 and J4 are corresponding
1×24 test headers. See out/pinmap.csv and the square pin 1 markers. Q0–Q23
map to acc[0]–acc[23]. There is no voltage conversion, return plane, bypass
network, bare-die mounting or packaged module. VIO is a pass-through only.
Do not assume the 1.1 V internal core rail is a module supply requirement.
The board uses local footprints and error-level DRC. Physical validation,
a qualified package, thermal cycling and fatigue characterization remain open.
