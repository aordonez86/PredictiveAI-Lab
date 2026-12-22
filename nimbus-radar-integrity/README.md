# NIMBUS Radar Integrity

NIMBUS is a civil weather-radar data-quality research MVP. It screens a radar
volume for missing sectors, radial artifacts, calibration shifts, compact
low-correlation clutter, attenuation-like shadows and correlation-coefficient
dropout. Its output is evidence for a human reviewer. It does not infer a
weather emergency or issue a public warning.

## Evidence boundary

The committed benchmark is fully synthetic and reproducible. Clean volumes use
smooth precipitation-like fields. Six controlled degradations are injected with
known labels and varying severity. Train, calibration and test use separate seeds and index ranges.
The held-out partition also changes background variability.

IDEAM published an open archive of raw dual-polarization radar volumes in 2026.
The official guide describes four Colombian radars, five-minute scans and raw
IRIS files containing reflectivity, radial velocity and polarimetric variables.
NIMBUS records that source as a future local-validation boundary. No downloaded
IDEAM volume or claimed field result is committed here.

## Method

1. Extract eight interpretable integrity features from reflectivity and RHOHV.
2. Fit robust medians and median absolute deviations using clean training data.
3. Select an alert threshold on a separate calibration partition with an
   explicit false-positive constraint.
4. Evaluate once on shifted held-out volumes.
5. Report average precision, precision, recall, F1, false-positive rate, Brier
   score and recall for every injected degradation.

## Reproduce

Requires Python 3.11 or newer and no third-party packages.

```bash
python -m unittest discover -s tests -v
python evaluate.py
python -m json.tool results.json >/dev/null
```

Open `index.html` for the generated accessible dashboard. `evaluate.py` must
reproduce the committed JSON, Markdown and HTML files byte for byte.

## Architecture

```mermaid
flowchart TD
    A[Seeded radar volumes] --> B[Integrity features]
    B --> C[Robust clean-reference model]
    C --> D[Calibrated threshold]
    D --> E[Held-out quality evidence]
    E --> F[Human review]
```

## Repository contents

- `nimbus.py` contains generation, feature extraction, robust modeling and metrics.
- `evaluate.py` reproduces the benchmark and dashboard.
- `tests/` covers deterministic generation, leakage boundaries and metric ranges.
- `sources.json` lists primary source metadata and intended use.

## Limitations

- Injected degradations are simplified controlled tests.
- Real radar artifacts can overlap and vary by hardware, scan strategy and terrain.
- Prospective field evaluation requires an approved decoder, source-specific
  quality controls and review by radar meteorology specialists.
- Scores describe data integrity, not hazard severity or public safety status.

## Sources and licensing

Source links and intended uses are recorded in `sources.json`. IDEAM describes
its radar archive through the Colombian open-data program. NOAA NEXRAD metadata
provides an international comparison boundary. This repository redistributes
only code and generated synthetic evidence.

