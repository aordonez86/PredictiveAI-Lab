# RIVUS — Hydrological Intelligence

Retrospective research on six-hour river-level forecasts using public Colombian hydrological observations. The application helps qualified civil-risk analysts inspect uncertainty and measurement availability. It is not an operational flood-warning service.

## Reproduce

Python 3.12, standard library only. From this project directory:

```sh
python -m unittest -v
python rivus.py
python ../scripts/render_civil_review_dashboards.py rivus-hydrological-intelligence
```

Open `index.html` locally. `results.json` and the dashboard are generated from the frozen data snapshot, without network calls.

## Data and license

The [IDEAM National Open Data catalog](https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Nivel-Instant-neo-del-Rio/bdmn-sqnh) describes the observations as raw and unvalidated. The portal metadata `licenseId` is `CC_40_BY_SA`. The derived hourly snapshot and data-derived outputs are attributed to **Instituto de Hidrología, Meteorología y Estudios Ambientales (IDEAM), Colombia**, under [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). Code retains the repository license. The snapshot was obtained on 2026-12-24, station 0022057010, sensor 0230. See [provenance](data/provenance.json) for query, checksums and transformations. The source can revise records; the frozen CSV is the reproduction authority. Coordinates are omitted. Reported calendar timestamps are preserved without timezone inference. Values retain the declared metre unit. No physical plausibility or official threshold is inferred from raw observations.

## Method

- 2,941 observed hours, 251 absent hours between first and last record in 2025. Duplicate observations within an hour are reduced by median. No missing-value interpolation.
- Construct features from 12 contiguous past observed hours; the six-hour target must be observed. Intermediate future observations are not inputs.
- Calendar split: train targets before October 15, calibrate origins from October 15 and targets before November 15, test origins from November 15. Respect boundaries even when targets are delayed.
- Evaluate persistence with calibrated symmetric residual bounds, linear pinball-loss quantile fits at 0.05/0.50/0.95 (rearranged if they cross), and a split-conformalized interval using the finite-sample order statistic.
- Temporal dependence and distribution shift mean the nominal 90% coverage has no distribution-free guarantee here. Results are descriptive, not flood-event detection accuracy.

| Method | MAE (m) | Coverage | Mean width (m) |
| --- | ---: | ---: | ---: |
| Persistence | 0.158 | 96.72% | 1.320 |
| Quantile regression | 0.148 | 73.77% | 0.396 |
| Calibrated quantiles | 0.148 | 96.62% | 1.243 |

The 811 training, 738 calibration and 1,037 held-out windows overlap temporally within partitions. Calibration improves coverage at a substantial width cost. The persistence interval performs competitively. A single selected station and historical season cannot establish generalization. Further validation needs independently verified levels, other stations, seasonal splits, official datum information, and authorized review.

## Architecture

```mermaid
flowchart LR
 A[Public snapshot] --> B[Hourly integrity and gaps] --> C[Chronological split]
 C --> D[Persistence and quantile models] --> E[Calibration]
 E --> F[Held-out metrics] --> G[Offline report]
```

The [USGS water data API](https://api.waterdata.usgs.gov/) is a potential cross-country extension, not part of this benchmark. Methodological reference: [Romano et al., Conformalized Quantile Regression, 2019](https://arxiv.org/abs/1905.03222).
