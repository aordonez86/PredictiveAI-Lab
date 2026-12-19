# IGNIS

IGNIS is a reproducible civil-resilience prototype for prioritizing active-fire observations near synthetic critical infrastructure. It combines observation strength, proximity, recent clustering and historical recurrence in a transparent temporal model. Its central engineering feature is a chronological evaluation that prevents future observations from leaking into earlier decisions.

> **Evidence boundary**  Every committed observation, label and infrastructure site is synthetic. NASA FIRMS data is supported through a local normalization adapter but is excluded from all reported metrics. A satellite thermal anomaly is evidence for review, not a confirmed wildfire.

## Product question

Can temporal context reduce repeated false alarms while preserving review of emerging clustered observations near civil infrastructure?

IGNIS compares an L2-regularized logistic model with a simple confidence-and-proximity rule. The model is implemented using the Python standard library so every operation remains inspectable.

## Capabilities

- Generates a seeded 90-day benchmark with synthetic fire events, recurrent industrial hot spots, distant recurring burns and low-confidence noise.
- Builds clustering and recurrence features from past observations only.
- Uses days 0–53 for training, 54–71 for threshold selection and 72–89 for the final comparison.
- Reports precision, recall, F1, false-positive rate and Brier score.
- Normalizes an authorized local NASA FIRMS CSV export without fetching or uploading data.
- Produces JSON, Markdown and an accessible static dashboard.

It does not confirm incidents, predict spread, dispatch responders, expose protected infrastructure coordinates or make autonomous emergency decisions.

## Reproduce

Python 3.11 or newer is sufficient. No third-party package or network connection is needed.

```bash
cd ignis-fire-risk-monitor
python -m unittest -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000` to inspect the dashboard.

## Measured synthetic result

The held-out partition contains 95 observations. The generated comparison is recorded in [results.md](results.md). The fixture is intentionally learnable and evaluates implementation behavior. It does not estimate sensitivity or false-alarm rates in Colombia or any operational environment.

## Local FIRMS adapter

`firms_adapter.py` accepts a CSV that the user obtained through an authorized NASA FIRMS download route. It validates required columns, coordinates, acquisition time, brightness, fire radiative power and confidence. Categorical confidence remains categorical and is never presented as a fabricated percentage. The adapter performs no network request and does not add external records to the benchmark.

```python
from pathlib import Path
from firms_adapter import load_firms_csv

records = load_firms_csv(Path("authorized_firms_export.csv"))
```

## Architecture

```mermaid
flowchart TD
    A[Seeded observations] --> B[Past-only temporal features]
    B --> C[Chronological train and validation]
    C --> D[Threshold locked]
    D --> E[Held-out test]
    E --> F[Human-review report]
    G[Local FIRMS CSV] --> H[Strict normalization]
```

## Repository map

| Path | Purpose |
|---|---|
| `ignis.py` | Synthetic generator, past-only features, model and evaluation |
| `firms_adapter.py` | Local NASA FIRMS CSV validation and normalization |
| `evaluate.py` | Deterministic reports and dashboard |
| `test_ignis.py` | Leakage, split, model and reproducibility tests |
| `test_firms_adapter.py` | Adapter contract tests |
| `schema/firms-normalized.schema.json` | Normalized record schema |
| `docs/METHODOLOGY.md` | Evaluation and decision-boundary details |
| `sources.json` | Primary-source registry |

## Deployment gap

Operational development would require authorized current data, sensor-specific quality handling, incident verification, weather, fuel and terrain context, calibration across seasons and regions, protected-site governance, uncertainty thresholds, alert ownership and prospective testing with emergency-management experts.

## Primary sources

- [NASA FIRMS service](https://www.earthdata.nasa.gov/data/tools/firms)
- [NASA FIRMS FAQ](https://www.earthdata.nasa.gov/data/tools/firms/faq)
- [NASA FIRMS data download](https://firms.modaps.eosdis.nasa.gov/download/)

## License

This directory follows the license at the repository root.
