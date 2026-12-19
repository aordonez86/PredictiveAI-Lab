# IGNIS synthetic benchmark

> Evidence label: **synthetic**. Active-fire observations are screening evidence, not confirmed wildfires.

Seed `20261219` · 413 observations · 96 review labels

## Chronological split

| Partition | Days | Rows | Use |
|---|---:|---:|---|
| Train | 0-53 | 241 | Fit scaler and model |
| Validation | 54-71 | 77 | Select threshold |
| Test | 72-89 | 95 | Final comparison |

## Held-out test results

| Method | Precision | Recall | F1 | False-positive rate | Brier score |
|---|---:|---:|---:|---:|---:|
| Temporal model | 97.0% | 100.0% | 98.5% | 1.6% | 0.017731 |
| Confidence + proximity rule | 49.2% | 100.0% | 66.0% | 52.4% | 0.347368 |

The decision threshold `0.10` was selected on validation data before test scoring.

## Standardized coefficients

Coefficients describe this synthetic fit. They are associations within the fixture and are not causal effects.

| Feature | Coefficient |
|---|---:|
| confidence | -0.215312 |
| brightness | 1.878499 |
| log_frp | 1.355240 |
| infrastructure_proximity | 0.509650 |
| recent_cluster_density | 0.718490 |
| historical_recurrence | -1.093364 |

## Interpretation boundary

- All benchmark observations, labels and infrastructure sites are synthetic.
- Active-fire observations are thermal-anomaly evidence and do not by themselves confirm a wildfire.
- The model is not calibrated or validated for operational alerting.
- The benchmark omits weather, fuels, terrain, cloud, sensor-specific uncertainty and incident verification.
- Human verification remains required before any protective action.
