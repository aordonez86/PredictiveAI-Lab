# ATLAS methodology

## Evidence contract

The committed benchmark is a local Cartesian simulation. Each sample includes zero to three synthetic constellation fixes and one independent synthetic inertial displacement. No latitude, longitude, real station identifier or operational route is stored.

## Integrity monitor

The coordinate-wise median of available constellation fixes forms a robust consensus. Maximum distance from that consensus measures constellation spread. Spread over 24 metres produces `review` with `constellation_disagreement`.

The independent inertial state advances from the last accepted initialization. Euclidean distance between the consensus and predicted inertial state is the innovation. The monitor uses two gates.

| Check | Threshold |
|---|---:|
| Immediate innovation | over 18 metres |
| Persistent normalized innovation | CUSUM over 10.0 |
| Minimum constellation count | two |

The CUSUM allowance is 1.8 normalized units per sample. It is not accumulated when constellation spread already indicates disagreement. Evidence from fewer than two constellations produces `unknown`.

## Scenarios

| Scenario | Injected condition | Expected state |
|---|---|---|
| nominal | Independent observation noise | `accept` |
| single constellation bias | Persistent offset in GPS only | `review` |
| common step | Shared 72 by 48 metre displacement | `review` |
| gradual common drift | Growing shared offset | `review` after injection |
| limited constellation | GPS-only interval | `unknown` |
| multipath burst | Temporary Galileo-only offset | `review` |

Each scenario contains 520 samples. Faults begin at sample 240. The gradual-drift label starts at injection, so its reported delay and early misses make the sensitivity trade-off visible.

## Comparator

The baseline trusts GPS and checks its displacement against the same inertial prediction with a 25-metre threshold. It has no constellation agreement gate and no explicit availability rule for the presence of only one constellation.

## Metrics

Accuracy compares all three decisions. Review precision and recall use `review` as the positive class. Unknown recall measures only the limited-evidence interval. Detection delay counts samples from the first injected review label to the first review decision.

Long nominal periods influence aggregate accuracy. Per-scenario results and class-specific recall therefore remain part of every report.

## RINEX adapter

The adapter reads RINEX version, file type, marker label, nominal interval, epoch count and maximum listed satellites from a local observation file. It rejects versions below 3, non-observation files, malformed epoch lines and missing header termination. It intentionally performs no position solution.

## Interpretation

ATLAS identifies inconsistency under a simplified model. It cannot determine whether the cause is obstruction, receiver failure, environmental effects, configuration, interference or manipulation. The output is suitable only for human-reviewed research workflows until prospectively validated.
