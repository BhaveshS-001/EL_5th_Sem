# Additional thermal and fatigue studies

All three tables contain simulation results. No hardware was tested.

- [Conjugate heat transfer](out/cht.csv) couples a heated 40 x 8 mm silicon, solder and copper stack to a 4 mm oil duct. At 3 W and 0.03 m/s the finest grid gives 66.88 C peak silicon and 31.79 C outlet. The model assumes steady laminar flow, constant properties and perfect interfaces.
- [Wall boiling](out/boiling.csv) uses OpenFOAM Euler-Euler wall boiling for a separate vertical channel. The dielectric cases use assumed vapour properties and uncalibrated correlations. The 50 kW/m2 peak void fraction changes substantially with the grid. These are transient sensitivity tests only.
- [Package cycling](out/cycling.csv) uses CalculiX for five simulated cycles on an 8 mm square bonded coupon. The CHT peak is transferred as a uniform high temperature. The accelerated case uses 95 C. Plastic strain increments measure cyclic deformation. A measured fatigue curve is required for lifetime predictions.

## [Three-page results review](out/thermal_studies.pdf)

Run the following commands from workbench in Debian with Python, NumPy, SciPy,
Matplotlib, CalculiX and OpenFOAM 1912 available. The scripts use out/ for output.

```sh
python3 conjugate.py
python3 boiling.py
python3 cycling.py
python3 study_report.py
```

For boiling.py, extract Debian's openfoam-examples package with dpkg-deb -x
into /opt/twin/examples. The code copies the reactingTwoPhaseEulerFoam RAS
wallBoiling example to a private temporary directory per case. The previous
phase.csv is a separate latent-energy calculation. These new runs solve two
interacting phases. The channel is not the six-tank CAD facility.

### Heat transfer

The custom finite-volume solver computes the fully developed pressure-driven
velocity profile and solves one steady energy system for three solids and
the oil. It uses harmonic thermal conductances and upwind advection with no
lateral heat loss. Conductivities in W/(m K) are 130, 50, 390 and 0.138.
The coolant uses 810 kg/m3, 2150 J/(kg K) and 0.0085 Pa s. There is no
temperature feedback into viscosity. The zero-load, half-load, interface
balance and analytical mixed outlet checks passed. The grid has 448, 3584
or 12096 cells. The finest two differ by 0.51 C in peak silicon temperature.
The nominal 3 W source is an illustrative package load, independent of the MAC.

### Two-phase flow

The 50 mm by 2 m vertical channel is one cell deep. The inlet is 1 m/s.
The heated wall operates from time zero. Six runs include water at 100 kW/m2,
an unheated dielectric control, 25 kW/m2 and three grids at 50 kW/m2.
The dielectric study uses the project liquid properties with a 332 K inlet,
assumed vapour molar mass 250 kg/kmol, Cv 950 J/(kg K), viscosity 12 microPa s,
Prandtl number 1 and a constant latent heat approximation anchored at
334.15 K and 101325 Pa. The supplied Lemmert-Chawla, Tolubinski-Kostanchuk and
Cole closures have no fluid-specific calibration here. The 0.4 s transient
is shorter than one nominal channel transit. Peak gas fraction is located
near the heated outlet corner and rises from 8.58 to 27.10 to 50.26 percent.
Phase fractions sum to unity within 5.1e-10, which only checks closure.
No dry-out, critical heat flux or safe operating threshold is inferred.

### Fatigue screening

Nine CalculiX cases use five quasi-static cycles each. Quarter symmetry and
shared nodes represent bonded 2 mm copper, 0.1 mm solder and 0.5 mm silicon.
The CHT peak sets a uniform high temperature for the separate coupon. It
does not transfer the full field. A bilinear kinematic joint model sweeps
15, 20 and 25 MPa initial yield. The 30 C control has no plasticity.
The 4, 8 and 12 element in-plane meshes share two elements per layer.
For each cycle, subtract the previous cold-end accumulated equivalent
plastic strain from the current cold-end value. Average over the outer
1 by 1 mm joint corner. The two joint CSV maps are headerless 12 by 12
element averages from the symmetry centre to the outer edge.

[strain_sensitivity.csv](out/strain_sensitivity.csv) raises the ratio of fifth-cycle
increments to assumed exponents 1, 1.5 and 2. This is a sensitivity index
only. No material endurance curve, viscoplastic dwell model, crack growth
law or physical failure test was available. The exponent is uncalibrated.
