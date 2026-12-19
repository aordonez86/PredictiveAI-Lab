import unittest

from ignis import (
    build_examples,
    evaluate,
    generate_synthetic_observations,
    synthetic_sites,
)


class IgnisTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        self.assertEqual(
            generate_synthetic_observations(seed=17),
            generate_synthetic_observations(seed=17),
        )

    def test_temporal_features_do_not_use_future_observations(self):
        observations = generate_synthetic_observations(seed=18)
        cutoff = [item for item in observations if item.day <= 20]
        full_examples = build_examples(observations, synthetic_sites())
        cutoff_examples = build_examples(cutoff, synthetic_sites())
        expected = [item for item in full_examples if item["day"] <= 20]
        self.assertEqual(cutoff_examples, expected)

    def test_chronological_splits_are_disjoint(self):
        report = evaluate(seed=19)
        self.assertEqual(report["dataset"]["train"]["days"], "0-53")
        self.assertEqual(report["dataset"]["validation"]["days"], "54-71")
        self.assertEqual(report["dataset"]["test"]["days"], "72-89")

    def test_temporal_model_improves_test_f1(self):
        report = evaluate(seed=20261219)
        model = report["test_metrics"]["temporal_model"]
        baseline = report["test_metrics"]["confidence_proximity_baseline"]
        self.assertGreater(model["f1"], baseline["f1"])

    def test_report_is_reproducible(self):
        self.assertEqual(evaluate(seed=21), evaluate(seed=21))


if __name__ == "__main__":
    unittest.main()
