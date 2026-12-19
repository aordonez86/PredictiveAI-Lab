import unittest

from nexus import (
    RobustTimeMonitor,
    build_report,
    generate_scenario,
    robust_affine_fit,
)


class NexusTests(unittest.TestCase):
    def test_robust_fit_resists_one_outlier(self):
        points = [(float(index), 2.0 * index + 3.0) for index in range(12)]
        points[5] = (5.0, 1000.0)
        slope, intercept = robust_affine_fit(points)
        self.assertAlmostEqual(slope, 2.0, places=6)
        self.assertAlmostEqual(intercept, 3.0, places=6)

    def test_generator_is_seed_reproducible(self):
        self.assertEqual(
            generate_scenario("drift", seed=7, samples=280, fault_start=200),
            generate_scenario("drift", seed=7, samples=280, fault_start=200),
        )

    def test_reference_degradation_is_attributed(self):
        monitor = RobustTimeMonitor()
        observations = generate_scenario("reference_degradation", seed=8, samples=300, fault_start=200)
        decisions = [monitor.update(item) for item in observations]
        first = next(decision for item, decision in zip(observations, decisions) if item.fault_active)
        self.assertIn("reference_disagreement", first.alerts)
        self.assertNotIn("clock_jump", first.alerts)

    def test_replayed_sequence_is_rejected(self):
        monitor = RobustTimeMonitor()
        observations = generate_scenario("replay", seed=9, samples=300, fault_start=200)
        decisions = [monitor.update(item) for item in observations]
        self.assertTrue(any("replay_or_reorder" in decision.alerts for decision in decisions))

    def test_nominal_scenario_has_no_post_calibration_alerts(self):
        monitor = RobustTimeMonitor()
        observations = generate_scenario("nominal", seed=10)
        decisions = [monitor.update(item) for item in observations]
        self.assertFalse(any(decision.alerts for decision in decisions[80:]))

    def test_report_is_reproducible_and_robust_model_improves_recall(self):
        first = build_report(seed=42)
        second = build_report(seed=42)
        self.assertEqual(first, second)
        self.assertGreaterEqual(first["summary"]["robust_recall"], first["summary"]["baseline_recall"])
        self.assertEqual(first["summary"]["robust_false_positive_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
