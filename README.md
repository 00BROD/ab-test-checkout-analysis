# Checkout A/B Test — should we ship the one-click checkout?

A statistical A/B test analysis that ends in a **ship / don't-ship decision**, not just a p-value.

> **Portfolio simulation:** this is a seeded, visitor-level synthetic experiment (`seed=7`, 25,000 visitors per arm). It demonstrates the same statistical workflow used on production experiment data; it is not presented as a real company's test.

**→ Full writeup: [ANALYSIS.md](ANALYSIS.md)**

![Conversion](charts/conversion.png)

## The call: don't ship

| Metric | Result | Verdict |
|---|---|---|
| Conversion (primary) | +1.3pp / +13%, p < 0.0001 | ✅ significant lift |
| Revenue per visitor (guardrail) | +$0.15, 95% CI [−0.23, +0.52], p = 0.44 | ⚠️ no significant improvement |
| AOV among converters | −9.7%, p < 0.0001 | exploratory diagnostic |

The variant converts more visitors, but the experiment does not establish a positive RPV lift. Lower AOV among converters is a diagnostic of the mechanism intentionally encoded in the simulation—not causal proof from a post-treatment subgroup. **Recommendation: do not ship under a positive-RPV-lift rule; iterate and re-test against RPV.**

The test had **0.99 power for the prespecified +1.2pp conversion MDE**. That calculation does not prove RPV equivalence: approximate 80%-power RPV sensitivity is **$0.53 (~7.9%)**, and no equivalence margin was prespecified.

![Revenue per visitor](charts/rpv.png)

## Methods

Two-proportion z-test · Welch's t-test · 95% confidence intervals · conversion power analysis · RPV sensitivity — `scipy` + `statsmodels`.

## What this demonstrates

- Choosing a business guardrail instead of celebrating a vanity-metric win
- Confidence intervals, significance testing, power, and effect-size interpretation
- Converting statistical evidence into a clear product decision
- Diagnosing a simulated mechanism without turning a post-treatment comparison into a causal claim

## Reproduce

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python3 scripts/generate_experiment.py
python3 scripts/analyze_experiment.py
python3 -m unittest discover -s tests -v
```

## License

MIT © Brian Rodriguez
