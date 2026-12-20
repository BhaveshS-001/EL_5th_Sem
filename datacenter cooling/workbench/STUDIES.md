# Additional thermal and fatigue studies

All three tables contain simulation results. No hardware was tested.

- [Conjugate heat transfer](out/cht.csv) couples a heated 40 x 8 mm silicon, solder and copper stack to a 4 mm oil duct. At 3 W and 0.03 m/s the finest grid gives 66.88 C peak silicon and 31.79 C outlet. The model assumes steady laminar flow, constant properties and perfect interfaces.
- [Wall boiling](out/boiling.csv) uses OpenFOAM Euler-Euler wall boiling for a separate vertical channel. The dielectric cases use assumed vapour properties and uncalibrated correlations. The 50 kW/m2 peak void fraction changes substantially with the grid. These are transient sensitivity tests only.
- [Package cycling](out/cycling.csv) uses CalculiX for five simulated cycles on an 8 mm square bonded coupon. The CHT peak is transferred as a uniform high temperature. The accelerated case uses 95 C. Plastic strain increments measure cyclic deformation. A measured fatigue curve is required for lifetime predictions.
