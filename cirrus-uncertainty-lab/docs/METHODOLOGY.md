# Methodology

CIRRUS separates model fitting, calibration and evaluation by master seed. Logistic fusion is fitted on nominal anonymous scores. Temperature, conformal nonconformity and disagreement thresholds are chosen on a second nominal partition. Five domains remain untouched until final evaluation.

The naive policy averages available modality scores. Calibrated fusion always emits a binary decision. CIRRUS forms a split-conformal label set and routes non-singleton sets, missing modalities and high disagreement to review.

Selective error is calculated only on automated decisions and must be interpreted beside automated coverage. False alerts and misses are normalized by all events so abstention cannot disappear from the denominator. Risk-coverage curves order calibrated predictions by distance from 0.5 and reveal how error changes as automation expands.

The report approximates area under the risk-coverage curve on a 20-point grid. A declared frontier repeats the selective evaluation at conformal alpha values 0.05, 0.10 and 0.20 while keeping the model, temperature and disagreement gate fixed.

The conformal construction targets marginal label coverage under exchangeability. The report therefore distinguishes nominal calibration from shifted-domain stress measurements.

