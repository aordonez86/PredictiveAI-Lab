import unittest

from atlas import PntIntegrityMonitor, evaluate, generate_scenario


class AtlasTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        self.assertEqual(
            generate_scenario("common_step", seed=3),
            generate_scenario("common_step", seed=3),
        )

    def test_nominal_scenario_stays_accepted_after_startup(self):
        monitor = PntIntegrityMonitor()
        decisions = [monitor.update(item) for item in generate_scenario("nominal", seed=4)]
        self.assertTrue(all(item.decision == "accept" for item in decisions[10:]))

    def test_single_constellation_bias_is_detected(self):
        monitor = PntIntegrityMonitor()
        observations = generate_scenario("single_constellation_bias", seed=5)
        decisions = [monitor.update(item) for item in observations]
        selected = [decision for item, decision in zip(observations, decisions) if item.fault_active]
        self.assertTrue(any("constellation_disagreement" in item.reasons for item in selected))

    def test_startup_disagreement_is_reviewed_before_initialization(self):
        monitor = PntIntegrityMonitor()
        first = generate_scenario(
            "single_constellation_bias", seed=51, samples=100, fault_start=0
        )[0]
        decision = monitor.update(first)
        self.assertEqual(decision.decision, "review")
        self.assertIn("constellation_disagreement", decision.reasons)

    def test_limited_constellation_is_unknown(self):
        monitor = PntIntegrityMonitor()
        observations = generate_scenario("limited_constellation", seed=6)
        decisions = [monitor.update(item) for item in observations]
        selected = [decision for item, decision in zip(observations, decisions) if item.fault_active]
        self.assertTrue(all(item.decision == "unknown" for item in selected))

    def test_recovery_after_outage_is_accepted(self):
        monitor = PntIntegrityMonitor()
        observations = generate_scenario("limited_constellation", seed=7)
        decisions = [monitor.update(item) for item in observations]
        self.assertEqual(decisions[306].decision, "accept")

    def test_report_is_reproducible_and_improves_accuracy(self):
        first = evaluate(seed=8)
        second = evaluate(seed=8)
        self.assertEqual(first, second)
        self.assertGreater(first["summary"]["monitor_accuracy"], first["summary"]["baseline_accuracy"])


if __name__ == "__main__":
    unittest.main()
