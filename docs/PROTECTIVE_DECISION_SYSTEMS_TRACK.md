# Protective Decision Systems Track

This track contains three independent civil, preventive research MVPs. Each
module addresses a different point in a protective decision chain while keeping
the final decision with an authorized person.

| Review decision | Project | Committed evidence | External validation boundary |
| --- | --- | --- | --- |
| Does one anonymous image candidate resemble a known airborne class? | LUMOS | Seeded synthetic frames and generated unknown shapes | IEEE Drone-vs-Bird challenge under its data usage agreement |
| Is an exercise alert internally consistent and ready for authorized review? | CAPSAFE | Seeded valid and corrupted CAP exercise messages | OASIS CAP 1.2, FEMA archive, WMO and UNGRD guidance |
| Does a battery telemetry series warrant qualified maintenance review? | THERMIS | Seeded synthetic thermal and electrical series | Sandia safety data and NASA battery-aging datasets |

## Shared evidence contract

1. Every committed benchmark is generated locally from fixed seeds.
2. Calibration and final evaluation use separate identifiers and seeds.
3. External sources are recorded in `sources.json` and are never silently mixed
   with synthetic results.
4. Evaluation scripts regenerate JSON, Markdown, and HTML artifacts.
5. CI verifies tests, compilation, source manifests, and artifact reproducibility.
6. Results describe controlled software behavior and do not claim field performance.
7. Uncertain or anomalous evidence is routed to an authorized human reviewer.

## Architecture

```mermaid
flowchart TD
    A[Declared source or synthetic generator] --> B[Source-specific validation]
    B --> C[Bounded analytical model]
    C --> D[Calibrated or deterministic checks]
    D --> E[Explainable review evidence]
    E --> F[Authorized human decision]
```

## Privacy and protective boundary

LUMOS classifies single anonymous frames and discards image content after the
review signal. It has no identity, trajectory, geolocation, or target interface.
CAPSAFE validates exercise messages and cannot originate or distribute an
alert. THERMIS prioritizes telemetry for maintenance review and cannot control
charging equipment or emergency systems.

The track contains no human tracking, tactical planning, interference,
exploitation, weapon logic, physical neutralization, or automated response.

## Interpreting the metrics

Synthetic labels are known by construction. Perfect detection of a controlled
message mutation therefore demonstrates rule coverage rather than operational
accuracy. Image and battery generators introduce held-out shifts to test model
behavior, although their metrics remain synthetic. A real pilot requires a
frozen data snapshot, licensing review, prospective labels, operator-defined
acceptance criteria, privacy review, and independent false-alarm analysis.

## Version 1.1 reproducible audits

Each project adds a separate seeded evaluation, retaining the v1.0 evidence.
LUMOS audits fixed-output confidence by capture session. THERMIS compares
past-only residual monitoring on paired series. CAPSAFE checks the official
CAP 1.2 XSD and ten controlled exercise mutation families. Hardware or field
validation has not been performed. See each project's README for reproduction
commands, metrics and limitations.
