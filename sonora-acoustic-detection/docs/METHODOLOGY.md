# Methodology

SONORA treats source intervals as the unit of independence. Its synthetic generator creates longer anonymous acoustic sequences and slices each sequence into one-second-equivalent windows with 50% overlap. Every window carries a source-group identifier.

The audit compares two protocols on the same frozen fixture. The first randomly splits windows and deliberately demonstrates leakage because source groups occur in both training and test. The second assigns whole source groups to training, calibration and test, then selects the alert threshold only on calibration groups.

A weighted k-nearest-neighbor model operates on energy, zero crossings, spectral centroid, entropy, short-lag autocorrelation and band-power features. The simple model exposes how a flexible local classifier can memorize recording-specific fingerprints.

Balanced accuracy and average precision address class decisions and ranking. False alerts per minute assumes one-second windows arriving every 0.5 seconds. This rate is an analytical conversion and must be replaced by event-level alert consolidation in a pilot.

The random-split result is an audit warning. It is explicitly invalid for model selection or deployment claims.

