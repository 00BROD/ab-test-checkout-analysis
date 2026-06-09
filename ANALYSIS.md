# Should we ship the one-click checkout?

**An A/B test analysis — and why the metric that "won" isn't the metric that matters.**

> TL;DR — The one-click checkout lifted conversion by **+1.3pp (+13%, p < 0.0001)** — a clear, well-powered win on the primary metric. But **revenue per visitor did not move** (95% CI on the difference crosses zero, p = 0.44), because one-click **cut AOV by ~10%** ($68 → $61). The conversion win is cancelled by lower order value. **Recommendation: do not ship as designed.** Fix the AOV leak, then re-test against revenue as the primary metric.

---

## 1. The decision on the table

Engineering built a one-click checkout to reduce drop-off. The test shows higher conversion, and the instinct is to ship. Before we do:

> **Does a higher conversion rate actually mean more money — or are we converting more people at a lower value?**

## 2. Experiment design

| | |
|---|---|
| Unit | Visitor (randomised to control/variant) |
| Control | Current 3-step checkout |
| Variant | New one-click checkout |
| Primary metric | Conversion rate |
| **Guardrail metric** | **Revenue per visitor (RPV)** |
| Sample | 25,000 visitors per arm (50,000 total) |
| α | 0.05, two-sided |

Data is simulated at visitor grain ([`scripts/generate_experiment.py`](scripts/generate_experiment.py)) and analysed in [`scripts/analyze_experiment.py`](scripts/analyze_experiment.py).

## 3. Results

### Primary — conversion: a real, significant lift

![Conversion](charts/conversion.png)

| | Conversion | n |
|---|--:|--:|
| Control | 9.86% | 2,465 / 25,000 |
| Variant | 11.16% | 2,790 / 25,000 |

- Absolute lift **+1.30pp**, relative **+13.2%**
- 95% CI on the lift: **[+0.76, +1.84] pp** (excludes 0)
- Two-proportion z-test: **z = 4.74, p < 0.0001 → significant**

Taken alone, this ships. But conversion is a *step*, not the goal.

### Guardrail — revenue per visitor: did NOT move

![RPV](charts/rpv.png)

| | RPV |
|---|--:|
| Control | $6.70 |
| Variant | $6.84 |

- Difference **+$0.15**, 95% CI **[−$0.23, +$0.52]** — **crosses zero**
- Welch's t-test: **t = 0.77, p = 0.44 → not significant**

We cannot claim the variant makes more money per visitor.

### Diagnostic — where the money leaked

Among **converters**, AOV fell from **$67.91 → $61.31 (−9.7%, p < 0.0001)**. The one-click flow removes the cart-review step where customers add items / accept upsells. So:

```
more conversions  ×  smaller orders  ≈  the same revenue
```

The primary metric and the guardrail moved in opposite directions and roughly cancelled.

## 4. Was the null on RPV just an underpowered test?

No — and this is the question that separates a real read from a guess.

- Designed MDE: +1.2pp on conversion → **achieved power 0.99**.
- Sample needed for 80% power: **~10,200 per arm**; we ran **25,000**.

The test was *over*-powered for the effect we cared about. The flat RPV is a real null, not noise from too small a sample.

## 5. Recommendation

**Do not ship the one-click checkout as designed.**

- The conversion lift is genuine, but it is being paid for with a ~10% drop in order value, leaving revenue per visitor flat.
- **Iterate:** preserve the cart-review upsell inside the one-click path (e.g. a one-tap "add recommended items" before confirm).
- **Re-test with RPV as the primary metric**, not conversion — this test is the reason why. Conversion-rate optimisation that ignores AOV optimises the wrong number.

**Caveats:** simulated data demonstrates the methodology; on production data the tests are identical. A full readout would also check sample-ratio mismatch (SRM), novelty effects over time, and segment heterogeneity (new vs returning, device).

## 6. Reproduce

```bash
pip install pandas numpy scipy statsmodels matplotlib
python3 scripts/generate_experiment.py
python3 scripts/analyze_experiment.py
```
