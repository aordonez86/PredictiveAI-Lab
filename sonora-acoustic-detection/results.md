# SONORA 1.0 benchmark

> Evidence: seeded synthetic overlapping acoustic windows. These measurements are not field results.

| Evaluation | Balanced accuracy | Average precision | False alerts/min | ECE |
| --- | ---: | ---: | ---: | ---: |
| Random windows — invalid for selection | 97.2% | 99.5% | 4.32 | 0.035 |
| Group-disjoint — primary | 64.8% | 65.8% | 84.44 | 0.248 |
| Group-disjoint + feature-noise stress | 53.7% | 53.5% | 46.67 | 0.417 |

The random split shares 40 source groups between training and test. The primary split shares zero groups. Its calibration threshold is fixed on separate source groups.

## Boundary

SONORA processes anonymous synthetic acoustic windows. It performs no source localization, speech transcription, identity inference, continuous tracking or automated response.
