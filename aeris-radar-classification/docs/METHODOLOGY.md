# Methodology

AERIS asks whether an anonymous radar window resembles the synthetic `drone` or `bird` fixture, or lies far enough from both learned prototypes to require the `unknown` state.

The experiment uses three independent master seeds. Training estimates feature scaling and two centroids. Calibration selects a temperature by known-class log loss and an open-set distance threshold using held-out known and unknown fixtures. Testing occurs once on the third seed.

Features summarize amplitude variation, spectral concentration, entropy, bandwidth and short-lag periodicity. The model is intentionally inspectable. It provides a baseline for testing data partitions, rejection and calibration before considering a more expressive model.

The principal error measures are bird-to-drone false alerts, unknown rejection, known-class coverage, known accuracy and expected calibration error. A closed-set prototype classifier is evaluated on the identical test windows.

The synthetic unknown generator cannot represent open-world diversity. Performance can therefore support software verification only.

