# Civil defensive sensing research track

SPECTRA, AERIS, SONORA, CIRRUS, VIGIA Fusion and PULSEGUARD form a bounded research sequence for civil infrastructure sensing. Each module remains independently reproducible. All committed measurements are synthetic.

```mermaid
flowchart TD
    A[SPECTRA<br/>radar detection] --> B[AERIS<br/>open-set classification]
    C[SONORA<br/>acoustic evidence] --> D[CIRRUS<br/>shift and abstention]
    B --> D
    E[PULSEGUARD<br/>sensor integrity] --> D
    D --> F[VIGIA<br/>human triage]
```

## Decision boundaries

| Project | Question | Output | Explicit exclusion |
| --- | --- | --- | --- |
| SPECTRA | Does a cell exceed a calibrated background threshold? | Anonymous synthetic detection | Identity, intent, location and response |
| AERIS | Does a radar window resemble a known synthetic class or require rejection? | Bird, drone or unknown evidence label | Human records, location, trajectory and intent |
| SONORA | Does an anonymous audio window support an alert under a leakage-safe evaluation? | Acoustic confidence and data-quality audit | Localization, speech, identity and tracking |
| CIRRUS | Do calibrated modalities agree enough for automation? | Clear, alert or human-review state | Target selection and automated response |
| VIGIA | Do independent event scores support clear, review or alert? | Human-supervised triage state | Continuous tracking and automated action |
| PULSEGUARD | Has maintenance telemetry shifted from a robust baseline? | Sensor-health alert | Object processing and signal control |

## Common engineering rules

- Calibration, model fitting and held-out testing use separate deterministic seeds.
- Overlapping or adjacent observations remain in one source-group partition.
- Comparators receive the same held-out observations.
- Machine-readable results include assumptions, counts and uncertainty where applicable.
- Dashboards label synthetic evidence and state the deployment boundary.
- CI regenerates every report and fails when committed evidence is stale.
- The software contains detection, robustness and human-decision support only.

## Public-data gates

AERIS and SONORA include optional adapters for primary public datasets. The archives remain outside Git because of their size and licensing obligations. Downloading a corpus does not create a result. A public-data metric requires checksum or revision verification, acquisition-group separation, a frozen preprocessing pipeline and an untouched test partition.

| Project | Candidate source | Gate before reporting |
| --- | --- | --- |
| AERIS | KTH radar signatures, DOI `10.5281/zenodo.5896641` | Verify MD5, exclude human-labelled records, split by acquisition sequence |
| SONORA | ITU ARIS acoustic drone dataset, DOI `10.5281/zenodo.22682339` | Preserve source intervals, validate disjoint groups, audit privacy and retention |

CIRRUS currently consumes independent synthetic score streams. Connecting AERIS and SONORA requires group-aligned out-of-fold scores so that fusion cannot see evidence derived from its evaluation partition.

The [track integrity gate](../defensive-sensing-validation/) verifies synthetic-evidence labels, partition-seed separation, SONORA source-group separation, bounded decision metrics and the anonymous CIRRUS schema on every relevant push.

## Maturity

These modules are research MVPs. They demonstrate testable signal-processing, classification, calibration, fusion and reliability concepts. They have not been tested with physical sensors or at civil infrastructure sites. A future pilot would require lawful data governance, independent annotation, site-separated testing, shadow-mode operation and accountable human procedures.

