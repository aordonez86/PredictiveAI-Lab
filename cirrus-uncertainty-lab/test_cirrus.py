import unittest

from cirrus import (
    area_under_risk_coverage,
    conformal_set,
    conformal_threshold,
    fit_logistic,
    generate_events,
    run_benchmark,
)


class CirrusTests(unittest.TestCase):
    def test_generator_is_deterministic(self):
        self.assertEqual(generate_events(20, 4), generate_events(20, 4))

    def test_dropout_domain_contains_missing_scores(self):
        events = generate_events(100, 8, domain="sensor_dropout")
        self.assertTrue(any(event.radar_score is None or event.acoustic_score is None for event in events))

    def test_model_probability_is_bounded(self):
        events = generate_events(100, 11)
        model = fit_logistic(events, iterations=20)
        probabilities = [model.probability(event) for event in events]
        self.assertTrue(all(0.0 <= value <= 1.0 for value in probabilities))

    def test_conformal_set_and_threshold(self):
        probabilities = [0.05, 0.10, 0.85, 0.95]
        truths = [0, 0, 1, 1]
        threshold = conformal_threshold(probabilities, truths, alpha=0.25)
        self.assertGreaterEqual(threshold, 0.0)
        self.assertIn(0, conformal_set(0.05, threshold))
        self.assertIn(1, conformal_set(0.95, threshold))

    def test_benchmark_reproducibility_and_bounds(self):
        first = run_benchmark(train_events=120, calibration_events=80, test_events_per_domain=50)
        second = run_benchmark(train_events=120, calibration_events=80, test_events_per_domain=50)
        self.assertEqual(first, second)
        for policy in first["policies"].values():
            for domain in policy["by_domain"].values():
                self.assertGreaterEqual(domain["automated_coverage"], 0.0)
                self.assertLessEqual(domain["automated_coverage"], 1.0)
        self.assertEqual(len(first["review_frontier"]), 3)

    def test_aurc_requires_increasing_coverage(self):
        curve = [{"coverage": 0.5, "risk": 0.1}, {"coverage": 1.0, "risk": 0.2}]
        self.assertAlmostEqual(area_under_risk_coverage(curve), 0.1)
        with self.assertRaises(ValueError):
            area_under_risk_coverage(list(reversed(curve)))


if __name__ == "__main__":
    unittest.main()

