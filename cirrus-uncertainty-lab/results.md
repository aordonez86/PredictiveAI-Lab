# CIRRUS 1.1.0 benchmark

> Evidence: seeded synthetic anonymous event-score streams. These measurements are not field results.

| Policy | Worst-domain automated error | Worst-domain false alerts / 1,000 | Mean review rate |
| --- | ---: | ---: | ---: |
| Naive Mean | 8.9% | 79.0 | 0.0% |
| Calibrated Fusion | 6.7% | 51.0 | 0.0% |
| Cirrus Selective | 0.5% | 2.0 | 41.4% |

## CIRRUS selective policy by stress domain

| Domain | Automated coverage | Automated error | False alerts / 1,000 | Label coverage | Calibrated AURC |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nominal | 87.2% | 0.0% | 0.0 | 89.3% | 0.0002 |
| Radar Clutter | 60.0% | 0.2% | 1.0 | 66.0% | 0.0039 |
| Acoustic Noise | 60.1% | 0.0% | 0.0 | 77.5% | 0.0014 |
| Sensor Dropout | 23.4% | 0.0% | 0.0 | 52.7% | 0.0026 |
| Correlated Shift | 62.1% | 0.5% | 2.0 | 64.8% | 0.0081 |

## Review frontier

| Alpha | Nominal coverage | Nominal error | Worst-domain error | Mean review |
| ---: | ---: | ---: | ---: | ---: |
| 0.05 | 92.1% | 0.0% | 0.8% | 35.5% |
| 0.10 | 87.2% | 0.0% | 0.5% | 41.4% |
| 0.20 | 77.8% | 0.0% | 0.2% | 50.1% |

Split-conformal calibration uses nominal calibration events. Label coverage under shifted domains is an observed audit metric and carries no exchangeability guarantee.

## Boundary

CIRRUS fuses anonymous scores and routes uncertainty to human review. It contains no coordinates, trajectories, identities, intent inference, targeting, interference or automated response.
