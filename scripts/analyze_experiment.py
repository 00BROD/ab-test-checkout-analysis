"""
Analyse the checkout A/B test with the rigor a ship decision deserves:
  - Primary metric (conversion): two-proportion z-test + 95% CI on the lift.
  - Guardrail (revenue per visitor): Welch's t-test + 95% CI.
  - Diagnostic (AOV among converters): where the revenue leak comes from.
  - Power: was the test powered to detect the effect we cared about?
Outputs a decision, not just p-values.
"""
import numpy as np
import pandas as pd
from pathlib import Path
from scipy import stats
from statsmodels.stats.proportion import proportions_ztest, proportion_confint
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
df = pd.read_csv(ROOT / "data" / "experiment.csv")
CHARTS = ROOT / "charts"
ALPHA = 0.05

plt.rcParams.update({
    "figure.facecolor": "#0b0f17", "axes.facecolor": "#121826",
    "text.color": "#cbd5e1", "axes.labelcolor": "#cbd5e1",
    "xtick.color": "#94a3b8", "ytick.color": "#94a3b8",
    "axes.edgecolor": "#334155", "font.size": 11,
})

c = df[df.group == "control"]
v = df[df.group == "variant"]
nc, nv = len(c), len(v)


def section(t): print(f"\n{'='*60}\n{t}\n{'='*60}")


# ---------- PRIMARY: conversion ----------
section("PRIMARY METRIC — conversion rate")
xc, xv = c.converted.sum(), v.converted.sum()
pc, pv = xc / nc, xv / nv
z, p_conv = proportions_ztest([xv, xc], [nv, nc])
# 95% CI on the absolute lift (two independent proportions)
se_diff = np.sqrt(pc * (1 - pc) / nc + pv * (1 - pv) / nv)
lift = pv - pc
ci_lo, ci_hi = lift - 1.96 * se_diff, lift + 1.96 * se_diff
print(f"control : {pc:.4f}  ({xc}/{nc})")
print(f"variant : {pv:.4f}  ({xv}/{nv})")
print(f"absolute lift : {lift*100:+.2f} pp   relative : {lift/pc*100:+.1f}%")
print(f"95% CI on lift: [{ci_lo*100:+.2f}, {ci_hi*100:+.2f}] pp")
print(f"two-proportion z = {z:.3f}   p = {p_conv:.4f}   -> "
      f"{'SIGNIFICANT' if p_conv < ALPHA else 'not significant'}")

# ---------- GUARDRAIL: revenue per visitor ----------
section("GUARDRAIL METRIC — revenue per visitor (RPV)")
rpv_c, rpv_v = c.revenue.mean(), v.revenue.mean()
t, p_rpv = stats.ttest_ind(v.revenue, c.revenue, equal_var=False)  # Welch
se_rpv = np.sqrt(c.revenue.var(ddof=1) / nc + v.revenue.var(ddof=1) / nv)
d_rpv = rpv_v - rpv_c
print(f"control RPV : ${rpv_c:.3f}")
print(f"variant RPV : ${rpv_v:.3f}")
print(f"difference  : ${d_rpv:+.3f}   95% CI [${d_rpv-1.96*se_rpv:+.3f}, ${d_rpv+1.96*se_rpv:+.3f}]")
print(f"Welch t = {t:.3f}   p = {p_rpv:.4f}   -> "
      f"{'SIGNIFICANT' if p_rpv < ALPHA else 'not significant'}")

# ---------- DIAGNOSTIC: AOV among converters ----------
section("DIAGNOSTIC — AOV among converters (why RPV didn't move)")
aov_c = c[c.converted == 1].revenue.mean()
aov_v = v[v.converted == 1].revenue.mean()
t2, p_aov = stats.ttest_ind(v[v.converted == 1].revenue, c[c.converted == 1].revenue, equal_var=False)
print(f"control AOV : ${aov_c:.2f}")
print(f"variant AOV : ${aov_v:.2f}   ({(aov_v-aov_c)/aov_c*100:+.1f}%)   p = {p_aov:.4f}")
print("→ Exploratory diagnostic: converter AOV is lower in the simulated variant.")

# ---------- POWER ----------
section("POWER CHECK — was the test adequately powered?")
eff = proportion_effectsize(pc + 0.012, pc)   # MDE we designed for: +1.2pp
power = NormalIndPower().power(effect_size=eff, nobs1=nc, alpha=ALPHA, ratio=1.0)
n_needed = NormalIndPower().solve_power(effect_size=eff, alpha=ALPHA, power=0.8, ratio=1.0)
print(f"design MDE = +1.2pp   achieved power = {power:.2f}   "
      f"(n/arm for 80% power = {n_needed:,.0f}; we ran {nc:,})")
rpv_mde=(stats.norm.ppf(1-ALPHA/2)+stats.norm.ppf(0.8))*se_rpv
print(f"RPV sensitivity (approx. 80% power) = ${rpv_mde:.3f} "
      f"({rpv_mde/rpv_c*100:.1f}% of control RPV); no equivalence margin was prespecified")

# ---------- DECISION ----------
section("DECISION")
print("Ship?  NO — not on the current design.")
print("• Conversion lift is real and significant.")
print("• But revenue per visitor — the metric tied to the business — is NOT")
print("  a statistically significant improvement. This does not prove a true zero")
print("  or equivalence. Lower converter AOV is an exploratory diagnostic of the")
print("  simulated mechanism. Iterate, then re-test against RPV as the primary metric.")

# ---------- CHARTS ----------
def bar_ci(ax, labels, vals, errs, title, ylab, fmt):
    ax.bar(labels, vals, yerr=errs, capsize=8, color=["#64748b", "#6ee7b7"],
           error_kw=dict(ecolor="#f87171", lw=1.5))
    ax.set_title(title, color="#fff"); ax.set_ylabel(ylab)
    ax.set_ylim(0, max(v + e for v, e in zip(vals, errs)) * 1.18)
    for i, (val, err) in enumerate(zip(vals, errs)):
        ax.text(i, val + err * 1.4, fmt.format(val), ha="center", va="bottom", fontsize=10, color="#fff")

fig, ax = plt.subplots(figsize=(7, 4.2))
ci_c = 1.96 * np.sqrt(pc*(1-pc)/nc); ci_v = 1.96 * np.sqrt(pv*(1-pv)/nv)
bar_ci(ax, ["Control", "Variant"], [pc*100, pv*100], [ci_c*100, ci_v*100],
       "Conversion rate (95% CI) — significant lift", "Conversion (%)", "{:.2f}%")
fig.tight_layout(); fig.savefig(CHARTS / "conversion.png", dpi=150); plt.close(fig)

fig, ax = plt.subplots(figsize=(7, 4.2))
ci_rc = 1.96*np.sqrt(c.revenue.var(ddof=1)/nc); ci_rv = 1.96*np.sqrt(v.revenue.var(ddof=1)/nv)
bar_ci(ax, ["Control", "Variant"], [rpv_c, rpv_v], [ci_rc, ci_rv],
       "Revenue per visitor (95% CI) — overlapping, not significant", "RPV ($)", "${:.2f}")
fig.tight_layout(); fig.savefig(CHARTS / "rpv.png", dpi=150); plt.close(fig)

print("\ncharts -> charts/conversion.png, charts/rpv.png")
