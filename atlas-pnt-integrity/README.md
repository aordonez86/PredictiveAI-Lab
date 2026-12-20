# ATLAS

ATLAS is a reproducible position, navigation and timing integrity prototype for civil infrastructure. It compares independent constellation fixes, propagates a separate inertial reference and returns `accept`, `review` or `unknown` when evidence is insufficient.

> **Evidence boundary**  All committed positions, motion and fault labels are synthetic. The project is a software assurance benchmark. It is not a receiver, navigation solution, certified RAIM implementation or safety-of-life system.

## Problem

Civil services can depend on PNT without making integrity visible to downstream operators. NIST's Foundational PNT Profile frames detection, response and recovery from PNT disruption as risk-management concerns. ATLAS converts that concern into a small deterministic benchmark with explicit abstention and a local RINEX quality-control boundary.

## What it does

- Generates six seeded scenarios covering nominal operation, one-constellation bias, common step, gradual common drift, limited availability and a multipath-like burst.
- Uses coordinate-wise median consensus across three synthetic constellations.
- Cross-checks consensus against independent inertial increments.
- Accumulates persistent innovation with a one-sided CUSUM.
- Returns `unknown` when fewer than two constellation fixes are available.
- Compares the monitor with a single-GPS reference.
- Summarizes local RINEX 3 observation files without deriving a navigation solution.

It does not fetch live data, geolocate devices, guide vehicles, control equipment or attribute the cause of an inconsistency.

## Reproduce

Python 3.11 or newer is sufficient. The implementation uses only the standard library.

```bash
cd atlas-pnt-integrity
python -m unittest discover -p 'test_*.py' -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000`. The generated artifacts are `results.json`, `results.md` and `index.html`.

## Measured synthetic result

The committed seed evaluates 3,120 samples across six constructed scenarios. Three-state decision accuracy is 98.1% for the integrity monitor and 87.9% for the single-GPS baseline. Gradual common drift is the limiting scenario, with 78.9% review recall and a 59-sample detection delay. These are fixture-specific results and do not estimate receiver performance.

## Public-data boundary

`rinex_adapter.py` accepts an already downloaded local RINEX 3 observation file. It validates the observation-file type, header termination, interval and epoch satellite counts. The adapter does not download data and does not compute coordinates. IGAC's active GNSS network and the International GNSS Service are documented as possible authorized sources for future validation.

## Architecture

```mermaid
flowchart TD
    A[Seeded constellation fixes] --> B[Median consensus]
    C[Independent inertial increments] --> D[Innovation and CUSUM]
    B --> D
    D --> E[Accept, review or unknown]
    A --> F[Single-GPS baseline]
    E --> G[Deterministic reports]
    F --> G
```

## Repository map

| Path | Purpose |
|---|---|
| `atlas.py` | Generator, integrity monitor, baseline and metrics |
| `rinex_adapter.py` | Strict local RINEX metadata and availability checks |
| `evaluate.py` | Deterministic report generation |
| `test_atlas.py` | Monitor and regression tests |
| `test_rinex_adapter.py` | Adapter boundary tests |
| `fixtures/config.json` | Benchmark contract |
| `schema/observation.schema.json` | Synthetic observation schema |
| `docs/METHODOLOGY.md` | Decision logic and evaluation protocol |
| `sources.json` | Machine-readable primary-source registry |

## Deployment gap

A real evaluation would require pseudorange and carrier-phase quality models, receiver clock states, satellite geometry, authenticated input provenance, realistic inertial error, holdover behavior, site-specific interference baselines and comparison with a traceable reference. Certification and accountable human procedures would remain outside this prototype.

## Primary sources

- [NIST IR 8323 Rev. 1, Foundational PNT Profile](https://doi.org/10.6028/NIST.IR.8323r1)
- [IGAC Red Activa GNSS](https://redgeodesica.igac.gov.co/documentacion/componentes-de-la-rgn/01_red_activa_gnss.html)
- [International GNSS Service data access](https://igs.org/data-access/)
- [GPS.gov PNT resilience](https://www.gps.gov/resilience-through-responsible-use-pnt)

## License

This directory follows the license at the repository root. External RINEX files retain their source terms and are not redistributed here.
