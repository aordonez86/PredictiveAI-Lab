import tempfile
from pathlib import Path
import unittest

from aeris import (
    ALL_LABELS,
    KNOWN_LABELS,
    calibrate_rejection_threshold,
    extract_features,
    fit_model,
    generate_dataset,
    run_benchmark,
)
from kth_adapter import filter_civil_classes, verify_archive


class AerisTests(unittest.TestCase):
    def test_dataset_is_deterministic_and_balanced(self):
        first = generate_dataset(42, samples_per_class_condition=3)
        second = generate_dataset(42, samples_per_class_condition=3)
        self.assertEqual(first, second)
        self.assertEqual({sample.label for sample in first}, set(ALL_LABELS))

    def test_features_are_finite(self):
        sample = generate_dataset(9, samples_per_class_condition=1)[0]
        features = extract_features(sample.iq)
        self.assertEqual(len(features), 11)
        self.assertTrue(all(value == value and abs(value) < 1e9 for value in features))

    def test_open_set_calibration_uses_all_classes(self):
        train = generate_dataset(11, samples_per_class_condition=4)
        calibration = generate_dataset(12, samples_per_class_condition=4)
        model = fit_model(train)
        threshold = calibrate_rejection_threshold(model, calibration)
        self.assertGreater(threshold, 0.0)
        self.assertEqual(set(model.centroids), set(KNOWN_LABELS))

    def test_benchmark_is_reproducible_and_bounded(self):
        first = run_benchmark(samples_per_class_condition=4)
        second = run_benchmark(samples_per_class_condition=4)
        self.assertEqual(first, second)
        for policy in first["policies"].values():
            for key in ("known_balanced_accuracy", "unknown_rejection_rate", "known_coverage", "drone_precision"):
                self.assertGreaterEqual(policy[key], 0.0)
                self.assertLessEqual(policy[key], 1.0)
        stability = first["held_out_seed_stability"]
        self.assertEqual(len(stability["test_seeds"]), 5)
        self.assertLessEqual(
            stability["metrics"]["unknown_rejection_rate"]["minimum"],
            stability["metrics"]["unknown_rejection_rate"]["maximum"],
        )

    def test_human_records_are_removed(self):
        records = [{"label": "drone"}, {"label": "human"}, {"label": "bird"}, {"label": "reflector"}]
        filtered = filter_civil_classes(records)
        self.assertEqual([record["label"] for record in filtered], ["drone", "bird"])

    def test_checksum_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data_SAAB_SIRS_77GHz_FMCW.npy"
            path.write_bytes(b"not the archive")
            with self.assertRaises(ValueError):
                verify_archive(path)


if __name__ == "__main__":
    unittest.main()

