# ORBITA methodology

## Scope

ORBITA tests message integrity on synthetic observations. Its frame includes an ephemeral session, sequence, received time, time mark, aircraft position, altitude, speed, heading, emergency status and a research signal-quality field. The envelope deliberately excludes operator and control-station location.

This minimized envelope is a project-specific interface. It is not a reproduction of a broadcast standard and cannot establish legal or technical conformity.

## Integrity pipeline

1. Required fields, types and physical ranges are checked.
2. Signal below the configured floor produces `unknown` and does not update state.
3. Received time is compared with the message time mark.
4. Sequence and time order are checked against the last accepted frame.
5. Haversine displacement, vertical change and reported-speed change are converted to rates.
6. A failing frame produces `review` and is excluded from the future reference state.
7. An accepted frame replaces the single prior frame for that session.
8. Inactive session state expires after 15 seconds in the benchmark clock.

## Synthetic scenarios

| Scenario | Injected condition | Expected state |
|---|---|---|
| normal | Consistent motion and timing | accept |
| missing field | Required speed removed | review |
| stale time | Time mark shifted nine seconds | review |
| replay | Older sequence and time reused | review |
| impossible motion | Large alternating displacement | review |
| altitude rate | Large vertical discontinuity | review |
| low signal | Signal quality below the research floor | unknown |

The schema-only baseline can detect the missing-field scenario. The integrity monitor adds temporal, continuity and uncertainty checks.

## Metrics

Integrity recall excludes low-signal frames because those are evidence-sufficiency cases with the expected state `unknown`. Low-signal handling is reported separately. False-positive rate uses all non-injected integrity frames. The state remaining after the final frame checks TTL eviction in the monotonic synthetic timeline.

## Privacy and safety

The monitor stores one accepted frame per session in memory. Reports contain aggregate counts. The synthetic session identifier is ephemeral by construction. There is no persistent path export, operator-location field, person-level data, identification of an actor or autonomous enforcement recommendation.
