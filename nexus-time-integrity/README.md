# NEXUS

NEXUS is a reproducible research prototype for detecting time-integrity faults in civil sensor networks. It evaluates a robust affine clock model against a fixed-offset baseline under five seeded synthetic scenarios. The project focuses on event-ordering confidence, transparent alerts and bounded claims.

> **Evidence boundary**  All committed observations, clocks and faults are synthetic. The reported metrics are regression evidence for the implementation. They are not field-validation results and do not identify a physical cause or actor.

## Why time integrity matters

Civil monitoring systems rely on timestamps to correlate events across sensors. NIST guidance for operational technology identifies clock synchronization as important to event correlation and describes multiple time sources as a resilience measure. NEXUS turns that engineering concern into a small, inspectable benchmark.

## What it does

- Generates nominal, gradual-drift, clock-jump, replay and reference-degradation scenarios.
- Uses the median of three synthetic references to limit the effect of one degraded source.
- Fits source time against reference time with a deterministic Theil–Sen estimator.
- Reports drift, jumps, replay or reordering, and reference disagreement separately.
- Compares detection performance with a fixed-offset baseline.
- Produces JSON, Markdown and an accessible static dashboard from the same evaluation.

It does not synchronize deployed equipment, infer intent, locate devices or make autonomous operational decisions.

## Reproduce

Python 3.11 or newer is sufficient. The implementation uses only the standard library.

```bash
cd nexus-time-integrity
python -m unittest -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000`. The generated artifacts are `results.json`, `results.md` and `index.html`.

## Measured synthetic result

The committed seed evaluates 2,600 observations across five scenarios. Read [results.md](results.md) for the measured comparison and per-scenario delays. CI regenerates the files and fails if committed results drift from executable code.

## Architecture

```mermaid
flowchart TD
    A[Seeded scenario generator] --> B[Three synthetic references]
    B --> C[Median consensus]
    C --> D[Robust affine model]
    D --> E[Typed integrity decision]
    E --> F[JSON, Markdown, dashboard]
    A --> G[Fixed-offset baseline]
    G --> F
```

## Repository map

| Path | Purpose |
|---|---|
| `nexus.py` | Generator, robust monitor, baseline and metrics |
| `evaluate.py` | Deterministic report generation |
| `test_nexus.py` | Unit and regression tests |
| `fixtures/config.json` | Committed benchmark contract |
| `schema/observation.schema.json` | Observation exchange schema |
| `docs/METHODOLOGY.md` | Model, evaluation and interpretation details |
| `sources.json` | Machine-readable primary-source registry |

## Limits before deployment

Thresholds require prospective calibration against the clock, network and latency characteristics of the intended civil system. A deployment review would also need authenticated transport, reference-source health checks, holdover behavior, monotonic hardware timestamps and field tests under realistic loss and jitter.

## Primary sources

- [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3)
- [NIST IR 8323 Rev. 1](https://doi.org/10.6028/NIST.IR.8323r1)
- [NIST sensor-network time synchronization research](https://www.nist.gov/news-events/news/2021/12/nist-researchers-collaborate-internationally-time-synchronization-approach)

Source use and dates are recorded in `sources.json`. NIST publications are referenced, not redistributed.

## License

This directory follows the license at the repository root.
