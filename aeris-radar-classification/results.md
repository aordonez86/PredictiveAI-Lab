# AERIS 1.0 benchmark

> Evidence: seeded synthetic IQ fixtures. These measurements are not field results.

| Policy | Known accuracy | Bird→drone false alerts | Unknown rejection | Known coverage | ECE |
| --- | ---: | ---: | ---: | ---: | ---: |
| Closed Set Prototype | 99.0% | 0.0% | 0.0% | 100.0% | 0.010 |
| Open Set Aeris | 97.9% | 0.0% | 85.7% | 98.8% | 0.010 |

The classifier, temperature, and open-set threshold use independent training and calibration seeds. The test seed is untouched until final evaluation.

## Boundary

AERIS classifies anonymous radar windows for civil protective research. It contains no location, trajectory, identity, intent, targeting, interference, or response capability.
