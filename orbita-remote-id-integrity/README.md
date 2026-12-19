# ORBITA

ORBITA is a privacy-bounded research prototype for validating the integrity of minimized, synthetic Remote ID-like messages. It demonstrates how a civil airspace-awareness service can distinguish valid, questionable and indeterminate observations while retaining only one recent frame per ephemeral session.

> **Evidence boundary**  The committed benchmark is entirely synthetic. ORBITA is not a radio receiver, operational airspace service or regulatory conformance tool. It does not collect operator locations or build persistent trajectories.

## Product question

Can an integrity layer reject structurally invalid, stale, replayed and physically inconsistent messages while treating weak observations as unknown instead of safe?

ORBITA addresses this narrow question with deterministic fixtures, explicit rules and a schema-only baseline. The FAA material supplies message-element context. Colombia's RAC 100 supplies local UAS operating context. The project does not claim that the two regulatory frameworks are equivalent.

## Capabilities

- Validates a documented, minimized message schema.
- Detects stale time marks, replay or reordering, implausible horizontal motion, vertical rates and acceleration.
- Returns `unknown` when signal quality falls below the research threshold.
- Keeps one latest accepted frame per ephemeral session in memory for 15 seconds.
- Prevents rejected frames from contaminating the next comparison.
- Measures the integrity layer against schema validation alone.
- Generates JSON, Markdown and an accessible static dashboard.

## Reproduce

Python 3.11 or newer is sufficient. No third-party package or network call is required.

```bash
cd orbita-remote-id-integrity
python -m unittest -v
python evaluate.py
python -m http.server 8000
```

Open `http://localhost:8000` to inspect the report.

## Measured synthetic result

The committed fixture contains 2,128 frames in 56 ephemeral sessions. Read [results.md](results.md) for the generated comparison. The deliberately separable fixture tests code behavior. Perfect scores on it do not estimate field performance.

## Decision states

| State | Meaning | Human action |
|---|---|---|
| `accept` | Message passes the configured checks | May contribute to civil awareness with source caveats |
| `review` | One or more integrity checks fail | Inspect evidence and avoid automated conclusions |
| `unknown` | Observation quality is insufficient | Preserve uncertainty and seek another source |

## Architecture

```mermaid
flowchart TD
    A[Synthetic minimized frame] --> B[Schema and range checks]
    B --> C[Signal sufficiency]
    C --> D[Temporal and motion consistency]
    D --> E[Accept, review, unknown]
    E --> F[One-frame TTL state]
    E --> G[Auditable report]
```

## Repository map

| Path | Purpose |
|---|---|
| `orbita.py` | Generator, validation, monitor, TTL state and evaluation |
| `evaluate.py` | Deterministic reports and dashboard |
| `test_orbita.py` | Unit, privacy and regression tests |
| `schema/frame.schema.json` | Minimized synthetic exchange contract |
| `fixtures/config.json` | Benchmark configuration |
| `docs/METHODOLOGY.md` | Scenarios, metrics and privacy design |
| `sources.json` | Primary-source registry |

## Deployment gap

An authorized civil deployment would require jurisdiction-specific legal review, validated receivers, authenticated ingestion, calibrated aircraft-class constraints, controlled retention, access logging, abuse controls and tests using permitted field data. ORBITA supplies none of those operational assurances.

## Primary sources

- [FAA Remote Identification of Drones](https://www.faa.gov/uas/getting_started/remote_id)
- [FAA Remote ID message elements](https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap11_section_4.html)
- [Aerocivil RAC 100 publication index](https://aeropuertocali.aerocivil.gov.co/documentos/1633/rac-2025/)

## License

This directory follows the license at the repository root.
