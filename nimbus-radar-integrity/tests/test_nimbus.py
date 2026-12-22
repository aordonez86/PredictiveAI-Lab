import unittest

from nimbus import FEATURE_NAMES, feature_vector, fit_robust_model, generate_partition, generate_volume, tune_threshold, evaluate


class NimbusTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_volume(1, 99, "radial_spoke"), generate_volume(1, 99, "radial_spoke"))

    def test_anomalies_change_features(self):
        clean = feature_vector(generate_volume(1, 44, "clean"))
        missing = feature_vector(generate_volume(1, 44, "missing_wedge"))
        dropout = feature_vector(generate_volume(1, 44, "rhohv_dropout"))
        self.assertGreater(missing[0], clean[0])
        index = FEATURE_NAMES.index("rhohv_dropout_fraction")
        self.assertGreater(dropout[index], clean[index])

    def test_fit_accepts_clean_training_only(self):
        with self.assertRaises(ValueError):
            fit_robust_model([generate_volume(1, 2, "clutter")])

    def test_partition_seeds_and_ranges_are_separate(self):
        train = generate_partition(0, 10, 1, 0)
        test = generate_partition(100, 10, 2, 0.5)
        self.assertTrue({item.volume_id for item in train}.isdisjoint({item.volume_id for item in test}))

    def test_end_to_end_metrics_are_bounded(self):
        train = generate_partition(0, 40, 1, 0)
        calibration = generate_partition(100, 60, 2, 0.5)
        test = generate_partition(200, 60, 3, 0.5, shift=0.8)
        model = fit_robust_model(train)
        threshold = tune_threshold(model, calibration)
        result = evaluate(model, threshold, test)
        for key in ("precision", "recall", "f1", "fpr", "accuracy", "average_precision", "brier"):
            self.assertGreaterEqual(result["metrics"][key], 0)
            self.assertLessEqual(result["metrics"][key], 1)


if __name__ == "__main__":
    unittest.main()

