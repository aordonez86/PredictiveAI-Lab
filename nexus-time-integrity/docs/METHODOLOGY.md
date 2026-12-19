# NEXUS methodology

## Decision model

For reference time \(r\) and sensor time \(s\), NEXUS estimates

\[
s = a r + b.
\]

The slope \(a\) is the median of all pairwise slopes in the current window. The intercept \(b\) is the median residual. Estimated drift is \((a-1)10^6\) parts per million. This deterministic Theil–Sen estimator is less sensitive to isolated outliers than ordinary least squares.

The reference time is the median of three independent synthetic observations. Reference spread remains a separate health signal. A degraded first reference therefore raises `reference_disagreement` without forcing a clock-jump attribution when two references remain consistent.

## Scenarios

| Scenario | Injected condition | Expected label |
|---|---|---|
| nominal | Clock noise and fixed base drift | no alert |
| drift | Additional 240 ppm accumulated after the change point | `clock_drift` |
| jump | Persistent 620 ms discontinuity | `clock_jump` |
| replay | Twelve older sequence and clock observations | `replay_or_reorder` |
| reference degradation | One reference shifted by 1.4 seconds | `reference_disagreement` |

All scenarios contain 520 observations. Faults begin after calibration. Seeds are separated by scenario and committed in the generated report.

## Evaluation

Recall and false-positive rate use the injected labels as synthetic ground truth. Detection delay counts samples after the first injected fault. Attribution accuracy measures whether an alert contains the injected fault label. Accepted-time MAE is descriptive and excludes alerted observations.

The fixed-offset baseline uses the first reference and a median calibration offset. Its purpose is to test whether the robust model contributes measurable value under this fixture.

## Safety and interpretation

NEXUS detects timestamp inconsistency. It does not establish whether the cause is equipment failure, network delay, configuration, environmental interference or malicious action. The dashboard preserves that distinction and keeps human review in the decision path.
