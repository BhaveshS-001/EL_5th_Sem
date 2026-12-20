# Cooling research — supporting experiments
No research manuscripts or third-party papers are included. This is a snapshot of supporting artifacts, not a claim of physical validation.

- `ml/`: XGBoost model, grouped train/test synthetic thermal dataset (CSV inside ZIP), validation figure and reconstructed training script. Reproduction: install requirements, run train_thermal_forecast.py. Dataset filename is historical: it models a reduced immersion rack, not a physical D2C loop. Archived metrics: MAE 0.239 K, RMSE 0.360 K, R² 0.9866, versus persistence RMSE 1.306 K. The model excludes post-trip samples and uses simulated temperatures.
- `cad/`: cold-plate STEP assembly and hydraulic plan; conceptual geometry only (port openings, seals and manufacturability are not validated). No D2C CFD run is claimed.
- `hardware/`: ESP32 proposed schematic PDF, not a manuscript; not KiCad/ERC/bench-validated.
- `figures/`: extracted original figures, including Icarus timing, OpenROAD placement/IR drop, conceptual PCS 7 and hydraulic architecture, ESP32 wired schematic and illustrative timing. Illustrative diagrams are distinct from simulator traces.
- `workbench/`: original experiment sources, KiCad carrier board, Verilog, OpenROAD TCL, thermal solver scripts and archived evidence. Large CSV traces and solver geometry are grouped in ZIP files under out/; extract there before running scripts. Documented result PDFs and manuscripts intentionally omitted.
- `supplement/`: early rack cooling calculation sources and archived results; may overlap workbench.

Existing repository contents are unchanged. Archived evidence is preserved, not rerun as part of this commit.
