# NEXUS synthetic benchmark

> Evidence label: **synthetic**. These results do not measure field performance.

Seed `20261219` · 2600 observations · 5 scenarios

| Scenario | Fault observations | Robust recall | Baseline recall | Robust delay |
|---|---:|---:|---:|---:|
| nominal | 0 | 100.0% | 100.0% | N/A |
| drift | 280 | 91.1% | 0.0% | 25 |
| jump | 280 | 100.0% | 100.0% | 0 |
| replay | 12 | 100.0% | 100.0% | 0 |
| reference_degradation | 280 | 100.0% | 100.0% | 0 |

## Aggregate results

- Robust recall: 97.1%
- Fixed-offset recall: 67.1%
- Robust false-positive rate: 0.0%
- Fixed-offset false-positive rate: 0.0%

## Interpretation boundary

- All clocks, faults and references are synthetic.
- The monitor detects inconsistency and does not identify a physical cause or actor.
- Thresholds require prospective calibration for each civil sensor network.
- Three references in the fixture are an experimental assumption, not a deployment requirement.
