# IGNIS methodology

## Evidence layers

The committed evaluation uses generated observations and fictional infrastructure sites. `firms_adapter.py` is a separate normalization boundary for a local, authorized NASA export. External observations have no labels in this project and do not contribute to reported model results. Categorical source confidence remains categorical because converting it to a percentage would add an unsupported interpretation.

NASA FIRMS distributes satellite active-fire and thermal-anomaly products. Such observations require contextual and incident-level verification. IGNIS therefore uses the term `review label` rather than `wildfire truth`.

## Features

| Feature | Definition | Time boundary |
|---|---|---|
| confidence | normalized observation confidence | current observation |
| brightness | normalized brightness temperature | current observation |
| log FRP | log-transformed fire radiative power | current observation |
| infrastructure proximity | exponential decay from the nearest fictional site | static fictional sites |
| recent cluster density | prior observations within four kilometres and two days | past only |
| historical recurrence | prior observations within 1.5 kilometres between three and 30 days | past only |

The test `test_temporal_features_do_not_use_future_observations` recomputes a historical cutoff and requires its features to equal the corresponding prefix of the full timeline.

## Model protocol

The scaler fits on training rows only. A logistic model is optimized by batch gradient descent with L2 regularization. The threshold maximizing validation F1, with precision as the tie breaker, is locked before the held-out test is scored.

The baseline marks an observation for review when confidence is at least 70 percent and distance to the nearest fictional site is at most 12 kilometres. Its binary decision is also used as a probability for the Brier comparison, which should be interpreted cautiously.

## Synthetic process

The generator creates six four-day review events across the 90-day period. It also creates two frequently observed industrial hot spots near fictional sites, a recurring distant burn and dispersed low-confidence noise. This constructed separation is why the benchmark can yield strong metrics.

## Interpretation

Coefficient signs describe conditional associations in this synthetic sample. Correlated features can produce counterintuitive signs and do not establish causal importance. Metrics from one seeded fixture provide regression evidence that the pipeline works as specified. They do not provide operational generalization evidence.

## Human decision boundary

An IGNIS score can only prioritize review. Verification should consult the original observation, age, sensor product, weather, land cover, known industrial sources and authoritative incident information. Any protective action remains with an accountable human organization.
