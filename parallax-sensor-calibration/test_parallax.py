import unittest
from dataclasses import replace

from parallax import (
    DECLARED_ANGLE_DEG,
    DECLARED_TIME_BIAS_S,
    estimate_calibration,
    evaluate,
    fit_rigid,
    generate_session,
)


class ParallaxTests(unittest.TestCase):
    def test_rigid_fit_recovers_known_transform(self):
        source = [(0.0, 0.0), (2.0, 0.0), (0.0, 3.0), (4.0, 2.0)]
        target = [(4.0, -2.0), (5.7320508, -1.0), (2.5, 0.5980762), (6.4641016, 1.7320508)]
        angle, tx_m, ty_m = fit_rigid(source, target)
        self.assertAlmostEqual(angle, 30.0, places=5)
        self.assertAlmostEqual(tx_m, 4.0, places=5)
        self.assertAlmostEqual(ty_m, -2.0, places=5)

    def test_generator_is_reproducible(self):
        self.assertEqual(
            generate_session("outliers", seed=7),
            generate_session("outliers", seed=7),
        )

    def test_nominal_session_is_accepted(self):
        estimate = estimate_calibration(generate_session("nominal", seed=8))
        self.assertEqual(estimate.decision, "accept")
        self.assertAlmostEqual(estimate.angle_deg, DECLARED_ANGLE_DEG, delta=0.25)
        self.assertAlmostEqual(estimate.time_bias_s, DECLARED_TIME_BIAS_S, delta=0.02)

    def test_each_drift_is_reviewed(self):
        for index, scenario in enumerate(("yaw_drift", "translation_shift", "clock_shift")):
            with self.subTest(scenario=scenario):
                estimate = estimate_calibration(generate_session(scenario, seed=20 + index))
                self.assertEqual(estimate.decision, "review")

    def test_insufficient_geometry_abstains(self):
        estimate = estimate_calibration(generate_session("insufficient_geometry", seed=30))
        self.assertEqual(estimate.decision, "unknown")
        self.assertIn("insufficient_geometry", estimate.reasons)

    def test_rejects_reordered_observations(self):
        session = generate_session("nominal", seed=31)
        reordered = replace(session, target=tuple(reversed(session.target)))
        with self.assertRaisesRegex(ValueError, "strictly time ordered"):
            estimate_calibration(reordered)

    def test_robust_fit_limits_outlier_effect(self):
        session = generate_session("outliers", seed=40)
        robust = estimate_calibration(session, robust=True)
        baseline = estimate_calibration(session, robust=False)
        robust_error = abs(robust.angle_deg - session.true_angle_deg)
        baseline_error = abs(baseline.angle_deg - session.true_angle_deg)
        self.assertLess(robust_error, baseline_error)

    def test_report_is_reproducible_and_improves_accuracy(self):
        first = evaluate(seed=51, trials_per_scenario=4)
        second = evaluate(seed=51, trials_per_scenario=4)
        self.assertEqual(first, second)
        self.assertGreater(
            first["summary"]["robust"]["accuracy"],
            first["summary"]["zero_lag_baseline"]["accuracy"],
        )


if __name__ == "__main__":
    unittest.main()
