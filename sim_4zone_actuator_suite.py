import json
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("results", exist_ok=True)
os.makedirs("figures", exist_ok=True)

# ==============================================================================
# 1. Core 4-Zone Evaluators
# ==============================================================================

def eval_rotary(pwm, pot, damp, skew_deg=0.0, b_sat=1.90, burst=False, derate=0.0):
    b_gap = 1.05 * (1.0 - derate) * (1.35 if burst else 1.0)
    b_tooth = (1.20 if not burst else 1.45) * (1.0 - 0.5 * derate)
    skew_rad = np.deg2rad(skew_deg)
    skew_factor = 1.0 if abs(skew_rad) < 1e-4 else abs(np.sin(skew_rad * 2.0) / (skew_rad * 2.0))
    sat_margin = b_sat / b_tooth
    knee = 1.0 + max(0.0, (1.35 - sat_margin) * 3.0) ** 2

    z1 = 0.72 * ((b_gap / 1.05) ** 2) * (0.4 + 0.6 * skew_factor)
    z2 = 0.22 * ((b_tooth / 1.20) ** 2) * knee
    z3 = 0.68 * (8.0 / pwm) * (1.0 / np.sqrt(pot)) * (1.30 if burst else 1.0)
    z4 = 0.45 / np.sqrt(damp)
    rss = float(np.sqrt(z1**2 + z2**2 + z3**2 + z4**2))
    return rss, (z1, z2, z3, z4)


def eval_linear(pwm, bob, guide, harn, end_trim=1.15, b_sat=1.90, ironless=False, burst=False):
    mult = 1.40 if burst else 1.0
    z1 = 0.0 if ironless else 0.52 * ((1.25 if burst else 1.0) ** 2) * (end_trim * (1.25 if burst else 1.0))
    z2 = 0.10 if ironless else 0.16 * (1.20 if burst else 0.90) * (1.0 if b_sat >= 1.90 else 1.2)
    z3 = 0.84 * (12.0 / pwm) * (1.0 / np.sqrt(bob)) * mult
    z4 = 0.62 * (1.0 / np.sqrt(guide)) * harn
    rss = float(np.sqrt(z1**2 + z2**2 + z3**2 + z4**2))
    return rss, (z1, z2, z3, z4)


def eval_rotary_12k_adv(rpm_mode, pwm_khz, pot_mult, damp_mult, skew_deg, b_sat, eddy_factor, sleeve_gap_pen, dv_dt_emi_pen, stressed=False):
    is_12k = (rpm_mode == "12k")
    f_elec = (3000/60*4) if rpm_mode == "rated" else ((6000/60*4) if rpm_mode == "burst" else (12000/60*4))

    b_gap = (1.05 * (1.35 if rpm_mode == "burst" else (1.20 if is_12k else 1.0))) * sleeve_gap_pen
    skew_rad = np.deg2rad(skew_deg)
    skew_factor = 1.0 if abs(skew_rad) < 1e-4 else abs(np.sin(skew_rad * 2.0) / (skew_rad * 2.0))
    z1 = 0.72 * ((b_gap / 1.05) ** 2) * (0.4 + 0.6 * skew_factor)

    b_tooth = 1.20 if rpm_mode == "rated" else (1.45 if rpm_mode == "burst" else 1.38)
    sat_margin = b_sat / b_tooth
    knee = 1.0 + max(0.0, (1.35 - sat_margin) * 3.0) ** 2
    freq_scale = (f_elec / 200.0) ** 1.35 * eddy_factor
    z2 = 0.22 * ((b_tooth / 1.20) ** 2) * knee * np.sqrt(freq_scale)

    duty_z3 = 1.0 if rpm_mode == "rated" else (1.30 if rpm_mode == "burst" else 1.45)
    z3 = 0.68 * (8.0 / pwm_khz) * (1.0 / np.sqrt(pot_mult)) * duty_z3 * dv_dt_emi_pen
    z4 = 0.45 / np.sqrt(damp_mult)

    if stressed:
        z1 *= 1.15
        z2 *= 1.10
        z3 = (z3 / np.sqrt(0.85)) * 1.15
        z4 = (z4 / np.sqrt(0.80)) * 1.15

    rss = float(np.sqrt(z1**2 + z2**2 + z3**2 + z4**2))
    loss_proxy = (
        0.35 * (f_elec / 200.0) * eddy_factor
        + 0.40 * (pwm_khz / 8.0) ** 1.3 * (0.65 if pwm_khz >= 20 else 1.0)
        + 0.25 * (1.0 / np.sqrt(pot_mult))
    )
    return rss, loss_proxy


def eval_linear_adv(mode, pwm_khz, bob_mult, guide_mult, harn_mult, ironless=False, stressed=False):
    burst = (mode == "burst")
    mult = 1.40 if burst else 1.0
    z1 = 0.0 if ironless else 0.52 * ((1.25 if burst else 1.0) ** 2) * (1.15 * (1.25 if burst else 1.0))
    z2 = 0.08 if ironless else 0.16 * (1.20 if burst else 0.90)
    z3 = 0.84 * (12.0 / pwm_khz) * (1.0 / np.sqrt(bob_mult)) * mult
    z4 = 0.62 * (1.0 / np.sqrt(guide_mult)) * harn_mult
    if stressed:
        z1 *= 1.15
        z2 *= 1.10
        z3 = (z3 / np.sqrt(0.85)) * 1.15
        z4 = (z4 / np.sqrt(0.80)) * 1.15
    rss = float(np.sqrt(z1**2 + z2**2 + z3**2 + z4**2))
    loss_proxy = 0.45 * (pwm_khz / 12.0) ** 1.25 + 0.35 / np.sqrt(bob_mult) + 0.20 * harn_mult
    return rss, loss_proxy


# ==============================================================================
# 2. Export Baseline Metrics CSV
# ==============================================================================
r_r0, r_zr0 = eval_rotary(8.0, 1.0, 1.0, 0.0, 1.90, burst=False)
r_b0, r_zb0 = eval_rotary(8.0, 1.0, 1.0, 0.0, 1.90, burst=True)
l_r0, l_zr0 = eval_linear(12.0, 1.0, 1.0, 1.0, end_trim=1.15, b_sat=1.90, burst=False)
l_b0, l_zb0 = eval_linear(12.0, 1.0, 1.0, 1.0, end_trim=1.15, b_sat=1.90, burst=True)

def shares(z_tuple, rss):
    denom = rss ** 2
    return [round(100.0 * (z ** 2) / denom, 1) for z in z_tuple]

baseline_df = pd.DataFrame([
    {"Zone": "Z1_Maxwell_EndPull", "Rotary_Rated_%": shares(r_zr0, r_r0)[0], "Rotary_Burst_%": shares(r_zb0, r_b0)[0],
     "Linear_Rated_%": shares(l_zr0, l_r0)[0], "Linear_Burst_%": shares(l_zb0, l_b0)[0]},
    {"Zone": "Z2_Core_Magnetostriction", "Rotary_Rated_%": shares(r_zr0, r_r0)[1], "Rotary_Burst_%": shares(r_zb0, r_b0)[1],
     "Linear_Rated_%": shares(l_zr0, l_r0)[1], "Linear_Burst_%": shares(l_zb0, l_b0)[1]},
    {"Zone": "Z3_Lorentz_PWM_Ripple", "Rotary_Rated_%": shares(r_zr0, r_r0)[2], "Rotary_Burst_%": shares(r_zb0, r_b0)[2],
     "Linear_Rated_%": shares(l_zr0, l_r0)[2], "Linear_Burst_%": shares(l_zb0, l_b0)[2]},
    {"Zone": "Z4_Mount_Guideway_H", "Rotary_Rated_%": shares(r_zr0, r_r0)[3], "Rotary_Burst_%": shares(r_zb0, r_b0)[3],
     "Linear_Rated_%": shares(l_zr0, l_r0)[3], "Linear_Burst_%": shares(l_zb0, l_b0)[3]},
    {"Zone": "Baseline_RSS_Proxy", "Rotary_Rated_%": round(r_r0, 3), "Rotary_Burst_%": round(r_b0, 3),
     "Linear_Rated_%": round(l_r0, 3), "Linear_Burst_%": round(l_b0, 3)},
])
baseline_df.to_csv("results/baseline_metrics.csv", index=False)

# ==============================================================================
# 3. Export OAT Sensitivity CSV & Figure
# ==============================================================================
rot_oat = [
    ("Z3: PWM 8 -> 16 kHz", 20*np.log10(eval_rotary(16.0,1.0,1.0,0,1.9,False)[0]/r_r0), 20*np.log10(eval_rotary(16.0,1.0,1.0,0,1.9,True)[0]/r_b0)),
    ("Z3: Slot potting 1.0x -> 2.5x", 20*np.log10(eval_rotary(8.0,2.5,1.0,0,1.9,False)[0]/r_r0), 20*np.log10(eval_rotary(8.0,2.5,1.0,0,1.9,True)[0]/r_b0)),
    ("Z1: Flux derate 1.05 -> 0.90 T", 20*np.log10(eval_rotary(8.0,1.0,1.0,0,1.9,False,derate=0.1429)[0]/r_r0), 20*np.log10(eval_rotary(8.0,1.0,1.0,0,1.9,True,derate=0.1429)[0]/r_b0)),
    ("Z4: Mount damping n 0.02 -> 0.06", 20*np.log10(eval_rotary(8.0,1.0,3.0,0,1.9,False)[0]/r_r0), 20*np.log10(eval_rotary(8.0,1.0,3.0,0,1.9,True)[0]/r_b0)),
    ("Z1: Skew 0 -> 15 deg", 20*np.log10(eval_rotary(8.0,1.0,1.0,15.0,1.9,False)[0]/r_r0), 20*np.log10(eval_rotary(8.0,1.0,1.0,15.0,1.9,True)[0]/r_b0)),
    ("Z2: Core B_sat 1.90 -> 2.15 T", 20*np.log10(eval_rotary(8.0,1.0,1.0,0,2.15,False)[0]/r_r0), 20*np.log10(eval_rotary(8.0,1.0,1.0,0,2.15,True)[0]/r_b0)),
]
lin_oat = [
    ("Z3: PWM 12 -> 24 kHz", 20*np.log10(eval_linear(24.0,1.0,1.0,1.0,1.15,1.9,False,False)[0]/l_r0), 20*np.log10(eval_linear(24.0,1.0,1.0,1.0,1.15,1.9,False,True)[0]/l_b0)),
    ("Z3: Bobbin stiffness 1.0x -> 2.5x", 20*np.log10(eval_linear(12.0,2.5,1.0,1.0,1.15,1.9,False,False)[0]/l_r0), 20*np.log10(eval_linear(12.0,2.5,1.0,1.0,1.15,1.9,False,True)[0]/l_b0)),
    ("Z4: Guide damping n 0.025 -> 0.075", 20*np.log10(eval_linear(12.0,1.0,3.0,1.0,1.15,1.9,False,False)[0]/l_r0), 20*np.log10(eval_linear(12.0,1.0,3.0,1.0,1.15,1.9,False,True)[0]/l_b0)),
    ("Z4: Flex-harness decouple 1.0 -> 0.65", 20*np.log10(eval_linear(12.0,1.0,1.0,0.65,1.15,1.9,False,False)[0]/l_r0), 20*np.log10(eval_linear(12.0,1.0,1.0,0.65,1.15,1.9,False,True)[0]/l_b0)),
    ("Z1: End-effect trim 1.15 -> 0.90", 20*np.log10(eval_linear(12.0,1.0,1.0,1.0,0.90,1.9,False,False)[0]/l_r0), 20*np.log10(eval_linear(12.0,1.0,1.0,1.0,0.90,1.9,False,True)[0]/l_b0)),
    ("Z2: Core B_sat 1.90 -> 2.15 T", 20*np.log10(eval_linear(12.0,1.0,1.0,1.0,1.15,2.15,False,False)[0]/l_r0), 20*np.log10(eval_linear(12.0,1.0,1.0,1.0,1.15,2.15,False,True)[0]/l_b0)),
]

oat_df = pd.DataFrame(
    [{"Branch": "Rotary", "Lever": k, "Rated_dB": round(r, 2), "Burst_dB": round(b, 2)} for k, r, b in rot_oat] +
    [{"Branch": "Linear", "Lever": k, "Rated_dB": round(r, 2), "Burst_dB": round(b, 2)} for k, r, b in lin_oat]
)
oat_df.to_csv("results/oat_sensitivity.csv", index=False)

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 4.8), dpi=140)
fig.patch.set_facecolor("white")
for ax, data, title, c1, c2 in [
    (ax1, rot_oat, "Rotary AC Servo: OAT Sensitivity", "#2563eb", "#ea580c"),
    (ax2, lin_oat, "Linear Actuator: OAT Sensitivity", "#0f766e", "#f59e0b"),
]:
    y = np.arange(len(data))[::-1]
    ax.barh(y + 0.18, [d[1] for d in data], 0.35, label="Rated Duty (dB)", color=c1)
    ax.barh(y - 0.18, [d[2] for d in data], 0.35, label="Burst Duty (dB)", color=c2)
    ax.set_yticks(y)
    ax.set_yticklabels([d[0] for d in data], fontsize=8.5)
    ax.axvline(0.0, color="#0f172a", lw=0.9)
    ax.set_xlabel("RSS Change (dB, negative = quieter)")
    ax.set_title(title, fontweight="bold")
    ax.grid(axis="x", ls="--", alpha=0.45)
    ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig("figures/oat_sensitivity_rotary_linear.png", bbox_inches="tight")
plt.close()

# ==============================================================================
# 4. Zero-Derate Stressed-Margin Check CSV & Figures
# ==============================================================================
def stressed_rotary(pwm, pot, damp, skew):
    nom_r, _ = eval_rotary(pwm, pot, damp, skew, 1.90, burst=False)
    nom_b, z_b = eval_rotary(pwm, pot, damp, skew, 1.90, burst=True)
    z1_s = z_b[0] * 1.15
    z2_s = z_b[1] * 1.10
    z3_s = 0.68 * (8.0 / pwm) * (1.0 / np.sqrt(pot * 0.85)) * 1.30 * 1.15
    z4_s = (0.45 / np.sqrt(damp * 0.80)) * 1.15
    str_b = np.sqrt(z1_s**2 + z2_s**2 + z3_s**2 + z4_s**2)
    return round(20*np.log10(nom_r/r_r0), 2), round(20*np.log10(nom_b/r_b0), 2), round(20*np.log10(str_b/r_b0), 2)

def stressed_linear(pwm, bob, guide, harn):
    nom_r, _ = eval_linear(pwm, bob, guide, harn, 1.15, 1.90, False, burst=False)
    nom_b, z_b = eval_linear(pwm, bob, guide, harn, 1.15, 1.90, False, burst=True)
    z1_s = z_b[0] * 1.15
    z2_s = z_b[1] * 1.10
    z3_s = 0.84 * (12.0 / pwm) * (1.0 / np.sqrt(bob * 0.85)) * 1.40 * 1.15
    z4_s = (0.62 / np.sqrt(guide * 0.80)) * harn * 1.15
    str_b = np.sqrt(z1_s**2 + z2_s**2 + z3_s**2 + z4_s**2)
    return round(20*np.log10(nom_r/l_r0), 2), round(20*np.log10(nom_b/l_b0), 2), round(20*np.log10(str_b/l_b0), 2)

zd_rows = [
    ("Rotary Optimal (2.0x damp)", *stressed_rotary(12.0, 2.5, 2.0, 15.0)),
    ("Rotary Backup (3.0x damp)", *stressed_rotary(12.0, 2.5, 3.0, 15.0)),
    ("Rotary High-PWM (3.0x damp)", *stressed_rotary(16.0, 2.5, 3.0, 15.0)),
    ("Linear Optimal (1.0x guide, h=0.65)", *stressed_linear(12.0, 2.5, 1.0, 0.65)),
    ("Linear Backup (2.0x guide, h=0.65)", *stressed_linear(12.0, 2.5, 2.0, 0.65)),
    ("Linear Backup (3.0x guide, h=0.65)", *stressed_linear(12.0, 2.5, 3.0, 0.65)),
]
zd_df = pd.DataFrame([
    {"Case": c, "Rated_dB": r, "Burst_Nom_dB": bn, "Burst_Stressed_dB": bs, "Margin_vs_minus1_5_dB": round(-1.5 - bs, 2)}
    for c, r, bn, bs in zd_rows
])
zd_df.to_csv("results/zero_derate_stressed_margin.csv", index=False)

fig, ax = plt.subplots(figsize=(11.5, 4.8), dpi=140)
fig.patch.set_facecolor("white")
x = np.arange(len(zd_df))
w = 0.26
ax.bar(x - w, zd_df["Rated_dB"], w, label="Rated Nominal (dB)", color="#3b82f6")
ax.bar(x, zd_df["Burst_Nom_dB"], w, label="Burst Nominal (dB)", color="#0f766e")
ax.bar(x + w, zd_df["Burst_Stressed_dB"], w, label="Burst Stressed (dB)", color="#ea580c")
ax.axhline(-1.5, color="#16a34a", ls="--", lw=1.3, label="Target (-1.5 dB)")
ax.axhline(0.0, color="#0f172a", lw=1.0)
ax.set_xticks(x)
ax.set_xticklabels(zd_df["Case"], rotation=16, ha="right", fontsize=8.8)
ax.set_ylabel("Delta vs. Unmitigated Base (dB)")
ax.set_title("Zero-Derate Stressed-Margin Check (Including 3.0x Damping & Harness-Isolated Backups)", fontweight="bold")
ax.grid(axis="y", ls="--", alpha=0.45)
ax.legend(fontsize=8.5)
plt.tight_layout()
plt.savefig("figures/zero_derate_3x_backup_check.png", bbox_inches="tight")
plt.close()

# ==============================================================================
# 5. Full Advanced-Material Stack JSON & Figure (Including 12,000 RPM)
# ==============================================================================
rot_base = dict(pwm_khz=8.0, pot_mult=1.0, damp_mult=1.0, skew_deg=0.0, b_sat=1.90, eddy_factor=1.0, sleeve_gap_pen=1.0, dv_dt_emi_pen=1.0)
rot_adv  = dict(pwm_khz=24.0, pot_mult=2.5, damp_mult=3.0, skew_deg=15.0, b_sat=2.15, eddy_factor=0.35, sleeve_gap_pen=1.03, dv_dt_emi_pen=1.18)
lin_base = dict(pwm_khz=12.0, bob_mult=1.0, guide_mult=1.0, harn_mult=1.0, ironless=False)
lin_adv  = dict(pwm_khz=24.0, bob_mult=2.5, guide_mult=3.0, harn_mult=0.65, ironless=False)

adv_rows = []
for mode in ["rated", "burst", "12k"]:
    r0, l0 = eval_rotary_12k_adv(mode, **rot_base, stressed=False)
    r1, l1 = eval_rotary_12k_adv(mode, **rot_adv, stressed=False)
    r0s, _ = eval_rotary_12k_adv(mode, **rot_base, stressed=True)
    r1s, _ = eval_rotary_12k_adv(mode, **rot_adv, stressed=True)
    adv_rows.append({
        "Branch": f"Rotary ({mode})",
        "Base_RSS": round(r0, 3), "Adv_RSS": round(r1, 3),
        "Net_dB_Nom": round(20*np.log10(r1/r0), 2),
        "Net_dB_Str": round(20*np.log10(r1s/r0s), 2),
        "Loss_Delta_pct": round((l1/l0 - 1.0)*100, 1),
    })

for mode in ["rated", "burst"]:
    l0_rss, l0_loss = eval_linear_adv(mode, **lin_base, stressed=False)
    l1_rss, l1_loss = eval_linear_adv(mode, **lin_adv, stressed=False)
    l0s, _ = eval_linear_adv(mode, **lin_base, stressed=True)
    l1s, _ = eval_linear_adv(mode, **lin_adv, stressed=True)
    adv_rows.append({
        "Branch": f"Linear ({mode})",
        "Base_RSS": round(l0_rss, 3), "Adv_RSS": round(l1_rss, 3),
        "Net_dB_Nom": round(20*np.log10(l1_rss/l0_rss), 2),
        "Net_dB_Str": round(20*np.log10(l1s/l0s), 2),
        "Loss_Delta_pct": round((l1_loss/l0_loss - 1.0)*100, 1),
    })

with open("results/adv_material_net_delta.json", "w") as f:
    json.dump({"version": "1.0.0", "cooling_12k_rpm": "liquid_cooling_jacket", "results": adv_rows}, f, indent=2)

adv_df = pd.DataFrame(adv_rows)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.5, 5.0), dpi=140)
fig.patch.set_facecolor("white")
x = np.arange(len(adv_df))
w = 0.35
ax1.bar(x - w/2, adv_df["Net_dB_Nom"], w, label="Nominal Net dB", color="#2563eb")
ax1.bar(x + w/2, adv_df["Net_dB_Str"], w, label="Stressed Net dB", color="#0d9488")
ax1.axhline(-1.5, color="#16a34a", ls="--", lw=1.2, label="Target (-1.5 dB)")
ax1.axhline(0.0, color="#0f172a", lw=1.0)
ax1.set_xticks(x)
ax1.set_xticklabels(adv_df["Branch"], rotation=18, ha="right", fontsize=9)
ax1.set_ylabel("Net RSS Delta vs. Baseline (dB)")
ax1.set_title("Full Advanced-Material Stack: Net Noise Delta", fontweight="bold")
ax1.grid(axis="y", ls="--", alpha=0.45)
ax1.legend(fontsize=8.5)

colors_loss = ["#dc2626" if v > 0 else "#16a34a" for v in adv_df["Loss_Delta_pct"]]
ax2.bar(x, adv_df["Loss_Delta_pct"], width=0.55, color=colors_loss)
ax2.axhline(0.0, color="#0f172a", lw=1.0)
ax2.set_xticks(x)
ax2.set_xticklabels(adv_df["Branch"], rotation=18, ha="right", fontsize=9)
ax2.set_ylabel("Loss / Thermal Proxy Delta (%)")
ax2.set_title("Switching + Core Loss Proxy Delta (+ = Higher Heat)", fontweight="bold")
ax2.grid(axis="y", ls="--", alpha=0.45)
plt.tight_layout()
plt.savefig("figures/adv_material_stack_net_delta.png", bbox_inches="tight")
plt.close()

print("All results/*.csv, results/*.json, and figures/*.png generated successfully.")
