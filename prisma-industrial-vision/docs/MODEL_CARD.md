# Model card

Task: binary segmentation of visible stitching abnormalities in the historical research dataset. Compare a local grayscale high-pass residual with a supervised logistic pixel classifier using six local texture/color features. The classifier samples up to 100 pixels per class per image from the training partition only, with seed 123. Standardization and fitting use only training pixels. The sampling shifts class prevalence; predicted scores are uncalibrated.

For each method choose the threshold maximizing pooled validation pixel Dice on a prespecified grid. Freeze before testing. Image-level ranking uses the 99th percentile of the score map; AUROC and average precision are reported without choosing an image decision threshold. Dice is 1 for two empty masks; defect-image mean excludes normal images. Report TP, FP, FN, TN and subgroup support. Results are computed at resized resolution, not original pixels. No model is selected based on test performance.

The benchmark is conditional on historical data and a conservative hash screen; physical independence, actual workshop illumination, calibration and temporal generalization are unknown. The classical residual may respond strongly to ordinary seam texture; the logistic model is pixel-local and may miss global stitching structure. No clinical, defense, or safety-critical applications are intended. No production quality guarantees.

Future work: group-aware external test, lightweight U-Net, normal-only patch kNN, calibration and cost-sensitive review, prospective inspector pilot. No trained artifact is distributed at this stage.
