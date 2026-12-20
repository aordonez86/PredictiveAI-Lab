# ATLAS synthetic benchmark

> Evidence label: **synthetic**. This benchmark is not a navigation or safety-of-life validation.

Seed `20261220` · 3120 samples · 6 scenarios

| Scenario | Fault samples | Monitor accuracy | Review recall | Unknown recall | GPS baseline accuracy | Monitor delay |
|---|---:|---:|---:|---:|---:|---:|
| common_step | 280 | 100.0% | 100.0% | 100.0% | 100.0% | 0 |
| gradual_common_drift | 280 | 88.7% | 78.9% | 100.0% | 46.2% | 59 |
| limited_constellation | 65 | 100.0% | 100.0% | 100.0% | 87.5% | N/A |
| multipath_burst | 32 | 100.0% | 100.0% | 100.0% | 93.8% | 0 |
| nominal | 0 | 100.0% | 100.0% | 100.0% | 100.0% | N/A |
| single_constellation_bias | 280 | 100.0% | 100.0% | 100.0% | 100.0% | 0 |

## Aggregate results

- Integrity monitor accuracy: 98.1%
- Single-GPS baseline accuracy: 87.9%
- Integrity monitor errors: 59
- Single-GPS baseline errors: 377

Accuracy includes long nominal periods. The scenario table exposes behavior under each injected condition.

## Interpretation boundary

- All benchmark positions, trajectories and faults are synthetic.
- The local Cartesian model is not a complete GNSS measurement or RAIM implementation.
- Fault labels describe injected inconsistencies and do not attribute intent or cause.
- The monitor is not calibrated or certified for navigation or safety-of-life use.
