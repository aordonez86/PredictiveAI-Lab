# SONORA 1.1.0 benchmark

> Evidence: seeded synthetic overlapping acoustic windows. These measurements are not field results.

| Evaluation | Balanced accuracy | Average precision | False alerts/min | ECE |
| --- | ---: | ---: | ---: | ---: |
| Random windows — invalid for selection | 97.2% | 99.5% | 4.32 | 0.035 |
| Group-disjoint — primary | 64.8% | 65.8% | 84.44 | 0.248 |
| Group-disjoint + feature-noise stress | 53.7% | 53.5% | 46.67 | 0.417 |

The random split shares 40 source groups between training and test. The primary split shares zero groups. Its calibration threshold is fixed on separate source groups.

## Temporal alert consolidation

The frozen persistence policy requires 3 consecutive positive windows and then applies a 6-window cooldown. It consolidates 38 positive background windows into 5 false alert events, an 86.8% reduction. The resulting rate is 92.59 events per 1,000 background windows while synthetic drone-group detection is 100.0%.

## Boundary

SONORA processes anonymous synthetic acoustic windows. It performs no source localization, speech transcription, identity inference, continuous tracking or automated response.
