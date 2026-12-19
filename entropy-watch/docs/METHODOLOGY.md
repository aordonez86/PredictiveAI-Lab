# Methodology

## Continuous health tests

The Repetition Count Test watches consecutive identical samples. Its configured cutoff is

\[
C=1+\left\lceil\frac{-\log_2(\alpha)}{H}\right\rceil,
\]

where `H` is the declared minimum entropy per sample and `alpha` is the tolerated false-positive probability parameter.

The Adaptive Proportion Test divides the stream into non-overlapping windows. SP 800-90B assigns a window of 1,024 samples to binary sources. ENTROPY WATCH finds the first cutoff whose upper binomial tail, evaluated at the conservative maximum symbol probability `2^-H`, is at most `alpha`. It uses the permitted binary extension and signals when either zero or one reaches the cutoff.

## Additional diagnostics

The binary most-common-value calculation reports a lower min-entropy diagnostic after applying a 99% normal upper bound to the observed majority probability. The autocorrelation diagnostic reports the strongest absolute correlation over the configured lags. The restart-prefix audit compares SHA-256 digests of fixed-length prefixes and detects exact clones only.

These diagnostics are intentionally described outside the SP 800-90B health-test result. They expose obvious failure modes while preserving the distinction between monitoring and formal validation.

## Evaluation

Committed evidence is generated from seeded synthetic streams. Assertions cover a healthy stream with no health alerts, a biased stream detected by APT, a stuck run detected by RCT and a balanced periodic stream flagged by the dependence diagnostic. These results characterize the fixtures and implementation, not physical hardware.
