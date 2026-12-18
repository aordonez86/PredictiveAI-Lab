# VIGIA Fusion

VIGIA is a human-supervised fusion benchmark for anonymous synthetic event scores from radar, acoustic and optical channels. It evaluates whether calibrated fusion can reduce automated false alerts and misses while explicitly routing uncertain cases to review.

**Status:** research MVP 1.0 with synthetic evidence only.

## Product decision

The system accepts reduced event-level scores. It does not ingest raw imagery, audio, coordinates, identities or trajectories. Its output is one of three states:

- `clear` when the calibrated probability is at or below the lower threshold
- `review` when evidence is ambiguous
- `alert` when the calibrated probability reaches the upper threshold

An alert is evidence for a trained human to investigate. It is not a determination of intent and does not trigger an automated response.

## Evaluation design

| Split | Seed | Synthetic events | Purpose |
| --- | ---: | ---: | --- |
| Training | 8701 | 4,000 | Fit logistic fusion weights |
| Calibration | 8702 | 2,000 | Select review thresholds |
| Test | 8703 | 5,000 | Frozen paired comparison |

The generator includes correlated sensor noise, missing observations, rain and low-light conditions. Every compared policy receives the same held-out events.

The committed benchmark compares a radar-only rule, majority vote and calibrated fusion. On these synthetic events, calibrated fusion recorded 1 automated false alert and 2 automated misses per 1,000 events while routing approximately 1.7% of events to review. See [results.json](results.json) for counts, Wilson intervals, calibration metrics and assumptions. These figures do not estimate performance at a physical site.

## Model

The fusion model is deterministic L2-regularized logistic regression implemented with the Python standard library. Features are the three score logits plus three missing-sensor indicators. Feature standardization and model fitting use only the training split.

Threshold selection minimizes the declared calibration cost

\[
5N_{miss}+N_{false}+0.2N_{review}
\]

subject to a maximum synthetic review rate of 20%. The cost is an experimental assumption exposed in `results.json`, not a universal operational policy.

## Architecture

```mermaid
flowchart TD
    A[Anonymous sensor scores] --> B[Schema and range validation]
    B --> C[Missingness-aware features]
    C --> D[Calibrated logistic fusion]
    D --> E{Decision band}
    E --> F[Clear]
    E --> G[Human review]
    E --> H[Alert for investigation]
```

## Run locally

VIGIA requires Python 3.11 or newer and has no third-party runtime dependency.

```bash
cd vigia-sensor-fusion
python -m unittest -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000` to inspect the static dashboard.

## Project layout

```text
vigia-sensor-fusion/
├── vigia.py                   generator, model and evaluation functions
├── evaluate.py                frozen experiment and report generator
├── test_vigia.py              unit and integration tests
├── schema/event.schema.json   minimal anonymous interchange contract
├── docs/MODEL_CARD.md         intended use and risk documentation
├── results.json               machine-readable synthetic results
├── results.md                 concise result table
└── index.html                 accessible static dashboard
```

## Sources and provenance

No external dataset, proprietary sensor output or personal information is included.

- FAA, *UAS Detection, Mitigation, and Response on Airports*, documents multiple detection modalities and the limits of inferring intent from detection. https://www.faa.gov/airports/new_entrants/uas_detection_mitigation_response
- FAA, *Frequently Asked Questions Concerning UAS Detection Systems*, discusses alert credibility, independent confirmation and coordinated response protocols. https://www.faa.gov/sites/faa.gov/files/airports/airport_safety/Attachment-2-FAQS-UAS-Detection-Systems.pdf
- FAA UAS Detection and Mitigation Systems Aviation Rulemaking Committee, 2024 final report, identifies risks from erroneous data and repeated false alarms. https://www.faa.gov/regulations_policies/rulemaking/committees/documents/media/UAS-Detection-Mitigation-Systems-ARC_Final-Report_02052024.pdf

The implementation uses only the Python standard library. The JSON Schema vocabulary is referenced as a format and is not redistributed. Referenced material retains its publisher's terms. This repository currently provides no root software license.

## Limitations

- Sensor scores and environmental conditions are generated from declared distributions rather than measured devices.
- The event prevalence, cost weights and review capacity are assumptions.
- Calibration can fail under domain shift, correlated failures or adversarial inputs not represented by the generator.
- A human review is left unresolved in the benchmark. Reported automated misses and false alerts exclude reviewer outcomes.
- The system has not been evaluated prospectively, at an airport, or on Colombian infrastructure.

## Responsible-use boundary

VIGIA supports civil alert triage, uncertainty communication and false-alarm reduction. It contains no human identification, continuous individual tracking, intent prediction, interference, targeting, weaponization or automated neutralization logic.
