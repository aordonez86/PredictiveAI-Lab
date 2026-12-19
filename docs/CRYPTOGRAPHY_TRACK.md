# Defensive cryptography track

This track studies three different decisions in a civil cryptographic lifecycle. Each project is independently reproducible and uses only synthetic committed evidence.

| Stage | Question | Project | Primary standard basis |
| --- | --- | --- | --- |
| Discover and plan | Which declared cryptographic dependencies should migrate first? | CIPHERMAP | NIST IR 8547, FIPS 203, FIPS 204, CISA migration guidance |
| Preserve evidence | Can a verifier detect a change to an accepted anonymous event history? | VESTA | RFC 9162 tree structure, FIPS 180-4, RFC 8032 |
| Monitor a source | Has a binary entropy-source stream shown an obvious continuous-health failure? | ENTROPY WATCH | NIST SP 800-90B |

```mermaid
flowchart TD
    A["Declared crypto inventory"] --> B["CIPHERMAP migration queue"]
    C["Anonymous event summaries"] --> D["VESTA integrity proofs"]
    E["Binary source samples"] --> F["ENTROPY WATCH health alerts"]
    B --> G["Human risk review"]
    D --> G
    F --> G
```

## Shared engineering rules

- Inputs carry an explicit evidence label.
- Synthetic fixtures are never represented as production measurements.
- Deterministic seeds reproduce every committed experiment.
- Unknown algorithms and unsupported states remain visible.
- Tests cover negative cases such as tampering, duplicate identifiers, invalid samples and malformed inventories.
- Dashboards summarize committed results and do not make autonomous security decisions.
- Human review owns migration, key custody, incident response and deployment approval.

## Security boundary

The projects perform local analysis only. They do not probe networks, intercept communications, recover keys, crack passwords, exploit implementations, interfere with signals, identify people or automate offensive action.

CIPHERMAP accepts a user-created inventory. VESTA proves integrity relative to a trusted checkpoint. ENTROPY WATCH monitors samples already supplied to it. None of the projects certifies a system, device or organization.

## Reproduction

```bash
cd ciphermap-pqc-inventory && python -m unittest -v && python evaluate.py
cd ../vesta-integrity-log && python -m pip install -r requirements.txt && python -m unittest -v && python evaluate.py
cd ../entropy-watch && python -m unittest -v && python evaluate.py
```

The `Defensive cryptography` GitHub Actions workflow repeats these commands and rejects generated-artifact drift.
