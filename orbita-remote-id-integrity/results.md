# ORBITA synthetic benchmark

> Evidence label: **synthetic**. This minimized research envelope is not a regulatory conformance test.

2128 frames · 56 ephemeral sessions

| Scenario | Frames | Injected faults | Review | Unknown | Integrity recall |
|---|---:|---:|---:|---:|---:|
| altitude_rate | 304 | 64 | 64 | 0 | 100.0% |
| impossible_motion | 304 | 64 | 64 | 0 | 100.0% |
| low_signal | 304 | 64 | 0 | 64 | 100.0% |
| missing_field | 304 | 64 | 64 | 0 | 100.0% |
| normal | 304 | 0 | 0 | 0 | 100.0% |
| replay | 304 | 64 | 64 | 0 | 100.0% |
| stale_time | 304 | 64 | 64 | 0 | 100.0% |

## Aggregate results

- Integrity monitor recall: 100.0%
- Schema-only baseline recall: 20.0%
- Integrity monitor false-positive rate: 0.0%
- Low-signal unknown-state rate: 100.0%
- Retained sessions after final frame: 1

## Privacy contract

- Retention: one latest frame per ephemeral synthetic session
- In-memory TTL: 15 seconds
- Persistent trajectory: false
- Control-station location collected: false

## Interpretation boundary

- The message contract is a minimized research envelope and is not a legal conformance test.
- All identifiers, positions and faults are synthetic.
- Thresholds illustrate integrity checks and require aircraft-specific validation.
- The project does not receive radio signals, locate operators or retain trajectories.
