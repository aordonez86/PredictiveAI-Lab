# AERIS 1.1.0 benchmark

> Evidence: seeded synthetic IQ fixtures. These measurements are not field results.

| Policy | Known accuracy | Bird→drone false alerts | Unknown rejection | Known coverage | ECE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Closed Set Prototype | 99.0% | 0.0% | 0.0% | 100.0% | 0.010 |
| Open Set Aeris | 97.9% | 0.0% | 85.7% | 98.8% | 0.010 |

## Held-out seed sensitivity

| Metric | Mean | Range | Population SD |
| --- | ---: | ---: | ---: |
| Known Balanced Accuracy | 96.9% | 96.4%–97.9% | 0.5% |
| Bird To Drone False Alert Rate | 0.0% | 0.0%–0.0% | 0.0% |
| Unknown Rejection Rate | 86.5% | 80.0%–91.4% | 3.7% |
| Known Coverage | 97.7% | 97.1%–98.8% | 0.7% |

Training and calibration remain fixed while five independently seeded synthetic test sets vary.

The classifier, temperature, and open-set threshold use independent training and calibration seeds. The test seed is untouched until final evaluation.

## Boundary

AERIS classifies anonymous radar windows for civil protective research. It contains no location, trajectory, identity, intent, targeting, interference, or response capability.
