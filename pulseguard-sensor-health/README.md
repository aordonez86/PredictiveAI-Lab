# PULSEGUARD

PULSEGUARD is a reproducible sensor-health benchmark for detecting calibration drift, noise-floor changes, packet loss and clock offsets before degraded telemetry creates unreliable alerts.

**Status:** research MVP 1.0 with synthetic evidence only.

## Why sensor health matters

A detection pipeline can continue producing plausible output after its inputs have degraded. PULSEGUARD treats sensor integrity as a separate decision problem. It monitors maintenance-oriented telemetry and reports a change for human investigation without processing object observations.

## Frozen benchmark

- 50 independently seeded healthy streams calibrate detector thresholds.
- Five degradation families form the held-out test set.
- 30 streams per family produce 150 paired test streams.
- Synthetic degradation severity is sampled uniformly from 0.05 to 1.00.
- Each stream has 120 baseline samples and a known change point at sample 300.
- Calibration and test use separate master seeds `8801` and `8802`.

The benchmark compares EWMA, two-sided CUSUM, a robust rolling-median detector and a two-of-three ensemble. The frozen results show detection rates between approximately 95% and 97%, with different delay and false-crossing trade-offs. The exact counts and 95% Wilson intervals are in [results.json](results.json). These results describe the synthetic generator only.

## Architecture

```mermaid
flowchart TD
    A[Synthetic health telemetry] --> B[Robust baseline median and MAD]
    B --> C[EWMA]
    B --> D[CUSUM]
    B --> E[Rolling median shift]
    C --> F[Two-of-three quality gate]
    D --> F
    E --> F
    F --> G[Maintenance alert for human review]
```

## Metrics

- Stream-level detection rate and 95% Wilson interval
- Median samples from the known change point to first detection
- Threshold-crossing false alerts per 1,000 pre-change samples
- Detection rate by degradation family

All methods receive the same held-out streams. Detector thresholds are calibrated only on separate healthy streams.

## Run locally

PULSEGUARD requires Python 3.11 or newer and has no third-party runtime dependency.

```bash
cd pulseguard-sensor-health
python -m unittest -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000` to inspect the static dashboard.

## Project layout

```text
pulseguard-sensor-health/
├── pulseguard.py          telemetry, detectors and evaluation functions
├── evaluate.py            frozen experiment and report generator
├── test_pulseguard.py     unit and integration tests
├── docs/METHODOLOGY.md    assumptions and metric definitions
├── results.json           machine-readable synthetic results
├── results.md             concise result table
└── index.html             accessible static dashboard
```

## Sources and provenance

No external telemetry is redistributed.

- NIST, Muth, *Determination of Cross-Polarization Parameters in the Presence of Drift in Radar Cross Section Measurements*, explains how amplitude drift can degrade calibration accuracy. https://www.nist.gov/publications/determination-cross-polarization-parameters-presence-drift-radar-cross-section
- NIST, Muth, *Nonlinear Calibration of Polarimetric Radar Cross Section Measurement Systems*, discusses calibration parameters and system drift. https://www.nist.gov/publications/nonlinear-calibration-polarimetric-radar-cross-section-measurement-systems
- NIST/SEMATECH e-Handbook, *CUSUM Control Charts*, provides the statistical process-control foundation for cumulative-sum monitoring. https://www.itl.nist.gov/div898/handbook/pmc/section3/pmc323.htm

The implementation uses only the Python standard library. Referenced publications retain their respective terms. This repository currently provides no root software license.

## Limitations

- Degradation shapes, change points and severity ranges are synthetic assumptions.
- The benchmark does not model every hardware failure, environmental dependency or maintenance action.
- Samples are treated as equally spaced and aligned.
- A threshold calibrated on this generator is invalid for physical equipment until recalibrated and prospectively evaluated.
- The Wilson interval captures sampling uncertainty in the synthetic stream detection proportion, not model uncertainty about real deployment.

## Responsible-use boundary

PULSEGUARD is limited to preventive maintenance, integrity monitoring and human-reviewed alerts. It does not process targets, infer intent, interfere with signals or control any physical response.
