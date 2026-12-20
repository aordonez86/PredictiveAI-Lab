# PARALLAX synthetic benchmark

> Evidence label: **synthetic**. These results do not measure deployed-sensor performance.

Seed `20261220` · 84 independent sessions

| Scenario | Expected decision | Robust accuracy | Zero-lag accuracy | Robust median RMSE (m) |
|---|---|---:|---:|---:|
| clock_shift | review | 78.6% | 64.3% | 0.061 |
| insufficient_geometry | unknown | 100.0% | 100.0% | 0.053 |
| nominal | accept | 92.9% | 100.0% | 0.061 |
| outliers | accept | 100.0% | 0.0% | 0.075 |
| translation_shift | review | 100.0% | 100.0% | 0.061 |
| yaw_drift | review | 100.0% | 100.0% | 0.063 |

## Aggregate comparison

- Robust decision accuracy: 95.2%
- Zero-lag decision accuracy: 77.4%
- Robust review precision: 97.5%
- Robust review recall: 92.9%
- Robust unknown recall: 100.0%

## Median parameter error on identifiable sessions

| Parameter | Robust estimator | Zero-lag baseline |
|---|---:|---:|
| Rotation | 0.223° | 0.411° |
| Translation | 0.057 m | 0.100 m |
| Time bias | 22.5 ms | 40.0 ms |

## Interpretation boundary

- All measurements, trajectories and faults are synthetic.
- The two-dimensional model omits elevation, lens distortion and sensor-specific latency.
- Thresholds are research assumptions and require prospective equipment-specific calibration.
- A successful audit does not certify a sensing system or identify the cause of drift.
