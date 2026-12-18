# SPECTRA methodology

## Synthetic observation model

Each scene is an 18 by 24 power matrix. Background cells follow exponential draws whose mean changes smoothly with range and Doppler bin. This creates a declared non-stationary clutter field. A test scene may contain zero, one or two anonymous synthetic objects. Each object adds a localized Gaussian-shaped response at one of three amplitude settings.

Calibration and test scenes use separate master seeds. Calibration scenes contain no objects.

## Detection scores

For a cell under test with power \(x\), SPECTRA uses a seven-by-seven neighborhood, removes a three-by-three guard region and estimates local background from the remaining 40 training cells.

CA-CFAR uses

\[
s_{CA}=\frac{x}{\frac{1}{n}\sum_{i=1}^{n}x_i}.
\]

OS-CFAR uses

\[
s_{OS}=\frac{x}{Q_{0.75}(x_1,\ldots,x_n)}.
\]

The global baseline uses raw power as its score. Each detector receives its own empirical calibration threshold, defined by the `1 - target_pfa` quantile of background-only scores.

## Peak handling and matching

Detections are sorted by score. A detection within one Chebyshev bin of a stronger retained detection is suppressed. Retained detections and truth objects are matched one-to-one within one bin. A retained detection without a match is counted as a false alert.

## Reported evidence

- Probability of detection uses matched objects divided by generated truth objects.
- The 95% interval is a Wilson score interval.
- False alerts per frame preserve the operationally relevant alert burden in the synthetic benchmark.
- The unmatched-detection rate divides unmatched detections by eligible evaluated cells. It is distinguished from the background-only calibration target because held-out scenes can contain injected responses.

No hyperparameter is selected on the held-out test scenes.
