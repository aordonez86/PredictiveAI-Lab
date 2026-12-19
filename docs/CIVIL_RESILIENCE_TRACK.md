# Civil resilience and integrity track

NEXUS, ORBITA and IGNIS examine three points where civil decision systems can fail before a human sees the evidence. NEXUS checks whether sensor time remains coherent. ORBITA checks whether a minimized aerial-awareness message is structurally and temporally credible. IGNIS checks whether temporal context can help prioritize satellite active-fire observations.

Every committed benchmark is synthetic. The projects demonstrate software contracts, evaluation design and decision boundaries. They do not establish deployment readiness.

## Shared architecture

```mermaid
flowchart TD
    A[Declared evidence source] --> B[Schema and provenance gate]
    B --> C[Project-specific integrity model]
    C --> D[Accept, review or unknown]
    D --> E[Aggregate auditable report]
    E --> F[Accountable human decision]
```

## Project boundaries

| Project | Civil decision | Main method | Committed evidence | Deliberate exclusion |
|---|---|---|---|---|
| NEXUS | Decide whether timestamps are coherent enough for event correlation | Median reference consensus and robust affine clock fitting | Seeded synthetic clocks | Physical-cause or actor attribution |
| ORBITA | Decide whether a minimized Remote ID-like frame needs review | Schema, timing and motion consistency with TTL state | Seeded synthetic frames | Live reception, operator location and persistent trajectories |
| IGNIS | Prioritize active-fire observations for verification | Past-only temporal features and chronological logistic evaluation | Seeded synthetic observations and fictional sites | Incident confirmation and autonomous response |

## Evidence contract

1. Every generated row carries an explicit synthetic label.
2. Metrics are generated from executable code and committed with the corresponding seed.
3. CI reruns tests and evaluation, then checks that reports do not change.
4. External data adapters remain separate from synthetic benchmark metrics.
5. Unknown or insufficient evidence remains visible instead of being converted to a safe label.
6. Results support human review and carry no autonomous operational authority.

## Evaluation design

NEXUS compares a robust clock model with a fixed-offset baseline across known injected faults. ORBITA compares stateful integrity checks with schema validation alone and audits its short retention contract. IGNIS uses chronological train, validation and test periods. Its temporal features can use only observations available before each decision.

The baselines are deliberately simple and interpretable. Improvement over them establishes value within each fixture. It does not establish superiority over an operational platform or performance on field data.

## Data and privacy

NEXUS stores synthetic clock history in process memory. ORBITA stores one latest accepted frame per ephemeral session and expires inactive state after 15 seconds in benchmark time. IGNIS commits fictional coordinates and aggregate metrics. Its NASA FIRMS adapter reads only a local file supplied through an authorized route and performs no network fetch.

No project contains private data, secret keys, radio captures, protected infrastructure locations, person-level tracking, target selection, interference, exploitation, attack planning or neutralization procedures.

## Primary references

- [NIST SP 800-82 Rev. 3](https://doi.org/10.6028/NIST.SP.800-82r3)
- [NIST IR 8323 Rev. 1](https://doi.org/10.6028/NIST.IR.8323r1)
- [FAA Remote Identification of Drones](https://www.faa.gov/uas/getting_started/remote_id)
- [Aerocivil RAC 100 publication index](https://aeropuertocali.aerocivil.gov.co/documentos/1633/rac-2025/)
- [NASA FIRMS](https://www.earthdata.nasa.gov/data/tools/firms)

Each project records its narrower source use in `sources.json`.
