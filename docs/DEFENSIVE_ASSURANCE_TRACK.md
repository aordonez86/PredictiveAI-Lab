# Civil defensive assurance track

PARALLAX, ATLAS and CUSTOS are separate research prototypes for evidence quality in civil sensor systems. They share a three-state decision contract and a reproducible evaluation pattern. They are not a deployed integrated platform.

## Portfolio question

The track asks whether sensor evidence is aligned, internally consistent and interpretable enough for accountable human review.

| Assurance layer | Project | Question | Output |
|---|---|---|---|
| Calibration | PARALLAX | Are two sensor frames and clocks consistent with their declaration? | `accept`, `review` or `unknown` with residual evidence |
| PNT integrity | ATLAS | Do constellation fixes agree with each other and an independent motion reference? | `accept`, `review` or `unknown` with integrity reasons |
| Asset condition screening | CUSTOS | Is a modal shift unusual after accounting for temperature, and is the sensor healthy? | `accept`, `review` or `unknown` with model evidence |

## Shared architecture

```mermaid
flowchart TD
    A[Synthetic or authorized local input] --> B[Strict validation]
    B --> C[Interpretable estimator]
    C --> D[Evidence sufficiency gate]
    D --> E[Accept, review or unknown]
    E --> F[Human-reviewed report]
    C --> G[Declared baseline]
    G --> F
```

Each directory owns its generator, schema, source registry, model, comparator, tests and generated artifacts. No project imports another, so a failure cannot silently change another benchmark.

## Evidence policy

- Committed evaluation data are deterministic and synthetic.
- Public data adapters read authorized local exports and remain outside reported benchmark metrics.
- Synthetic identifiers are visibly prefixed or described as fictional.
- Reports state the seed, partition or scenario protocol and model limitations.
- CI regenerates JSON, Markdown and HTML and fails on uncommitted drift.
- Strong metrics are described as fixture-specific regression evidence.

## Human decision boundary

`review` means examine the underlying evidence. It does not confirm a threat, damage or malicious cause. `unknown` is a first-class outcome when geometry, constellation availability or sensor health is insufficient. Accountable civil operators retain calibration acceptance, navigation, inspection and safety decisions.

## Excluded capabilities

The track excludes human identification or tracking, target selection, tactical route planning, signal interference, exploitation, evasion, weapon integration, physical neutralization and autonomous response. It does not include live RF, camera, acoustic, GNSS or structural-sensor reception.

## Reproduction

Run each directory independently with Python 3.11 or newer.

```bash
python -m unittest discover -p 'test_*.py' -v
python evaluate.py
```

The `defensive-assurance.yml` workflow repeats the tests, compiles the source, validates JSON, regenerates reports and checks deterministic artifacts.

## Primary-source map

| Project | Primary context |
|---|---|
| PARALLAX | Peer-reviewed targetless radar-camera calibration research and Colombia RAC 100 civil UAS rules |
| ATLAS | NIST PNT risk profile, IGAC active GNSS network, International GNSS Service and GPS.gov resilience guidance |
| CUSTOS | INVÍAS public bridge inventory and FHWA bridge-monitoring research infrastructure |

Exact titles, URLs, dates and intended use are recorded in each `sources.json`. External data and publications are referenced under their own terms and are not redistributed.

## Validation path

The next evidence level would be a prospective, non-operational pilot with authorized equipment and independent reference measurements. Thresholds would be frozen before evaluation. Results would be stratified by site and operating condition, and an accountable domain professional would review every decision category.
