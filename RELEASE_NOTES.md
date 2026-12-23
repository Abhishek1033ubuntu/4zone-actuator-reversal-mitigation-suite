# Release Notes — `v1.0.0` (Zenodo Deposit & Public Release)

**Repository:** `4zone-actuator-reversal-mitigation-suite`  
**Release Date:** December 23, 2026  
**Author:** Abhishek Singh (`ORCID: 0009-0004-6913-096X`)  
**AI Computational Collaborator:** Google Gemini  
**License:** MIT License  
**Support:** [PayPal.me/Abhishek1033ubuntu](https://www.paypal.me/Abhishek1033ubuntu)

## Summary

Initial public release (`v1.0.0`) establishing a zero-derate **4-Zone multi-physics mitigation framework** (Z1: Maxwell/End-Pull, Z2: Core Magnetostriction, Z3: Lorentz/PWM Ripple, Z4: Mount/Guideway Transfer) for compact rotary AC servomotors (`3,000–6,000 RPM` baseline, `12,000 RPM` high-speed extension) and direct-drive ironcore linear actuators.

## Key Release Highlights

- **Burst-Nominal Qualification (0% Torque/Flux Derate):**
  - **Rotary Optimal (`12 kHz`, `2.5x` potting, `2.0x` damping, `15°` skew):** `-2.32 dB` rated / `-1.53 dB` burst nominal (`-1.61 dB` with `3.0x` damping backup).
  - **Linear Ironcore Optimal (`12 kHz`, `2.5x` bobbin, `1.0x` guide, `h=0.65`):** `-2.51 dB` rated / `-1.75 dB` burst nominal (`-1.92 dB` at `2.0x` guide; `-1.98 dB` at `3.0x` guide).
- **Stressed-Mode Degradation Boundary:** Under simultaneous `-20%` damping retention, `-15%` potting/bobbin stiffness, and `+15%` burst impulse/sideband stress, both zero-derate designs remain quieter than the unmitigated burst baseline (`-0.23` to `-0.54 dB`), establishing **burst nominal** as the qualified envelope.
- **12,000 RPM Liquid-Cooled Advanced-Material Stack:** Thin-gauge/nanocrystalline core (`eddy_factor = 0.35`, `B_sat = 2.15 T`), CFRP/Ti sleeve, `2.5x` high-Tg potting, `3.0x` damping, and `24 kHz` SiC PWM deliver **`-2.81 dB` nominal / `-3.04 dB` stressed** and flip the thermal loss proxy to **`-15.5%`** (with liquid cooling for thermal management).
- **Magnetic Flux Transparency:** `1.4 T` is grazed only as a short-duration rotary tooth burst proxy (`1.45 T`); continuous air-gap flux remains at `1.05 T`, linear yoke peak is `1.35 T`, and `12,000 RPM` tooth proxy is `1.38 T`.

## Zenodo Deposit Contents

- `README.md`, `LICENSE`, `References.md`, `CITATION.cff`, `RELEASE_NOTES.md`
- `sim_4zone_actuator_suite.py` (reproduces all `results/` and `figures/`)
- `results/`: `baseline_metrics.csv`, `oat_sensitivity.csv`, `zero_derate_stressed_margin.csv`, `adv_material_net_delta.json`
- `figures/`: 4 publication figures (OAT, zero-derate stressed margin, 3.0x backup check, advanced-material net delta)
- `docs/4zone_actuator_report.md` (standalone PC engineering report)
