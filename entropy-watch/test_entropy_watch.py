import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from entropy_watch import (
    BinaryHealthMonitor,
    HealthConfig,
    adaptive_proportion_cutoff,
    analyze_stream,
    build_report,
    generate_scenarios,
    mcv_min_entropy,
    repetition_count_cutoff,
    restart_prefix_audit,
    parse_bit_file,
)


class EntropyWatchTests(unittest.TestCase):
    def test_repetition_cutoff_formula(self):
        self.assertEqual(repetition_count_cutoff(0.8, 2 ** -20), 26)

    def test_adaptive_cutoff_meets_tail_contract(self):
        cutoff = adaptive_proportion_cutoff(128, 0.8, 2 ** -12)
        self.assertGreater(cutoff, 128 * 2 ** -0.8)
        self.assertLessEqual(cutoff, 129)

    def test_published_binary_cutoff_example(self):
        self.assertEqual(adaptive_proportion_cutoff(1024, 0.8, 2 ** -20), 664)

    def test_monitor_rejects_non_binary_sample(self):
        monitor = BinaryHealthMonitor()
        with self.assertRaisesRegex(ValueError, "0 or 1"):
            monitor.update(2)

    def test_stuck_run_is_detected(self):
        monitor = BinaryHealthMonitor()
        alerts = []
        for bit in [1] * monitor.rct_cutoff:
            alerts.extend(monitor.update(bit))
        self.assertEqual(alerts[0]["test"], "repetition_count")

    def test_seeded_scenarios_separate_healthy_and_degraded_streams(self):
        scenarios = generate_scenarios(seed=14, samples=4096)
        healthy = analyze_stream("healthy", scenarios["healthy"])
        biased = analyze_stream("biased", scenarios["biased"])
        periodic = analyze_stream("periodic", scenarios["periodic"])
        self.assertFalse(healthy["health_test_failure"])
        self.assertTrue(biased["health_test_failure"])
        self.assertTrue(periodic["autocorrelation_diagnostic"]["flag"])

    def test_mcv_entropy_drops_for_biased_stream(self):
        balanced = mcv_min_entropy([0, 1] * 1000)
        biased = mcv_min_entropy([1] * 1800 + [0] * 200)
        self.assertGreater(balanced["min_entropy_lower_bound"], biased["min_entropy_lower_bound"])

    def test_restart_prefix_audit_detects_clone(self):
        first = [0, 1] * 200
        second = [1, 0] * 200
        audit = restart_prefix_audit([first, second, first], prefix_length=128)
        self.assertFalse(audit["pass"])
        self.assertEqual(audit["duplicate_prefixes"], 1)

    def test_bit_file_rejects_unexpected_characters(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "bits.txt"
            path.write_text("0101 x", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "non-binary"):
                parse_bit_file(path)

    def test_full_report_is_reproducible(self):
        self.assertEqual(build_report(seed=99, samples=2048), build_report(seed=99, samples=2048))


if __name__ == "__main__":
    unittest.main()
