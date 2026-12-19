# CIRRUS model card

## Intended use

CIRRUS is a research benchmark for combining anonymous radar and acoustic confidence scores in civil protective sensing. Its selective policy can return `review` when the conformal set is ambiguous, a score is missing or modality disagreement exceeds a threshold calibrated on nominal data.

## Evaluation data

Every committed event is synthetic. Independent seeds generate nominal training, nominal calibration and five held-out test domains. Stress domains alter radar clutter, acoustic noise, missingness and correlated score shift. They are controlled tests rather than models of a named place, sensor or threat.

## Model

An L2-regularized logistic model uses modality logits, missing indicators and score disagreement. Temperature scaling is fitted on calibration events. Split-conformal nonconformity uses the same calibration partition with a declared alpha of 0.10. A disagreement guard uses the nominal 95th percentile.

## Measures

The report includes automated coverage, selective error, false alerts and misses per 1,000 events, review rate, calibration error, conformal label coverage and risk-coverage curves. Worst-domain summaries prevent the nominal domain from hiding stress failures.

## Guarantees and limitations

The finite-sample conformal statement depends on exchangeability. CIRRUS calibrates on nominal synthetic events, so shifted-domain coverage is an observed diagnostic with no formal coverage guarantee. The score streams have not been connected to AERIS, SONORA or physical sensors in the committed experiment.

## Prohibited use

The project must not be extended to identity inference, person tracking, intent inference, target selection, tactical planning, signal interference, evasion, weapon control, neutralization or autonomous response.

