# Civil defensive sensing research track

SPECTRA, VIGIA Fusion and PULSEGUARD form a bounded research sequence for civil infrastructure sensing. Each module remains independently reproducible and all committed evidence is synthetic.

```mermaid
flowchart LR
    A[SPECTRA<br/>anonymous detections] --> B[VIGIA<br/>uncertainty-aware fusion]
    C[PULSEGUARD<br/>sensor integrity] --> B
    B --> D[Human review]
```

## Decision boundaries

| Project | Question | Output | Explicit exclusion |
| --- | --- | --- | --- |
| SPECTRA | Does a cell exceed a calibrated background threshold? | Anonymous synthetic detection | Identity, intent, location and response |
| VIGIA | Do independent event scores support clear, review or alert? | Human-supervised triage state | Continuous tracking and automated action |
| PULSEGUARD | Has maintenance telemetry shifted from a robust baseline? | Sensor-health alert | Object processing and signal control |

## Common engineering rules

- Calibration, model fitting and held-out testing use separate deterministic seeds.
- Comparators receive the same held-out observations.
- Machine-readable results include assumptions, counts and uncertainty where applicable.
- Dashboards label synthetic evidence and state the deployment boundary.
- CI regenerates every report and fails when committed evidence is stale.
- The software contains detection, robustness and human-decision support only.

## Maturity

These modules are research MVPs. They demonstrate testable signal-processing, calibration, sensor-fusion and reliability concepts. They have not been tested with physical sensors or at civil infrastructure sites. A future pilot would require lawful data governance, independent annotation, site-separated testing, shadow-mode operation and accountable human procedures.
