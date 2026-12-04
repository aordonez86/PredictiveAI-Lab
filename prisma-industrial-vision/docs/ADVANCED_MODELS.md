# Versions 2–4: spatial models, robustness and review economics

## Version 2

A compact randomly initialized U-Net with 8/16/24 channels, two downsampling stages, skip connections and dropout in the bottleneck. The architecture follows the encoder–decoder concept of Ronneberger et al. (2015), https://arxiv.org/abs/1505.04597. No pretrained weights or external model artifacts. Train three epochs on 5,644 audited images, resolution 112, Adam 0.002, batch 32, weighted BCE (positive weight 8) + soft Dice, seed 123. Best validation loss determines checkpoint; the 1,800 original validation images are split by seed into 900 validation and 900 calibration records. Threshold is selected on validation pixel Dice over a fixed 0.05–0.95 grid.

Normal-only patch kNN comparator: 8-by-8 nonoverlapping patches, channel means and standard deviations, 4,000 seeded nominal patches, standardization and Euclidean nearest-neighbor distance. Map d/(1+d) is bounded but not a probability. This is a handcrafted patch comparator, not the official PatchCore method (Roth et al. 2022, https://openaccess.thecvf.com/content/CVPR2022/html/Roth_Towards_Total_Recall_in_Industrial_Anomaly_Detection_CVPR_2022_paper.html). Compare with v1 on the same 1,768 test records; this is a benchmark reused across development phases, not a fresh external evaluation.

## Version 3

Fit a logistic calibrator to the U-Net image score (99th percentile of mask probabilities) on the held-apart 900 calibration images, report Brier score on the test set versus constant calibration prevalence. See Guo et al. (2017), https://proceedings.mlr.press/v70/guo17a.html, for calibration context. This is score calibration, not pixel-level probability calibration.

Evaluate clean, 35% intensity reduction and Gaussian blur sigma 1.5 on a seeded 256-image test subset, retaining masks for photometric transformations. MC Dropout uses five passes with only dropout layers active. Rank by spatial mean variance and measure average mask Dice loss on the lowest-variance 25/50/75/100% of images. No claim that uncertainty tracks actual errors; report whether it does. Results are limited by the small sample, resized images and acquisition conditions.

SPC is a separate synthetic exercise: counts of defects per 100 independent Bernoulli items, baseline p=0.02, upper-tail alpha=0.01. The smallest integer alert threshold with exact binomial tail at most alpha is 7. Simulate 10,000 batches per rate (2%, 4%, 6%, 10%) and compare Monte Carlo with exact probability. Real observations can be correlated and require subgroup design and estimation of baseline variability.

## Version 4

For each hypothetical cost triple, select low and high cutoffs by exhaustive 0.05 grid on calibration data. Below low means accept; at/above high means reject; intervening means review. Compare with one binary threshold calibrated independently and full manual review. The accounting assumes correct decisions have zero cost and manual review is perfect. The model is not authorized to make real accept/reject decisions. Costs are fictional COP amounts per item, not client quotations.

Also optimize thresholds using hypothetical defect prevalences 2%, 5%, 10% by weighting conditional error and review rates. Test expected cost per item = prevalence * FNR * omission cost + (1-prevalence)*FPR * false reject cost + weighted review fraction * manual review cost. This extrapolation assumes class-conditional action rates remain invariant, which must be independently tested. The actual benchmark prevalence is much higher than the assumed factory prevalences. Report cases where simpler/manual decisions dominate.

## Next research

Prioritize native 224-pixel or higher resolution and stitch-centric features, original garment/roll/acquisition group IDs, independent inspection on a different workshop, and multi-category evaluation with class support. Evaluate supervised segmentation at native scale, pretrained legal encoder patch-memory and a lightweight EfficientAD comparator (Batzner et al., WACV 2024, https://openaccess.thecvf.com/content/WACV2024/html/Batzner_EfficientAD_Accurate_Visual_Anomaly_Detection_at_Millisecond-Level_Latencies_WACV_2024_paper.html). Benchmark measured CPU/MPS latency and memory before any deployment. Separate real pilot data from research data; verify file-specific commercial rights. No guarantee of automated product quality or commercial results.

### Quality-constrained review policy

Unconstrained cost minimization can select degenerate accept-all or reject-all decisions because the benchmark is heavily enriched for defects and the hypothetical cost function omits process constraints. Add a separate policy that limits calibration false-negative and false-positive rates to at most 5% each, with review treated as a correct decision under the stated hypothetical assumption. Choose the minimum-cost feasible threshold pair; report the actual held-out outcomes and don't claim that the calibration constraint guarantees the same test rates. Repeat the prevalence sensitivity for both constrained and unconstrained policies. This illustrates the difference between a financial objective and quality assurance. Local aggregated model scores are cached in local_scores.npz to support subsequent sensitivity work; this artifact is excluded from the repository.

The compact U-Net has 23,409 trainable parameters. The first complete three-epoch CPU run took approximately 156 seconds of training in the development environment (four Torch threads), excluding ingestion and evaluation; hardware-specific latency on the target Mac is not yet measured.

Image-level reliability is also tabulated in ten fixed probability bins with nonempty bin support. Stratified 500-resample image bootstrap intervals for AUC and Brier are descriptive conditional on test class counts. They do not adjust for correlations among physical garments, whose identifiers are unavailable, or the reuse of this benchmark.

## Measured findings

The two complete CPU runs returned identical U-Net and patch-kNN benchmark metrics. The U-Net pooled Dice is 0.350617 and image AUROC 0.685517. Patch-kNN achieves 0.189729 Dice and 0.781441 AUROC. The clean stress subset has Dice 0.351139; darkening drops to 0.131086; blur drops to 0.308954. Mean MC Dice loss is 0.7536 at 25% coverage and 0.7308 at full coverage, so the uncertainty ranking is not a reliable abstention rule. The calibrated Brier improvement is small. At benchmark prevalence, cost-only optimization rejects every image. Enforcing the illustrative 5% calibration error ceilings yields 1,754 reviews and no simulated erroneous accept/reject on test under perfect-review assumptions. At the assumed 2% prevalence, the unconstrained policy misses 99.03% of actual defects; the guarded rule reviews about 94.51% of items and misses 3.19% of defects. This exposes the tension between simplistic financial optimization and quality protection.
