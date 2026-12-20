# PARALLAX

PARALLAX is a reproducible calibration-assurance prototype for civil multi-sensor systems. It estimates a two-dimensional rigid transform and a clock bias from an anonymous synthetic calibration beacon, checks declared calibration tolerances and abstains when the motion geometry cannot support a reliable estimate.

> **Evidence boundary**  Every committed trajectory, measurement and fault is synthetic. Reported metrics are regression evidence for this implementation. They are not field-validation, certification or equipment-performance results.

## Problem

Sensor fusion can be unreliable when coordinate frames or timestamps drift. Recent primary research studies targetless radar-camera extrinsic calibration through track association and trajectory alignment. PARALLAX implements a compact, inspectable benchmark around the same general assurance problem without receiving live signals or retaining operational trajectories.

## What it does

- Generates six seeded scenarios covering nominal alignment, rotational drift, translation drift, clock shift, measurement outliers and insufficient geometry.
- Searches a bounded time-bias grid before estimating the rigid transform.
- Uses iterative residual trimming to limit injected outliers.
- Returns `accept`, `review` or `unknown` with machine-readable reasons.
- Compares the estimator with an untrimmed zero-lag fit.
- Produces deterministic JSON, Markdown and an accessible static dashboard.

It does not detect objects, track people, identify operators, receive radio or video signals, or control equipment.

## Reproduce

Python 3.11 or newer is sufficient. The project uses only the standard library.

```bash
cd parallax-sensor-calibration
python -m unittest discover -p 'test_*.py' -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000`. The generated artifacts are `results.json`, `results.md` and `index.html`.

## Measured synthetic result

The committed seed evaluates 84 sessions. The robust estimator reaches 95.2% decision accuracy against 77.4% for the zero-lag baseline. Median errors on identifiable sessions are 0.223 degrees, 0.057 metres and 22.5 milliseconds. These values describe one constructed benchmark and do not estimate field performance.

## Architecture

```mermaid
flowchart TD
    A[Seeded beacon sessions] --> B[Time-bias search]
    B --> C[Robust rigid fit]
    C --> D[Geometry and drift gates]
    D --> E[Accept, review or unknown]
    A --> F[Zero-lag baseline]
    E --> G[Deterministic reports]
    F --> G
```

## Repository map

| Path | Purpose |
|---|---|
| `parallax.py` | Generator, estimator, baseline and metrics |
| `evaluate.py` | Deterministic report generation |
| `test_parallax.py` | Unit and regression tests |
| `fixtures/config.json` | Benchmark contract |
| `schema/session.schema.json` | Synthetic session exchange schema |
| `docs/METHODOLOGY.md` | Estimation and evaluation details |
| `sources.json` | Machine-readable primary-source registry |

## Deployment gap

A field pilot would need equipment-specific clock models, three-dimensional transforms, lens and range calibration, synchronization uncertainty, authenticated provenance, independent ground truth and prospective acceptance thresholds. Review by the sensor manufacturer and the accountable civil operator would remain necessary.

## Primary sources

- [Targetless Radar–Camera Extrinsic Parameter Calibration Using Track-to-Track Association](https://pmc.ncbi.nlm.nih.gov/articles/PMC11820831/)
- [Targetless Radar–Camera Calibration via Trajectory Alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC12737237/)
- [Colombia RAC 100, Enmienda 2](https://aeropuertocali.aerocivil.gov.co/documentos/1633/rac-2025/)

The research papers inform the calibration context. RAC 100 supplies Colombian civil UAS context only. No regulatory compliance claim is made.

## License

This directory follows the license at the repository root.
