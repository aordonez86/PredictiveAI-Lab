import unittest

from itu_adapter import validate_group_partitions, validate_segment_assignment
from sonora import (
    evaluate_temporal_consolidation,
    extract_features,
    fit_knn,
    generate_dataset,
    group_disjoint_split,
    run_benchmark,
)


class SonoraTests(unittest.TestCase):
    def test_generator_is_deterministic(self):
        first = generate_dataset(7, groups_per_class=5, windows_per_group=3)
        second = generate_dataset(7, groups_per_class=5, windows_per_group=3)
        self.assertEqual(first, second)

    def test_features_validate_power_of_two(self):
        with self.assertRaises(ValueError):
            extract_features([0.0] * 100)

    def test_group_split_has_no_overlap(self):
        samples = generate_dataset(8, groups_per_class=8, windows_per_group=3)
        train, calibration, test = group_disjoint_split(samples, 9)
        group_sets = [{row.group_id for row in part} for part in (train, calibration, test)]
        self.assertFalse(group_sets[0] & group_sets[1])
        self.assertFalse(group_sets[0] & group_sets[2])
        self.assertFalse(group_sets[1] & group_sets[2])

    def test_external_split_validator_fails_on_leakage(self):
        with self.assertRaises(ValueError):
            validate_group_partitions({"train": ["g1"], "calibration": ["g2"], "test": ["g1"]})
        counts = validate_segment_assignment(
            {"a": "g1", "b": "g2", "c": "g3"},
            {"train": ["a"], "calibration": ["b"], "test": ["c"]},
        )
        self.assertEqual(counts, {"train": 1, "calibration": 1, "test": 1})

    def test_benchmark_is_reproducible(self):
        first = run_benchmark(groups_per_class=6, windows_per_group=4)
        second = run_benchmark(groups_per_class=6, windows_per_group=4)
        self.assertEqual(first, second)
        primary = first["group_disjoint_split"]
        self.assertEqual(primary["groups_shared_between_partitions"], 0)
        self.assertGreaterEqual(primary["balanced_accuracy"], 0.0)
        self.assertLessEqual(primary["balanced_accuracy"], 1.0)
        self.assertIn("temporal_consolidation", primary)

    def test_temporal_consolidation_is_bounded(self):
        samples = generate_dataset(15, groups_per_class=5, windows_per_group=5)
        model = fit_knn(samples[:40])
        metrics = evaluate_temporal_consolidation(model, samples[40:], threshold=0.5)
        self.assertGreaterEqual(metrics["drone_group_detection_rate"], 0.0)
        self.assertLessEqual(metrics["drone_group_detection_rate"], 1.0)
        self.assertGreaterEqual(metrics["false_alert_events"], 0)
        self.assertGreaterEqual(metrics["background_alert_reduction"], 0.0)
        self.assertLessEqual(metrics["background_alert_reduction"], 1.0)


if __name__ == "__main__":
    unittest.main()

