# PULSEGUARD methodology

## Synthetic telemetry

Each sample contains four maintenance-oriented variables.

1. Amplitude bias
2. Noise-floor shift
3. Packet-loss rate
4. Clock offset in milliseconds

Healthy streams combine small Gaussian variation with a slow periodic component. Test streams introduce one of four degradation families or a compound degradation at a known index. A test-stream severity parameter is sampled independently and is never exposed to the detectors.

## Robust normalization

The first 120 samples define the baseline. For each variable, the center is the median and the scale is

\[
1.4826\,\operatorname{median}\left(|x_i-\operatorname{median}(x)|\right).
\]

This median absolute deviation scaling reduces the influence of isolated baseline extremes.

## Detectors

- EWMA applies smoothing factor 0.12 to each standardized variable and takes the largest absolute state.
- CUSUM maintains positive and negative cumulative sums with allowance 0.65.
- ROBUST-WINDOW compares the rolling 24-sample median shift across variables.
- 2-OF-3 normalizes the three component scores by their calibrated thresholds and uses the second-largest value.

Each component threshold is the 99.9th percentile of scores from independently generated healthy calibration streams.

## Event evaluation

A stream is detected when its score first reaches the threshold after the known change point. Delay is the number of samples from that point. False alerts count upward threshold crossings between the baseline and change point, which avoids counting every sample in one sustained excursion as a separate alert.

Detection uncertainty is summarized with a 95% Wilson score interval. Calibration streams and held-out degradation streams use different master seeds.
