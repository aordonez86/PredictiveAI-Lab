# CIRRUS

CIRRUS is a multimodal uncertainty laboratory for civil protective sensing. It combines anonymous radar and acoustic confidence scores, evaluates domain shift and treats human review as a valid system output.

Every committed score stream is synthetic. CIRRUS does not claim performance on AERIS, SONORA, physical sensors or a real site.

## Reproduce

Python 3.11 or newer is sufficient.

```bash
cd cirrus-uncertainty-lab
python -m unittest -v
python evaluate.py
python -m json.tool schema/event.schema.json >/dev/null
```

The evaluator deterministically regenerates `results.json`, `results.md` and `index.html`.

## Policies compared

1. **Naive mean** averages available sensor scores and always decides.
2. **Calibrated fusion** learns missingness-aware logistic fusion and applies held-out temperature scaling.
3. **CIRRUS selective** adds a split-conformal label set plus review gates for missing or strongly disagreeing modalities.

All policies receive the same held-out events across nominal, radar-clutter, acoustic-noise, sensor-dropout and correlated-shift domains.

## What is measured

- automated coverage and review rate
- error among automated decisions
- false alerts and misses per 1,000 total events
- expected calibration error
- conformal label coverage and average set size
- risk-coverage curves
- area under the risk-coverage curve and a three-point review frontier
- worst-domain summaries

See the [methodology](docs/METHODOLOGY.md), [model card](docs/MODEL_CARD.md) and machine-readable [event schema](schema/event.schema.json).

## Integration boundary

The schema accepts two anonymous probabilities and optional quality indicators. A future experiment can transform held-out AERIS and SONORA outputs into this schema after both projects complete public-data validation. Training and test partitions must remain aligned by acquisition group. CIRRUS cannot turn synthetic evidence into a field claim.

## Safety and privacy

Inputs contain no coordinates, raw audio, identities or trajectories. CIRRUS provides `clear`, `alert` or `review` evidence for an accountable operator. It contains no intent inference, targeting, interference, neutralization or automated response.

## Limitations

- Synthetic score distributions simplify real sensor dependence and drift.
- Conformal coverage relies on exchangeability and is not guaranteed under the stress shifts.
- The disagreement guard is calibrated to the frozen fixture.
- No prospective, site-separated or physical-sensor validation has occurred.

## References

Primary methods and governance references are registered in `sources.json`. Repository code follows the portfolio license.

