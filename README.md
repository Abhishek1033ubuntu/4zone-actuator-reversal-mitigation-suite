# 4-Zone Actuator Reversal Mitigation Suite

[![Version](https://img.shields.io/badge/release-v1.0.0-blue.svg)](https://github.com/Abhishek1033ubuntu/4zone-actuator-reversal-mitigation-suite)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB.svg?logo=python&logoColor=white)](sim_4zone_actuator_suite.py)
[![Colab](https://img.shields.io/badge/Google-Colab_Verified-F9AB00.svg?logo=googlecolab&logoColor=white)](sim_4zone_actuator_suite.py)
[![ORCID](https://img.shields.io/badge/ORCID-0009--0004--6913--096X-A6CE39.svg?logo=orcid&logoColor=white)](https://orcid.org/0009-0004-6913-096X)
[![AI Collaborator](https://img.shields.io/badge/AI_Collaborator-Google_Gemini-8E75B2.svg?logo=googlegemini&logoColor=white)](#ai-collaboration--credits)
[![Sponsor](https://img.shields.io/badge/Support-PayPal.me-00457C.svg?logo=paypal&logoColor=white)](https://www.paypal.me/Abhishek1033ubuntu)  
[![DOI](https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25577051-blue?style=for-the-badge&logo=zenodo&logoColor=white)](https://doi.org/10.5281/zenodo.25577051)  

A verifiable, zero-derate **4-Zone multi-physics diagnostic and mitigation suite** for **compact industrial rotary AC servomotors** and **direct-drive linear electromagnetic actuators** operating up to—and including—the **burst-nominal regime**, plus a **12,000 RPM liquid-cooled high-speed extension**.

---

## Executive Summary & Governing Qualification

* **Root Cause:** Operational challenges (vibro-acoustic ripple, minor-loop hysteresis, lamination strain, and boundary chatter) are primarily **usage-driven** (high momentum and frequent direction reversals), not alloy-deficiency problems alone.
* **Governing Qualification:** Both the rotary AC servomotor and the direct-drive ironcore linear actuator are qualified to perform reliably **up to and including the burst-nominal zone** under a **0% torque/flux derate contract** once their Zone 3 and Zone 4 couplings are jointly mitigated.
* **Anti-Pattern Classification:** Unbuffered, high-rate "reverse-firing" loads that violate process relaxation time constants (`Δt`) are classified as **system-architecture failures** (trajectory/compliance mismatch), not solvable electromagnetic material problems.
* **Peak Magnetic Flux Note (`1.4 T` Check):** `1.4 T` is **not** used as a continuous air-gap design point. It is only grazed as a short-duration rotary **tooth burst proxy (`1.45 T`)**, while the rated air-gap flux stays at `1.05 T`, the linear yoke peak proxy is `1.35 T`, and the `12,000 RPM` tooth proxy is `1.38 T` (compared against `B_sat = 1.90 T` baseline / `2.15 T` advanced).

---

![4-Zone Actuator Reversal Mitigation Suite Overview](figures/4zone_actuator_mitigation_overview.png)

---

## Original Case Study & International Standards / References

This study is anchored in published international standards and commercial industrial actuator envelopes:

* **Acoustic & Mounting Verification Baseline:** [IEC 60034-9:2021 — Rotating electrical machines: Noise limits](https://webstore.iec.ch/publication/61028) (converter-supply noise increments and resilient mounting separation).
* **Rotary AC Servo Reference Envelope:** Industrial 220 VAC PMSM servo frames (`3,000 RPM` rated, `5,000–6,000 RPM` peak/slew, ~`3.0x` peak-to-rated torque ratio, Class F insulation) — e.g., [Leadshine Servo Motors](https://www.leadshine.com/) (ELM1 / SBL series reference envelopes).
* **Direct-Drive Linear Motor Reference Envelope:** Ironless (`~0.5 mm` gap, zero cogging/normal pull) and ironcore (`~0.8 mm` gap, high force density, anti-cogging geometry) — [Kollmorgen DDL Direct Drive Linear Motors](https://www.kollmorgen.com/en-us/products/motors/direct-drive/linear).

---

## The 4-Zone Diagnostic Framework

Total vibro-acoustic response is evaluated via Root-Sum-Square (RSS) weighting across four coupled zones:

* **Z1 — Maxwell / End-Pull:** Air-gap radial/normal pull, cogging harmonics, and stroke-end fringe forces.
* **Z2 — Core Magnetostriction:** `2f` domain breathing and saturation-knee excursion (gated by `sat_margin < 1.35`).
* **Z3 — Lorentz / PWM Ripple:** Carrier-frequency current ripple, slot/bobbin `J x B` excitation, and potting/resin stiffness.
* **Z4 — Mount / Guideway Transfer `H(ω)`:** Bearing preload, housing/carriage compliance, and flex-harness reaction coupling.

---

## Full Moderated Iteration Log (How We Reached the Final Spec)

1. **Iteration 1 — Baseline & OAT Sensitivity Sweep:** Evaluated one-at-a-time levers. Confirmed `Z2` core saturation swaps (`B_sat 1.90 → 2.15 T`) yield **`0.00 dB`** once above the knee; `Z3` (PWM carrier + slot potting / bobbin stiffness) and `Z4` (mount/guideway damping + harness decoupling) drive the bulk of broadband attenuation.
2. **Iteration 2 — Purpose & "Reverse-Firing" Audit:** Audited real industrial applications (CNC, robotics, press/stamping, metrology). Ruled out unbuffered, high-rate "reverse-firing" impulses violating process `Δt` as a **loosely engineered design anti-pattern**. Narrowed the deliverable to a tight-engineered, known-load point design.
3. **Iteration 3 — Unconstrained Point-Design Optimizer (Rejected Shortcut):** Initial weighted search achieved `-1.64 dB` (rotary) and `-1.63 dB` (linear) on burst, *but* gamed the rotary solution by applying a **7% flux/torque derate (`der = 0.07`)**. Rejected because precision applications require **0% torque derate**.
4. **Iteration 4 — Zero-Derate Constrained Optimization:** Enforced `derate = 0.0`. Both branches cleared `-1.50 dB` at **burst nominal** using coupled `Z3 + Z4` (+ `15°` skew on rotary) controls.
5. **Iteration 5 — Stressed-Mode Degradation Check (`3.0x` Damping & Harness Isolation):** Tested stacked degradation (`-20%` damping retention, `-15%` potting/bobbin stiffness, `+15%` burst impulse/sideband). Even at `3.0x` damping and `h = 0.65` harness isolation, zero-derate configurations remain **quieter than unmitigated burst** (`-0.23` to `-0.54 dB`) but do not hit `-1.50 dB` under stacked degradation—locking the qualification boundary at **burst nominal**.
6. **Iteration 6 — `12,000 RPM` High-Speed & Full Advanced-Material Stack:** Cloned the evaluator for `12,000 RPM` (`800 Hz` electrical for 8-pole, `f^2` eddy scaling, `24 kHz` SiC PWM with `18%` `dv/dt` EMI penalty, CFRP/Ti sleeve gap penalty `1.03x`, thin-gauge/nanocrystalline core `eddy_factor = 0.35`). **Result:** Flips `12,000 RPM` thermal loss to **`-15.5%`** while clearing `-1.50 dB` across *all* nominal and stressed cases. **Liquid cooling** is adopted for thermal management on the `12,000 RPM` rotary branch.

---

## Achieved Technical Specifications & Mitigation Results

### A. Zero-Derate Baseline & Stressed-Margin Matrix (`3,000–6,000 RPM` & Linear)

| Branch / Case | Key Controls | Rated Nominal (ΔdB) | Burst Nominal (ΔdB) | Burst Stressed (ΔdB) | Qualification |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Rotary Optimal** | `12 kHz`, `2.5x` pot, `2.0x` damp, `15°` skew | `-2.32` | `-1.53` | `-0.23` | Burst Nominal Qualified |
| **Rotary Backup (3x)** | `12 kHz`, `2.5x` pot, `3.0x` damp, `15°` skew | `-2.52` | `-1.61` | `-0.32` | Recommended Rotary Backup |
| **Rotary High-PWM (3x)** | `16 kHz`, `2.5x` pot, `3.0x` damp, `15°` skew | `-2.76` | `-1.74` | `-0.48` | Conditional (check drive ΔT/EMI) |
| **Linear Optimal** | `12 kHz`, `2.5x` bob, `1.0x` guide, `h=0.65` | `-2.51` | `-1.75` | `-0.27` | Burst Nominal Qualified |
| **Linear Backup (2x)** | `12 kHz`, `2.5x` bob, `2.0x` guide, `h=0.65` | `-2.97` | `-1.92` | `-0.47` | Recommended Linear Backup |
| **Linear Backup (3x)** | `12 kHz`, `2.5x` bob, `3.0x` guide, `h=0.65` | `-3.13` | `-1.98` | `-0.54` | Max Internal Boundary Damping |

### B. Full Advanced-Material Stack vs. Baseline (with `12,000 RPM` Liquid-Cooled Branch)

| Branch / Regime | Base RSS | Adv. RSS | Nominal Net ΔdB | Stressed Net ΔdB | Loss / Thermal Proxy Δ% |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Rotary (rated, `3k RPM`)** | `1.110` | `0.816` | `-2.67` | `-2.97` | `+36.5%` |
| **Rotary (burst, `6k RPM`)** | `1.725` | `1.429` | `-1.64` | `-1.83` | `+10.2%` |
| **Rotary (`12k RPM`, liquid-cooled)** | `1.673` | `1.211` | **`-2.81`** | **`-3.04`** | **`-15.5%`** |
| **Linear (rated)** | `1.212` | `0.709` | `-4.65` | `-5.05` | `+42.2%` |
| **Linear (burst)** | `1.780` | `1.262` | `-2.99` | `-3.33` | `+42.2%` |

---

## Similar International Case Studies & Related Works

* **PMSM E-NVH & Rotor Skew Modeling:** [KTH DiVA — *Vibration and Acoustic Analysis of Permanent Magnet Synchronous Motors*](https://kth.diva-portal.org/smash/get/diva2:2095908/FULLTEXT01.pdf) — Multi-physics electromagnetic-to-structural vibration and acoustic modeling with rotor-skew validation.
* **High-Frequency PWM Acoustic Suppression:** [Chinese Journal of Electrical Engineering (CJEE) — *Review of High-Frequency PWM Acoustic Noise Suppression*](https://www.sciopen.com/article/10.23919/CJEE.2024.000078) — Reviews carrier-frequency, modulation, and switching-loss trade-offs for inverter-fed motor noise.
* **Direct-Drive Linear Force Ripple & Cogging Compensation:** [Tecnotion R&D — *Accurate Cogging and Linear Ripple Models for Parametrized Feed Forward*](https://www.tecnotion.com/wp-content/uploads/2022/07/accurate-cogging-and-linear-ripple-models-for.pdf) — Separates position-dependent detent/cogging from current-dependent ripple in iron-core linear motors.
* **Position-Based Cogging & Ripple Minimization:** [Robotics: Science and Systems (RSS) — *Cogging Torque Ripple Minimization via Position-Based Waveform Compensation*](https://www.roboticsproceedings.org/rss10/p42.pdf) — Direct-drive servo torque-ripple reduction without mechanical gearboxes.
  
---

## AI Collaboration & Credits

* **Author:** Abhishek Singh — Independent Researcher, Rewa, Madhya Pradesh, India (`ORCID: 0009-0004-6913-096X` | `abhishek1033@gmail.com` / `abhishek.s@live.in`).
* **AI Computational Collaborator:** **Google Gemini** — Assisted in analytical structuring, Python/Colab simulation scripts, sensitivity sweeps, stressed-margin verification, and technical documentation.
* **IP & References Policy:** See [`References.md`](References.md) — detailed literature mappings are withheld from public repositories for IP protection and provided upon request.
* **Support:** If this research helps your engineering workflow, consider supporting via [PayPal](https://www.paypal.me/Abhishek1033ubuntu).
