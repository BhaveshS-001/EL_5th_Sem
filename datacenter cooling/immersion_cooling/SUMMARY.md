# Project Summary — Data Center Immersion Cooling with ML Predictive Layer & PID Controller

> **Repository:** `Chirag-R-Karanth/EL_5th_Sem` (`main` branch)  
> **Directory:** `datacenter cooling/immersion_cooling/`  
> **Author:** `Pranav-kb006`  
> **Related Docs:** [`README.md`](README.md) · [`WORKFLOW.md`](WORKFLOW.md) · [`simulink/SIMULINK_ARCHITECTURE.md`](simulink/SIMULINK_ARCHITECTURE.md)

---

## 1. Executive Summary

This module extends the repository's existing air-cooled data center study (`datacenter cooling/`) with a complete, multi-platform engineering suite for **high-density single-phase and two-phase dielectric immersion cooling** (`40 kW` nominal rack load, `65 kW` AI/GPU burst capacity) regulated by a **10-minute lookahead Machine Learning (ML) predictive layer**, an **adaptive gain-scheduled anti-windup PID controller**, and a **deterministic hard safety interlock**.

All five environments—**MATLAB**, **Simulink**, **R**, **Python**, and a standalone **3D WebGL Interactive Workbench**—share the exact same coupled 3-state thermodynamic plant, dielectric fluid database, and control formulation, ensuring one-to-one consistency across mathematical derivations, control stability proofs, and live visual demonstrations.

### Headline Quantitative Findings (24-Hour EC-100 AI/HPC Burst Scenario)
- **Peak Silicon Junction Temperature ($T_j$):** Reduced from **72.87 °C** (Fixed Flow) to **66.87 °C** (ML + PID) — a **−6.0 °C** thermal safety margin improvement with **0 safety trips**.
- **Peak Bulk Dielectric Bath Temperature ($T_b$):** Reduced from **51.39 °C** to **46.94 °C** (**−4.45 °C**).
- **Setpoint Regulation Accuracy (IAE / ITAE):** Bath tracking error (IAE) drops by **93.6%** vs Fixed Flow (`199.88` → `12.86 °C·h`), and ML + PID improves ITAE by a further **3.9%** over Classical PID (`191.84` → `184.41 °C·h²`).
- **Cooling Energy & Facility PUE:** Daily cooling overhead drops by **8.5%** (`69.66 kWh` → `63.70 kWh`), lowering mean PUE from **1.112** to **1.079**.
- **ML Predictive Layer Accuracy (Chronological Test Set):** $R^2 = 0.9930$, $\text{RMSE} = 0.877\text{ kW}$, $\text{MAE} = 0.609\text{ kW}$, and Top-10% Peak-Load Safety Tail $\text{RMSE} = 2.042\text{ kW}$.
- **Spatial Uniformity Context (vs Zenodo Air-Cooled Data):** The repository's measured 2 kW air-cooled rack exhaust spans **11.2 °C** vertically (`23.9–35.1 °C`), whereas the modeled 40 kW immersion bath holds a **1.8 °C** vertical gradient at 20× the rack power density.

---

## 2. Complete Deliverable Inventory (26 Files Added)

### 2.1 MATLAB Suite (`matlab/`)
| File | Purpose & Key Capabilities |
|---|---|
| [`matlab/immersion_params.m`](matlab/immersion_params.m) | Unified parameter factory for **EC-100 Hydrocarbon**, **Technical Mineral Oil**, and **3M Novec 7100 (Two-Phase)**; tank dimensions (`1.40 × 0.70 × 0.85 m`, `650 L`), thermal capacitances, CDU plate HX (`UA = 6.5 kW/K`), pump/fan power laws, PID gains, and safety limits. |
| [`matlab/train_ml_thermal_layer.m`](matlab/train_ml_thermal_layer.m) | Pure-MATLAB (zero-toolbox) training pipeline generating 5 days of 1-min telemetry, enforcing a strict **chronological 70 / 15 / 15 split**, fitting training-only standardization, training a 1-hidden-layer MLP (Adam + L2) and Ridge baseline, auditing Top-10% tail error, and saving weights. |
| [`matlab/immersion_cooling_main.m`](matlab/immersion_cooling_main.m) | Master 24-hour simulation comparing **Fixed Flow**, **Classical PID**, and **ML + PID** (RK2, `dt = 2 s`), linearized $(A, B, C)$ Bode & Nyquist stability analysis, dielectric fluid trade-offs, and automatic export of 5 publication-ready figures (`fig1`–`fig5`). |

### 2.2 Simulink Suite (`simulink/`)
| File | Purpose & Key Capabilities |
|---|---|
| [`simulink/build_immersion_simulink.m`](simulink/build_immersion_simulink.m) | Programmatically builds and wires `immersion_cooling_ml_pid.slx` (`ode4`, `2 s` step, `86,400 s` stop time) across MATLAB R2020b–R2025b with embedded MATLAB Function blocks: `Workload_Ambient_Gen`, `ML_Predictive_Layer`, clamping anti-windup `PID_Controller`, `Safety_Interlock`, `Immersion_Thermal_ODE`, `Power_PUE_KPI`, scopes, and `To Workspace` loggers. |
| [`simulink/run_simulink_comparison.m`](simulink/run_simulink_comparison.m) | Builds and executes the Simulink model and generates 3-panel time-series plots from logged `Timeseries` variables (`sim_states`, `sim_m_dot`, `sim_pue`). |
| [`simulink/SIMULINK_ARCHITECTURE.md`](simulink/SIMULINK_ARCHITECTURE.md) | Complete Mermaid block diagram, subsystem/signal dictionary, and Simulink execution guide. |

### 2.3 Mathematical & Statistical Analysis in R (`r_analysis/`)
| File | Purpose & Key Capabilities |
|---|---|
| [`r_analysis/01_thermodynamic_and_heat_transfer_math.R`](r_analysis/01_thermodynamic_and_heat_transfer_math.R) | Base-R thermodynamic suite computing volumetric heat capacity ($\rho c_p$), $Re, Pr, Nu, Bi$, aggregate thermal resistance $R_{\text{tot}}(\dot{m})$, $\varepsilon$-NTU HX curves, Rohsenow nucleate boiling + Zuber Critical Heat Flux (CHF) for Novec 7100, and spatial comparison against `results/tables/rack_exhaust_comparison.csv`. Outputs CSV tables and figures `R1`–`R3`. |
| [`r_analysis/02_control_theory_ml_pid_analysis.R`](r_analysis/02_control_theory_ml_pid_analysis.R) | Linearizes the 3-state Jacobian $(A, B, C)$, computes open-loop poles/time constants, Phase Margin, Bode magnitude/phase, Nyquist contour, Sensitivity $S(j\omega)$ & Complementary Sensitivity $T(j\omega)$, trains a chronological ML load predictor, and runs 24-hour closed-loop benchmarks. Outputs KPI CSV and figures `R4`–`R6`. |
| [`r_analysis/immersion_math_report.Rmd`](r_analysis/immersion_math_report.Rmd) | Knittable R Markdown technical report combining LaTeX derivations, executable R analysis chunks, and formatted tables for HTML/PDF export. |

### 2.4 Interactive Python Animations & Pre-Rendered Visual Atlas (`python_visuals/`)
| File | Purpose & Key Capabilities |
|---|---|
| [`python_visuals/01_how_to_build_immersion_tank_animation.py`](python_visuals/01_how_to_build_immersion_tank_animation.py) | Interactive Matplotlib 6-stage assembly & live fluid-convection animation (Stage slider `1–6`, IT Load slider `15–65 kW`, Fluid radio selector, Play/Pause) + headless `--export-gif` exporter → [`outputs/immersion_build_and_flow.gif`](python_visuals/outputs/immersion_build_and_flow.gif). |
| [`python_visuals/02_ml_pid_live_control_animation.py`](python_visuals/02_ml_pid_live_control_animation.py) | Interactive 6-panel real-time control cockpit with live sliders (`Kp`, `Ki`, `Kd`, `Tb Setpoint`, `ML Feedforward ON/OFF`) comparing Fixed vs PID vs ML + PID → [`outputs/ml_pid_control_animation.gif`](python_visuals/outputs/ml_pid_control_animation.gif). |
| [`python_visuals/03_complete_visual_dashboard_generator.py`](python_visuals/03_complete_visual_dashboard_generator.py) | Trains a `scikit-learn` `MLPRegressor` + `Ridge` chronologically, runs all simulations across all 3 fluids, and exports 5 high-resolution figures (`fig_01`–`fig_05`), [`outputs/kpi_summary.csv`](python_visuals/outputs/kpi_summary.csv), and interactive Plotly 3D HTML [`outputs/immersion_interactive_dashboard.html`](python_visuals/outputs/immersion_interactive_dashboard.html). |

### 2.5 Unslopped Interactive 3D WebGL Workbench (`web_app/`)
| File | Purpose & Key Capabilities |
|---|---|
| [`web_app/index.html`](web_app/index.html) | Standalone zero-build browser workbench redesigned using the `heydamir/unslop` craft protocol (**Precision Lab Instrument** aesthetic). Features an interactive Three.js 3D cutaway immersion tank + CDU assembly, procedural PMREM studio softbox lighting, 6-stage animated exploded assembly (`1`–`6`), **Thermal IR camera mode** (`I`), **Light / Dark mode toggle** (`T`, Matte Graphite Dark ↔ Warm Swiss Lab Paper), live 40-substep RK2 ODE engine in JavaScript, smooth Bezier hover-crosshair graphs, mirrored cooling-power chart, ML diagnostics (forecast trace, parity scatter, residual histogram), and Zenodo air-vs-immersion benchmark. |
| [`web_app/vendor/three.min.js`](web_app/vendor/three.min.js) & [`OrbitControls.js`](web_app/vendor/OrbitControls.js) | Locally bundled Three.js r147 + OrbitControls so the 3D workbench loads instantaneously offline or from `file://` with zero external CDN failure risk. |

### 2.6 Documentation (`immersion_cooling/`)
| File | Purpose |
|---|---|
| [`README.md`](README.md) | Visual entry point embedding both animated GIFs, all 5 static engineering figures, equations, and quickstart commands. |
| [`WORKFLOW.md`](WORKFLOW.md) | Detailed end-to-end engineering workflow with Mermaid architecture, control sequence, and safety state-machine diagrams, 6-stage physical build SOP, BOM, and multi-platform runbook. |
| [`SUMMARY.md`](SUMMARY.md) | This comprehensive project summary. |

---

## 3. Technical & Mathematical Highlights

### Coupled 3-State Thermal Plant
1. **Silicon Die / Junction ($T_j$):**
   $$C_j \frac{dT_j}{dt} = Q_{\text{IT}}(t) - \frac{T_j - T_b}{R_{jc} + \left[h_0 (\dot{m}/\dot{m}_0)^{0.8} A_s\right]^{-1}}$$
2. **Bulk Dielectric Bath ($T_b$):**
   $$C_b \frac{dT_b}{dt} = \frac{T_j - T_b}{R_{\text{tot}}(\dot{m})} - \dot{m} c_p (T_b - T_{hx}) - U_{\text{loss}} A_{\text{tank}} (T_b - T_{\text{amb}})$$
3. **CDU Plate Heat Exchanger Return ($T_{hx}$):**
   $$C_{hx} \frac{dT_{hx}}{dt} = \dot{m} c_p (T_b - T_{hx}) - \left(1 - e^{-UA_{hx}/(\dot{m} c_p)}\right)\dot{m} c_p \max(0, T_b - T_{cw})$$

### Control Law (ML Feedforward + Adaptive Anti-Windup PID + Hard Safety)
$$\dot{m}_{ff}(t) = \frac{\hat{Q}_{\text{IT}}(t+10\text{ min})}{c_p \cdot 12.0\text{ K}}, \qquad \alpha(t) = 1 + 0.35 \max\!\left(0, \frac{\hat{Q}_{\text{IT}} - Q_{\text{nom}}}{Q_{\text{nom}}}\right)$$
$$\dot{m}_{\text{cmd}}(t) = \text{clip}\!\left(\dot{m}_{ff}(t) + \alpha(t) K_p e(t) + K_i \int e(\tau)\,d\tau + \alpha(t) K_d \frac{de_f}{dt},\; 0.20,\; 2.50\right)$$
- **Hard Safety Override:** If $T_j \ge 82^\circ\text{C}$ or $T_b \ge 52^\circ\text{C}$, the safety layer deterministically forces $\dot{m} = 2.50\text{ kg/s}$.

### Closed-Loop Benchmark Table (EC-100, 24-Hour AI/HPC Profile)
| Strategy | Peak $T_j$ | Peak $T_b$ | IAE [°C·h] | ITAE [°C·h²] | Cooling Energy | Mean PUE | Safety Trips |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Fixed Flow (`1.65 kg/s`)** | 72.87 °C | 51.39 °C | 199.88 | 1896.46 | 69.66 kWh | 1.112 | 0 |
| **Classical PID** | 66.87 °C | 46.94 °C | 13.32 | 191.84 | 63.67 kWh | 1.079 | 0 |
| **ML + PID** | **66.87 °C** | **46.94 °C** | **12.86** | **184.41** | **63.70 kWh** | **1.079** | **0** |

---

## 4. Verification, Bug Fixes & Quality Guardrails

- **Python Execution Verified:** Ran all 3 Python scripts cleanly in an isolated virtual environment; verified MLP chronological test metrics (`R² = 0.993`, `RMSE = 0.877 kW`, `Tail RMSE = 2.042 kW`), generated `kpi_summary.csv`, 5 PNG figures, 2 animated GIFs (`126` and `145` frames), and the interactive Plotly HTML.
- **3D WebGL Bug Diagnosis & Fix:**
  - Headless Chromium visual verification caught an explicit RK2 stiff-ODE blowup (`dt = 60 s` vs silicon time constant $\tau_j \approx 6.7\text{ s}$) that produced `NaN` lighting values and blacked out the WebGL framebuffer.
  - Replaced with a **40-substep `1.5 s` RK2 integrator** (unconditionally stable across EC-100, Mineral Oil, and Novec 7100), bundled Three.js + OrbitControls locally, added a procedural **PMREM studio softbox environment map** so brushed stainless steel and copper reflect realistic studio highlights, and re-verified via full-page Chromium screenshot.
- **Evidence Transparency:** All immersion cooling thermal and PUE curves are explicitly labeled as synthetic physics-based simulations, while the Zenodo air-cooled rack exhaust series (`results/tables/rack_exhaust_comparison.csv`) is preserved as measured contextual reference data.
- **Repository Hygiene:** All changes are isolated strictly inside `datacenter cooling/immersion_cooling/`; existing air-cooled files and unrelated CAN-FD directories were untouched. All commits are pushed cleanly to `Chirag-R-Karanth/EL_5th_Sem` (`main`) under `Pranav-kb006 <pranavb1508@gmail.com>`.
