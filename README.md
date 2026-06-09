# Checkout A/B Test — should we ship the one-click checkout?

A statistical A/B test analysis that ends in a **ship / don't-ship decision**, not just a p-value.

**→ Full writeup: [ANALYSIS.md](ANALYSIS.md)**

![Conversion](charts/conversion.png)

## The call: don't ship

| Metric | Result | Verdict |
|---|---|---|
| Conversion (primary) | +1.3pp / +13%, p < 0.0001 | ✅ significant lift |
| Revenue per visitor (guardrail) | +$0.15, 95% CI [−0.23, +0.52], p = 0.44 | ⚠️ no real change |
| AOV among converters | −9.7%, p < 0.0001 | 🔴 the leak |

The one-click flow converts more people at lower order value — the two cancel. The "winning" metric isn't the one that pays the bills. **Recommendation: fix the AOV leak, re-test against RPV.**

Power check: achieved **0.99** (n needed for 80% = ~10.2K/arm, ran 25K) — the flat revenue result is a real null, not an underpowered test.

## Methods

Two-proportion z-test · Welch's t-test · 95% confidence intervals · power analysis — `scipy` + `statsmodels`.

## Reproduce

```bash
pip install pandas numpy scipy statsmodels matplotlib
python3 scripts/generate_experiment.py
python3 scripts/analyze_experiment.py
```

## License

MIT © Brian Rodriguez
