"""
Simulate a realistic checkout A/B test at visitor grain.

Setup: Control = current 3-step checkout. Variant = new one-click checkout.

Ground truth baked in (seed=7):
  - Variant genuinely lifts CONVERSION (+~1.2pp) — fewer steps, less drop-off.
  - But one-click removes the cart-review upsell, so AOV DROPS for converters.
  - Net effect on revenue-per-visitor (the metric that pays the bills) is ~flat.

This is the classic trap: the primary metric moves and looks like a win, while
the business guardrail (RPV) does not show a significant lift. AOV among
converters is an exploratory diagnostic for the simulated mechanism.
"""
import numpy as np
import pandas as pd
from pathlib import Path

RNG = np.random.default_rng(7)
OUT = Path(__file__).resolve().parents[1] / "data" / "experiment.csv"

N_PER_ARM = 25000
P_CONTROL, P_VARIANT = 0.100, 0.112      # conversion rates
AOV_CONTROL, AOV_VARIANT = 68.0, 61.0    # avg order value among converters
AOV_SD = 24.0


def arm(name, n, p, aov):
    converted = RNG.random(n) < p
    revenue = np.where(
        converted,
        np.clip(RNG.normal(aov, AOV_SD, n), 5, None),
        0.0,
    )
    return pd.DataFrame({
        "visitor_id": [f"{name[:1]}{i}" for i in range(n)],
        "group": name,
        "converted": converted.astype(int),
        "revenue": np.round(revenue, 2),
    })


def main():
    df = pd.concat([
        arm("control", N_PER_ARM, P_CONTROL, AOV_CONTROL),
        arm("variant", N_PER_ARM, P_VARIANT, AOV_VARIANT),
    ], ignore_index=True)
    df = df.sample(frac=1, random_state=7).reset_index(drop=True)  # shuffle assignment order
    df.to_csv(OUT, index=False)
    print(f"rows={len(df):,}  ->  {OUT}")
    print(df.groupby("group").agg(
        visitors=("visitor_id", "size"),
        conv_rate=("converted", "mean"),
        rev_per_visitor=("revenue", "mean"),
    ).round(4).to_string())


if __name__ == "__main__":
    main()
