# Should we ship the one-click checkout?

**An A/B test analysis — and why the metric that "won" isn't the metric that matters.**

> TL;DR — In this seeded synthetic case, the one-click variant lifted conversion by **+1.3pp (+13%, p < 0.0001)**. But the experiment did **not establish a positive revenue-per-visitor lift** (difference +$0.15; 95% CI −$0.23 to +$0.52; p = 0.44). Lower AOV among converters is an exploratory diagnostic of the mechanism intentionally encoded in the simulator, not causal proof. **Recommendation: do not ship under a positive-RPV-lift decision rule; iterate, then re-test with RPV as primary.**

---

## 1. The decision on the table

Engineering built a one-click checkout to reduce drop-off. The test shows higher conversion, and the instinct is to ship. Before we do:

> **Does a higher conversion rate actually mean more money — or are we converting more people at a lower value?**

## 2. Experiment design

| | |
|---|---|
| Unit | Visitor (simulated equal allocation to control/variant) |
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

### Exploratory diagnostic — simulated mechanism

Among **converters**, AOV was **$67.91 vs $61.31 (−9.7%, p < 0.0001)**. The lower variant AOV was intentionally encoded in the data generator to represent a hypothetical removed-upsell mechanism. Because conversion is post-treatment, this subgroup comparison is diagnostic, not a clean causal estimate.

```
more conversions  ×  smaller orders  ≈  the same revenue
```

Conversion increased while RPV showed only a small, uncertain observed difference.

## 4. Power and sensitivity

- Designed conversion MDE: +1.2pp → **achieved power 0.99**.
- Sample needed for 80% conversion power: **~10,200 per arm**; the simulation used **25,000**.
- Approximate 80%-power RPV sensitivity at this sample: **$0.53 (~7.9% of control RPV)**.

The power statement applies to conversion, not RPV equivalence. Because no RPV equivalence/non-inferiority margin was prespecified, the defensible conclusion is “no statistically significant RPV improvement,” not “a true zero effect.”

## 5. Recommendation

**Do not ship the one-click checkout as designed.**

- The conversion lift is statistically significant, but a positive RPV lift was not established.
- **Iterate:** investigate the lower converter AOV and test a design that preserves value without assuming the simulated mechanism is causal.
- **Re-test with RPV as the primary metric**, not conversion — this test is the reason why. Conversion-rate optimisation that ignores AOV optimises the wrong number.

**Caveats:** simulated data demonstrates the workflow. Production data also requires validation for assignment integrity, repeated visitors, heavy tails/outliers, refunds, missingness, clustering, sample-ratio mismatch, novelty effects, and segment heterogeneity.

## 6. Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/generate_experiment.py
python3 scripts/analyze_experiment.py
```
