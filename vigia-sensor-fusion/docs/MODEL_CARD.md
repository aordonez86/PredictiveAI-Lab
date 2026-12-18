# VIGIA model card

## Intended use

VIGIA is an educational and research prototype for comparing event-level sensor-fusion policies. Its intended users are data scientists, reliability engineers and civil-infrastructure analysts studying calibration, missing data and human review.

## Input contract

The public schema accepts an event identifier, observation timestamp and one or more sensor records containing sensor kind, score and quality. It deliberately excludes coordinates, raw media, identities and trajectories. The synthetic benchmark uses the same three sensor kinds for every policy.

## Output

The model emits a probability and applies a two-threshold policy. The middle band is an abstention that requires human review. The output describes evidentiary confidence in a synthetic event label. It does not describe intent or authorize action.

## Training and evaluation

All observations are synthetic. Training, threshold calibration and testing use separate fixed seeds. Results include raw counts, rates per 1,000 events, Wilson intervals, Brier score and expected calibration error. Baselines and fusion are evaluated on identical test events.

## Known risks

- Synthetic calibration can be overconfident on real signals.
- Missingness may carry different meaning in a deployed system.
- Rare conditions can be poorly represented by aggregate metrics.
- Review workload and error costs must be set by accountable civil operators.
- Multiple sensors can share a common failure and create correlated errors.

## Required validation before a pilot

1. Establish lawful data governance and a site-specific risk assessment.
2. Freeze an event definition and independent annotation protocol.
3. Use temporal and site-separated evaluation.
4. Report per-condition performance, calibration and review workload.
5. Run in shadow mode with no automated operational consequence.
6. Define an incident process for erroneous alerts and model rollback.
