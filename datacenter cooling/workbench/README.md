# ThermoTwin rack lab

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
  it and cooling are kWh, residual is maximum absolute energy imbalance per step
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

The external decks require solver verification. No 3D CFD, two-phase CFD,
package-scale FEM, measured calibration, or hardware certification is claimed.

Run `ccx silicon` to compare the restrained silicon cube at 75 C with
the analytical in-plane stress of -23.4722 MPa. sensitivity.csv sweeps
exchanger UA in W/K and demand in W for healthy EC100 PID operation.
