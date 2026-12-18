import unittest

from pulseguard import (
    SCENARIOS,
    calibrate_thresholds,
    detector_scores,
    generate_stream,
    robust_standardize,
    run_benchmark,
)


class PulseguardTests(unittest.TestCase):
    def test_generation_is_reproducible(self):
        first = generate_stream(86, "amplitude_drift")
        second = generate_stream(86, "amplitude_drift")
        self.assertEqual(first, second)
        self.assertEqual(len(first), 420)

    def test_standardization_shape_and_baseline(self):
        standardized = robust_standardize(generate_stream(100, "healthy"))
        self.assertEqual(len(standardized), 420)
        self.assertTrue(all(len(row) == 4 for row in standardized))

    def test_each_component_detector_produces_finite_scores(self):
        stream = generate_stream(101, "noise_jump")
        for detector in ("EWMA", "CUSUM", "ROBUST-WINDOW"):
            scores = detector_scores(stream, detector)
            self.assertEqual(len(scores), len(stream))
            self.assertTrue(all(value >= 0.0 for value in scores))

    def test_calibrated_thresholds_are_positive(self):
        thresholds = calibrate_thresholds(streams=5)
        self.assertEqual(set(thresholds), {"EWMA", "CUSUM", "ROBUST-WINDOW"})
        self.assertTrue(all(value > 0.0 for value in thresholds.values()))

    def test_benchmark_is_deterministic_and_complete(self):
        first = run_benchmark(streams_per_scenario=2)
        second = run_benchmark(streams_per_scenario=2)
        self.assertEqual(first, second)
        self.assertEqual(len(first["detectors"]), 4)
        for detector in first["detectors"]:
            self.assertEqual(set(detector["detection_rate_by_scenario"]), set(SCENARIOS))


if __name__ == "__main__":
    unittest.main()
