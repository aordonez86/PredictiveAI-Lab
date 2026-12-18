import unittest

from vigia import (
    choose_review_thresholds,
    expected_calibration_error,
    fit_logistic_model,
    generate_events,
    run_benchmark,
)


class VigiaTests(unittest.TestCase):
    def test_generation_is_reproducible_and_anonymous(self):
        first = generate_events(50, 86)
        second = generate_events(50, 86)
        self.assertEqual(first, second)
        self.assertTrue(all(event.event_id.startswith("synthetic-") for event in first))
        self.assertTrue(all(len(event.scores) == 3 for event in first))

    def test_model_probabilities_are_bounded(self):
        events = generate_events(300, 100)
        model = fit_logistic_model(events, iterations=80)
        probabilities = [model.predict(event) for event in events]
        self.assertTrue(all(0.0 <= value <= 1.0 for value in probabilities))

    def test_thresholds_are_ordered_and_respect_review_constraint(self):
        events = generate_events(500, 101)
        model = fit_logistic_model(events, iterations=100)
        probabilities = [model.predict(event) for event in events]
        lower, upper = choose_review_thresholds(probabilities, [event.truth for event in events])
        self.assertLess(lower, upper)
        review_rate = sum(lower < value < upper for value in probabilities) / len(probabilities)
        self.assertLessEqual(review_rate, 0.20)

    def test_calibration_error_is_bounded(self):
        value = expected_calibration_error([0.1, 0.3, 0.8, 0.9], [0, 0, 1, 1])
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 1.0)

    def test_benchmark_is_deterministic(self):
        first = run_benchmark(training_events=300, calibration_events=200, test_events=300)
        second = run_benchmark(training_events=300, calibration_events=200, test_events=300)
        self.assertEqual(first, second)
        self.assertEqual(len(first["policies"]), 3)


if __name__ == "__main__":
    unittest.main()
