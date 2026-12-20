# CUSTOS

CUSTOS is a reproducible structural-health screening prototype for civil bridge programs. It models temperature-dependent modal frequencies, learns a baseline from past synthetic vibration windows and separates possible condition change from an obvious sensor dropout.

> **Evidence boundary**  All committed waveforms, asset identifiers and damage labels are synthetic. Public INVÍAS records provide inventory context only. Reported metrics do not confirm damage, estimate safety or support an automated closure decision.

## Problem

Vibration features can move with environmental conditions even when a structure is unchanged. A monitoring workflow that ignores temperature can create false alarms or conceal a gradual shift. CUSTOS compares a per-asset temperature-normalized model with a raw-frequency reference and preserves `unknown` for degraded measurements.

## What it does

- Generates 180 chronological days for four fictional bridge archetypes.
- Extracts three targeted modal peaks, RMS, kurtosis and exact-zero fraction from each window.
- Fits per-asset frequency-versus-temperature models on days 0 through 89.
- Selects a threshold on days 90 through 119.
- Evaluates once on held-out days 120 through 179.
- Returns `accept`, `review` or `unknown`.
- Compares against a robust raw-frequency baseline that omits temperature.
- Validates the shape of a local public INVÍAS inventory export without inferring condition.

It does not monitor a real bridge, diagnose damage, estimate remaining life, rank public assets or automate access restrictions.

## Reproduce

Python 3.11 or newer is sufficient. The implementation uses only the standard library.

```bash
cd custos-structural-health
python -m unittest discover -p 'test_*.py' -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000`. The generated artifacts are `results.json`, `results.md` and `index.html`.

## Measured synthetic result

The committed seed contains 720 windows. On the 240-window held-out partition, environmentally normalized three-state accuracy is 91.3% and raw-frequency accuracy is 60.0%. Review precision is 100.0%, review recall is 79.0% and the explicit sensor-fault state has 100.0% recall. The constructed modal process makes this comparison favorable to environmental normalization. It is not evidence of field generalization.

## Public-data boundary

The INVÍAS public bridge dataset is used as an inventory source candidate. `invias_adapter.py` reads an already downloaded local CSV and validates six inventory fields. It does not treat material codes or inspection dates as damage labels and does not join public records to the synthetic benchmark.

## Architecture

```mermaid
flowchart TD
    A[Seeded vibration windows] --> B[Modal and health features]
    B --> C[Temperature normalization]
    C --> D[Chronological threshold]
    D --> E[Accept, review or unknown]
    B --> F[Raw-frequency baseline]
    E --> G[Deterministic reports]
    F --> G
```

## Repository map

| Path | Purpose |
|---|---|
| `custos.py` | Generator, feature extraction, models and metrics |
| `invias_adapter.py` | Strict local bridge-inventory normalization |
| `evaluate.py` | Deterministic report generation |
| `test_custos.py` | Model and regression tests |
| `test_invias_adapter.py` | Public-data boundary tests |
| `fixtures/config.json` | Benchmark and split contract |
| `schema/window.schema.json` | Synthetic vibration-window schema |
| `docs/METHODOLOGY.md` | Signal model, splits and interpretation |
| `sources.json` | Machine-readable primary-source registry |

## Deployment gap

A prospective pilot would require engineering ownership, site-specific sensors, calibrated acquisition, synchronized temperature and traffic covariates, a documented baseline period, sensor-maintenance procedures, inspection-confirmed outcomes and an escalation policy. Structural engineers would determine whether any finding requires inspection or action.

## Primary sources

- [INVÍAS public bridge inventory](https://www.datos.gov.co/Transporte/Puentes/nsdj-ep2p)
- [FHWA Long-Term Bridge Performance InfoBridge](https://infobridge.fhwa.dot.gov/)
- [FHWA wireless structural-health monitoring research](https://www.fhwa.dot.gov/publications/research/ear/17043/index.cfm)

## License

This directory follows the license at the repository root. Public data retain their source terms and are not redistributed here.
