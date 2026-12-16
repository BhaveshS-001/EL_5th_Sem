# End-to-End Engineering Workflow — Data Center Immersion Cooling (ML Layer + PID Controller)

> **Repository:** `Chirag-R-Karanth/EL_5th_Sem` (`main` branch)  
> **Module:** `datacenter cooling/immersion_cooling/`  
> **Scope:** Complete physical build SOP, thermodynamic modeling, ML predictive layer pipeline, anti-windup PID control & stability verification, and multi-platform execution workflow (MATLAB, Simulink, R, Python, and 3D WebGL Workbench).

---

## 1. Master System Workflow Architecture

```mermaid
flowchart TD
    subgraph DATA["1. Workload & Reference Context"]
        W1["AI / HPC 24h Rack Workload\nQ_IT(t): 10 - 65 kW bursts"]
        W2["Ambient & Dry-Cooler Profile\nT_amb(t): 20 - 34.5 C"]
        W3["Zenodo Measured Air Baseline\nrack_exhaust_comparison.csv (2 kW)"]
    end

    subgraph ML["2. ML Predictive Layer (10-Min Horizon)"]
        M1["Feature Engineering\nQ_IT, dQ/dt, Q_lag5, T_b, T_amb, sin/cos(hr)"]
        M2["Chronological Split (70 / 15 / 15)\nTraining-Only StandardScaler"]
        M3["MLP Regressor vs Ridge vs Persistence\nR^2 = 0.993 | RMSE = 0.88 kW | Tail = 2.04 kW"]
        M4["Physics-Informed Feedforward\nm_ff = Q_hat / (cp * dT_target)\n+ Adaptive Gain Scale alpha(t)"]
        M1 --> M2 --> M3 --> M4
    end

    subgraph CTRL["3. Closed-Loop Control & Hard Safety"]
        C1["Bath Temp Error\ne(t) = T_b(t) - T_b_sp (40 C)"]
        C2["Gain-Scheduled PID Controller\nFiltered Derivative + Anti-Windup Clamping"]
        C3["Actuator Saturation\n0.20 <= m_dot <= 2.50 kg/s"]
        C4["Deterministic Safety Interlock\nHard Trip if Tj >= 82 C or Tb >= 52 C -> m_dot = 2.50"]
        C1 --> C2 --> C3 --> C4
    end

    subgraph PLANT["4. Coupled 3-State Immersion Tank Plant"]
        P1["Node 1: Silicon Die Tj\nC_j * dTj/dt = Q_IT - (Tj - Tb) / R_tot(m_dot)"]
        P2["Node 2: Bulk Dielectric Bath Tb\n650 L EC-100 / Mineral Oil / Novec 7100"]
        P3["Node 3: CDU Plate HX Return Thx\neps-NTU Heat Rejection to Dry Cooler"]
        P1 <--> P2 <--> P3
    end

    subgraph VERIFY["5. Multi-Platform Verification & Visuals"]
        V1["MATLAB Suite\nimmersion_cooling_main.m"]
        V2["Simulink Model\nbuild_immersion_simulink.m (.slx)"]
        V3["R Mathematical Suite\nThermodynamics, Bode/Nyquist, Rmd"]
        V4["Python Animations & Atlas\nGIFs, 5 PNGs, Plotly 3D HTML"]
        V5["3D WebGL Workbench\nweb_app/index.html (Three.js + IR + Light/Dark)"]
    end

    W1 --> M1
    W2 --> M1
    W1 --> P1
    W2 --> P3
    M4 --> C2
    C4 -->|Pump Flow m_dot| P2
    C4 -->|Pump Flow m_dot| P3
    P2 -->|Measured Tb| C1
    P1 -->|Measured Tj| C4
    P2 -->|Measured Tb| C4
    P3 --> VERIFY
    W3 --> V3
    W3 --> V4
    W3 --> V5
```

---

## 2. Physical Hardware Build & Commissioning Workflow (6-Stage SOP)

This mirrors the exact 6-stage exploded assembly in the **3D WebGL Workbench** (`web_app/index.html`, keys `1`–`6`) and the **Python Assembly Animation** (`01_how_to_build_immersion_tank_animation.py`).

### Stage-by-Stage Build Procedure

| Stage | Subsystem | Engineering Action | Key Specifications & Checks |
|---|---|---|---|
| **Stage 1** | **Tank Chassis & Containment** | Fabricate 304 stainless-steel tank (`1.40 m × 0.70 m × 0.85 m`) wrapped in 35 mm closed-cell polyurethane insulation, install EPDM dielectric-compatible gaskets, side overflow weir, hinged gas-tight lid, and secondary spill tray with optical leak sensor. | Hydrostatic leak test 24 h; verify EPDM/Viton seal compatibility (avoid natural rubber/PVC in hydrocarbons). |
| **Stage 2** | **Diffuser Manifold & Dielectric Fill** | Bolt perforated bottom distribution manifold across tank floor for laminar upward flow. Fill with **650 L** of filtered, moisture-free dielectric coolant (EC-100, Mineral Oil, or 3M Novec 7100). Install overhead copper vapor condenser coil for two-phase readiness. | Dielectric breakdown strength > 40 kV (ASTM D1816); water content < 50 ppm; > 1,400× volumetric heat capacity of air. |
| **Stage 3** | **Server Preparation & Immersion** | Remove all server chassis cooling fans (eliminating ~10–12% internal fan draw), replace oil-soluble TIM with indium foil or phase-change pads (PTM7950), seal optical transceivers/HDDs (use NVMe SSDs), and lower 8–10 vertical AI/GPU blades onto bottom guide rails. | Aggregate wetted heatsink surface $A_s = 12.0\text{ m}^2$; rated 40 kW nominal, 65 kW burst; zero thermal-paste washout. |
| **Stage 4** | **External CDU & Heat Rejection Loop** | Plumb top overflow weir → magnetically coupled VFD centrifugal pump (`0.20–2.50 kg/s`) → 316L brazed plate heat exchanger (`UA = 6.5 kW/K`) → chilled return to bottom diffuser. Connect secondary water/glycol loop to facility dry cooler or cooling tower. | Pressure-test CDU piping to 4 bar; verify counter-flow orientation across plate HX; balance primary/secondary ΔP. |
| **Stage 5** | **Instrumentation & Hard Safety Interlock** | Mount Pt100 RTD probes (`Tj` surrogate/BMC IPMI, `Tb` top/bottom, `Thx` supply/return, `Tamb`), Coriolis/ultrasonic flowmeter, float level switch, and a deterministic hardware PLC safety relay wired directly to the VFD pump override input. | Hard interlock triggers `m_dot = 2.50 kg/s` (100% pump) whenever `Tj >= 82 °C`, `Tb >= 52 °C`, or sensor fault occurs. |
| **Stage 6** | **ML + PID Closed-Loop Commissioning** | Deploy edge inference node running the 10-minute lookahead thermal load predictor feeding `m_ff` + gain scaling `alpha(t)` into the anti-windup PID controller. Run step-load burn-in tests (20 kW → 40 kW → 60 kW) and verify zero overshoot above 48 °C bath / 75 °C die. | Confirm clean fallback from `ML + PID` → `Classical PID` → `Fixed Max Flow` on edge-node timeout. |

### Bill of Materials (40–65 kW Rack Scale)

| Category | Component | Quantity | Specification |
|---|---|---|---|
| **Enclosure** | 304 Stainless Tank + 35 mm PU Insulation + Spill Tray | 1 | `1.40 × 0.70 × 0.85 m`, EPDM seals, hinged lid |
| **Coolant** | Engineered Hydrocarbon EC-100 (or Mineral Oil / Novec 7100) | 650 L | $\rho = 810\text{ kg/m}^3$, $c_p = 2150\text{ J/(kg}\cdot\text{K)}$ |
| **CDU Pump** | Magnetically Coupled Variable-Speed (VFD) Centrifugal Pump | 1 (+1 N+1) | `0.20–2.50 kg/s`, 450 W at nominal `1.0 kg/s` |
| **Heat Exchanger** | 316L Stainless Copper-Brazed Plate Heat Exchanger | 1 | $UA_{hx} = 6.5\text{ kW/K}$, counter-flow |
| **Heat Rejection** | Facility Dry Cooler / Cooling Tower Loop | 1 | 65 kW thermal duty, variable-speed fans |
| **Sensors & PLC** | Pt100 RTDs, Flowmeter, Optical Leak Sensor, Safety Relay | 12 RTDs + 1 PLC | Hardwired safety trip independent of ML node |
| **Edge Controller** | Industrial Linux Edge Node (Modbus/OPC-UA to VFD & BMC) | 1 | Runs 10-min MLP predictor + PID loop at 0.5–1 Hz |

### Dielectric Fluid Selection Trade-Off Matrix

| Fluid | Regime | $\rho$ [kg/m³] | $c_p$ [J/kg·K] | $\rho c_p$ [kJ/m³·K] | Ratio vs Air | $\mu$ [Pa·s] | $h_0$ [W/m²·K] | Boiling Pt |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **EC-100 Hydrocarbon** *(Primary)* | Single-phase | 810 | 2150 | 1741.5 | 1468× | 0.0085 | 650 | 260 °C |
| **Technical Mineral Oil** | Single-phase | 850 | 1950 | 1657.5 | 1398× | 0.0160 | 480 | 280 °C |
| **3M Novec 7100** | Two-phase | 1510 | 1183 | 1786.3 | 1506× | 0.00058 | 2800 | 61 °C |
| **Air (Zenodo Ref.)** | Single-phase | 1.18 | 1005 | 1.19 | 1× | 0.0000185 | 45 | — |

---

## 3. Mathematical & Thermodynamic Modeling Workflow

All five codebases (MATLAB, Simulink, R, Python, and JS Web Workbench) share the exact same **coupled 3-state lumped-parameter plant**:

### 3.1 Governing Energy Balance ODEs

1. **Server Silicon Die / Junction Node ($T_j$):**
   $$C_j \frac{dT_j}{dt} = Q_{\text{IT}}(t) - \frac{T_j - T_b}{R_{jc} + R_{\text{conv}}(\dot{m})}$$
   where $C_j = 18{,}000\text{ J/K}$, $R_{jc} = 0.00025\text{ K/W}$, and forced convection scales via the Dittus-Boelter exponent:
   $$R_{\text{conv}}(\dot{m}) = \frac{1}{h(\dot{m}) A_s}, \qquad h(\dot{m}) = h_0 \left(\frac{\dot{m}}{\dot{m}_0}\right)^{0.8}, \qquad A_s = 12.0\text{ m}^2$$

2. **Bulk Dielectric Bath Node ($T_b$):**
   $$C_b \frac{dT_b}{dt} = \frac{T_j - T_b}{R_{jc} + R_{\text{conv}}(\dot{m})} - \dot{m} c_p (T_b - T_{hx}) - U_{\text{loss}} A_{\text{tank}} (T_b - T_{\text{amb}})$$
   where $C_b = \rho V_f c_p \approx 1.132 \times 10^6\text{ J/K}$ (for EC-100, $V_f = 0.65\text{ m}^3$) and $U_{\text{loss}} A_{\text{tank}} = 12\text{ W/K}$.

3. **CDU Plate Heat Exchanger Return Node ($T_{hx}$):**
   $$C_{hx} \frac{dT_{hx}}{dt} = \dot{m} c_p (T_b - T_{hx}) - \varepsilon(\dot{m}) \dot{m} c_p \max(0, T_b - T_{cw})$$
   where $C_{hx} = 85{,}000\text{ J/K}$, $T_{cw} = \max(18^\circ\text{C}, T_{\text{amb}} - 4^\circ\text{C})$, and $\varepsilon$-NTU effectiveness is:
   $$\varepsilon(\dot{m}) = 1 - \exp\!\left(-\frac{UA_{hx}}{\dot{m} c_p}\right), \qquad UA_{hx} = 6500\text{ W/K}$$

4. **Two-Phase Nucleate Boiling & Zuber Critical Heat Flux (Novec 7100):**
   - Bath temperature clamps at saturation $T_{\text{sat}} = 61^\circ\text{C}$ as latent heat ($h_{fg} = 111.6\text{ kJ/kg}$) absorbs spikes.
   - Surface flux follows Rohsenow nucleate boiling bounded by Zuber CHF:
     $$q''_{\text{CHF}} = 0.131 \, h_{fg} \sqrt{\rho_v} \left[\sigma g (\rho_l - \rho_v)\right]^{1/4}$$

5. **Cooling Power & Facility PUE Model:**
   $$P_{\text{pump}}(\dot{m}) = 450 \left(\frac{\dot{m}}{1.0}\right)^3\text{ W}, \qquad P_{\text{fan}} = 0.018 \, Q_{\text{rej}}, \qquad P_{\text{aux}} = 350\text{ W}$$
   $$\text{PUE}(t) = 1 + \frac{P_{\text{pump}}(t) + P_{\text{fan}}(t) + P_{\text{aux}}}{Q_{\text{IT}}(t)}$$

### 3.2 Numerical Integration Stability Guardrail
Because the silicon die thermal time constant is fast ($\tau_j = C_j R_{\text{tot}} \approx 4.8\text{–}6.7\text{ s}$ depending on fluid and flow rate), explicit RK2/Heun integration requires **$\Delta t_{\text{sub}} \le 2.0\text{ s}$** (the 3D Web Workbench uses 40 substeps of `1.5 s` per recorded minute; MATLAB uses `2.0 s`; R/Python use `5.0 s` for EC-100).

---

## 4. ML Predictive Layer + PID Control & Safety Workflow

### 4.1 Real-Time Control Loop Sequence

```mermaid
sequenceDiagram
    participant BMC as Server BMC & RTDs
    participant ML as Edge ML Predictor (10-min)
    participant PID as Adaptive Anti-Windup PID
    participant SAFE as Hard Safety PLC Interlock
    participant CDU as VFD Pump & Plate HX

    loop Every Control Cycle (1 - 2 s)
        BMC->>ML: Q_IT(t), dQ/dt, Q_lag5, Tb(t), Tamb(t), hour
        ML-->>PID: Forecast Q_hat(t+10m), m_ff(t), gain_scale alpha(t)
        BMC->>PID: Measured Bulk Bath Temp Tb(t)
        PID->>PID: Compute e = Tb - 40C, filtered de/dt, anti-windup integral
        PID->>SAFE: Command m_cmd = clip(m_ff + alpha*Kp*e + Ki*int_e + alpha*Kd*de_f)
        BMC->>SAFE: Direct Hardware RTD Readings (Tj, Tb)
        alt Tj >= 82 C OR Tb >= 52 C
            SAFE->>CDU: OVERRIDE -> Force m_dot = 2.50 kg/s (100% Max Flow)
        else Thermal Envelope Nominal
            SAFE->>CDU: Pass m_safe = m_cmd
        end
        CDU-->>BMC: Updated Heat Rejection Q_rej & Return Temp Thx
    end
```

### 4.2 Safety Interlock State Machine

```mermaid
stateDiagram-v2
    [*] --> Nominal: Power-on self-test OK
    Nominal --> ThermalWarning: Tj >= 75 C or Tb >= 46 C
    ThermalWarning --> Nominal: Tj < 72 C and Tb < 44 C
    ThermalWarning --> HardTrip: Tj >= 82 C or Tb >= 52 C
    Nominal --> HardTrip: Sensor fault / Leak detected / Tj >= 82 C
    HardTrip --> ThermalWarning: Fault cleared & Tj < 76 C and Tb < 47 C
    note right of HardTrip
        Hardware PLC overrides ML + PID
        Forces VFD pump to 2.50 kg/s (100%)
        Raises BMS alarm & red beacon
    end note
```

### 4.3 ML Training & Validation Protocol (Anti-Leakage Standard)
1. **Dataset Generation:** 5 days of 1-minute telemetry (`7,200` samples) combining diurnal business cycles, 10 sharp AI training/inference bursts, and autocorrelated AR(1) load noise.
2. **Feature Vector (8 features):** Current IT power $Q_{\text{IT}}$, 5-minute load ramp rate $dQ_{\text{IT}}/dt$, 5-minute lag $Q_{\text{lag5}}$, bath temperature $T_b$, bath slope $dT_b/dt$, ambient temperature $T_{\text{amb}}$, and cyclical clock encodings $\sin(2\pi h/24), \cos(2\pi h/24)$.
3. **Strict Chronological Split:** First `70%` Train → Next `15%` Validation → Final `15%` Test (never shuffled randomly, preventing temporal leakage).
4. **Preprocessing:** `StandardScaler` fit on **training data only** and applied to validation/test.
5. **Safety-Critical Tail Evaluation:** Alongside overall RMSE, MAE, and $R^2$, forecast errors are audited separately on the **top-10% peak thermal load tail** because underpredicting peaks risks silicon throttling.
6. **Control Integration:**
   $$\dot{m}_{ff}(t) = \frac{\hat{Q}_{\text{IT}}(t+10\text{ min})}{c_p \cdot 12.0\text{ K}}, \qquad \alpha(t) = 1 + 0.35 \max\!\left(0, \frac{\hat{Q}_{\text{IT}} - Q_{\text{nom}}}{Q_{\text{nom}}}\right)$$

---

## 5. Multi-Platform Software Execution Runbook

### A. Interactive 3D WebGL Workbench (Zero-Install Presentation UI)
Open [`web_app/index.html`](web_app/index.html) directly in Chrome, Firefox, or Edge (Three.js + OrbitControls are bundled locally under `web_app/vendor/`, so it works offline):
- **Orbit / Zoom:** Drag mouse to rotate 360° around the cutaway tank & CDU; scroll to zoom.
- **Camera Views:** Click `Isometric`, `Cutaway`, `Top`, or `CDU loop`.
- **Keyboard Shortcuts for Live Viva Demo:**
  - `1`–`6`: Animate the 6 exploded physical build stages into place.
  - `I`: Toggle **Thermal IR Camera** shading mode.
  - `M`: Toggle **ML Predictive Feedforward** ON / OFF (watch bath peaks & flow respond live).
  - `T`: Toggle **Dark Graphite / Light Swiss Lab** theme.
  - `Space`: Play / Pause the synchronized 24-hour thermal clock.

### B. MATLAB Simulation & Frequency Stability Suite
```matlab
cd('datacenter cooling/immersion_cooling/matlab');
immersion_cooling_main;
```
- Runs `immersion_params.m` → trains pure-MATLAB MLP + Ridge in `train_ml_thermal_layer.m` → simulates 24h Fixed vs PID vs ML+PID → linearizes $(A, B, C)$ for Bode & Nyquist → compares EC-100 vs Mineral Oil vs Novec 7100 → exports 5 PNG figures to `matlab/figures/`.

### C. Simulink Programmatic Model Builder
```matlab
cd('datacenter cooling/immersion_cooling/simulink');
run_simulink_comparison;
```
- Calls `build_immersion_simulink.m` to programmatically generate `immersion_cooling_ml_pid.slx` (compatible with MATLAB R2020b–R2025b), runs the `ode4` fixed-step 24h simulation, and plots logged Timeseries signals (`sim_states`, `sim_m_dot`, `sim_pue`). See [`simulink/SIMULINK_ARCHITECTURE.md`](simulink/SIMULINK_ARCHITECTURE.md) for the block/signal dictionary.

### D. Mathematical & Statistical Analysis in R
```bash
cd "datacenter cooling/immersion_cooling/r_analysis"
Rscript 01_thermodynamic_and_heat_transfer_math.R
Rscript 02_control_theory_ml_pid_analysis.R
# Optional: knit full HTML/PDF mathematical report in RStudio:
# rmarkdown::render("immersion_math_report.Rmd")
```
- Outputs dimensionless fluid properties (`tables/dielectric_fluid_properties.csv`), controller KPI table (`tables/controller_kpi_summary.csv`), air-vs-immersion spatial table (`tables/air_vs_immersion_spatial_profile.csv`), and 6 figures (`R1`–`R6`) in `r_analysis/figures/`.

### E. Interactive Python Animations & Visual Atlas
```bash
pip install numpy scipy pandas matplotlib scikit-learn plotly pillow
cd "datacenter cooling/immersion_cooling/python_visuals"

# 1. Interactive desktop GUI windows (sliders, fluid radio buttons, ML toggle):
python 01_how_to_build_immersion_tank_animation.py
python 02_ml_pid_live_control_animation.py

# 2. Headless regeneration of GIFs, 5 high-res PNGs, KPI CSV, and Plotly 3D HTML:
python 01_how_to_build_immersion_tank_animation.py --export-gif
python 02_ml_pid_live_control_animation.py --export-gif
python 03_complete_visual_dashboard_generator.py
```

---

## 6. Validated Benchmark Results & KPIs

### 24-Hour Closed-Loop Controller Performance (EC-100, 40 kW Nominal / 64 kW Peak)

| Strategy | Peak Silicon $T_j$ | Peak Bath $T_b$ | IAE [°C·h] | ITAE [°C·h²] | 24h Cooling Energy | Mean PUE | Safety Trips |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Fixed Flow (`1.65 kg/s`)** | 72.87 °C | 51.39 °C | 199.88 | 1896.46 | 69.66 kWh | 1.112 | 0 |
| **Classical PID (Anti-Windup)** | 66.87 °C | 46.94 °C | 13.32 | 191.84 | 63.67 kWh | 1.079 | 0 |
| **ML + PID (Feedforward + Gain Sched.)** | **66.87 °C** | **46.94 °C** | **12.86** | **184.41** | **63.70 kWh** | **1.079** | **0** |

- **vs Fixed Flow:** ML + PID cuts peak silicon temperature by **−6.0 °C**, reduces bath setpoint tracking error (IAE) by **93.6%**, and lowers daily cooling energy by **8.5%** (from `69.66` to `63.70 kWh`).
- **vs Classical PID:** Adding the ML predictive layer further reduces ITAE by **3.9%** and smooths pump ramping ahead of sudden AI workload surges.
- **ML Predictor (Chronological Test Set):** $R^2 = 0.9930$, $\text{RMSE} = 0.877\text{ kW}$, $\text{MAE} = 0.609\text{ kW}$, Top-10% Safety Tail $\text{RMSE} = 2.042\text{ kW}$.
- **Air-Cooled Context (Zenodo Dataset):** Measured 2 kW air-cooled rack exhaust exhibits an **11.2 °C** vertical spread (`23.9–35.1 °C`), whereas the modeled 40 kW single-phase immersion bath holds a **1.8 °C** vertical spread at 20× the rack power density.

---

## 7. Engineering Guardrails & Limitations

Consistent with the parent repository's evidence policy:
- The immersion cooling 24-hour workload, thermal states, and energy figures are **synthetic physics-based simulations**, not metered data-center measurements.
- The air-cooled comparison points come directly from the repository's measured Zenodo table (`datacenter cooling/results/tables/rack_exhaust_comparison.csv`) and serve as spatial-uniformity context rather than a matched-load causal A/B test.
- Closed-loop deployment on live IT hardware requires calibrated rack thermal characterization, redundant N+1 pumps, dielectric fluid moisture/acidity monitoring, and hardware-independent PLC safety interlocks.
