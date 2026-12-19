import copy
import unittest

from orbita import (
    RemoteIdIntegrityMonitor,
    evaluate_dataset,
    generate_dataset,
    generate_session,
    validate_frame,
)


class OrbitaTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        self.assertEqual(generate_dataset(seed=3), generate_dataset(seed=3))

    def test_missing_and_out_of_range_fields_are_rejected(self):
        frame = generate_session("normal", seed=1, session_number=1)[0]
        missing = copy.deepcopy(frame)
        del missing["speed_mps"]
        self.assertIn("missing_field", validate_frame(missing))
        invalid = copy.deepcopy(frame)
        invalid["latitude_deg"] = 100.0
        self.assertIn("location_out_of_range", validate_frame(invalid))

    def test_normal_session_is_accepted(self):
        monitor = RemoteIdIntegrityMonitor()
        decisions = [monitor.update(frame) for frame in generate_session("normal", seed=2, session_number=2)]
        self.assertTrue(all(decision.decision == "accept" for decision in decisions))

    def test_replay_is_detected(self):
        monitor = RemoteIdIntegrityMonitor()
        frames = generate_session("replay", seed=3, session_number=3)
        decisions = [monitor.update(frame) for frame in frames]
        self.assertTrue(any("replay_or_reorder" in item.issues for item in decisions))

    def test_rejected_motion_does_not_contaminate_recovery(self):
        monitor = RemoteIdIntegrityMonitor()
        frames = generate_session("impossible_motion", seed=31, session_number=31)
        decisions = [monitor.update(frame) for frame in frames]
        self.assertEqual(decisions[23].decision, "accept")

    def test_low_signal_uses_unknown_state(self):
        monitor = RemoteIdIntegrityMonitor()
        frames = generate_session("low_signal", seed=4, session_number=4)
        decisions = [monitor.update(frame) for frame in frames]
        selected = [decision for frame, decision in zip(frames, decisions) if frame["fault_active"]]
        self.assertTrue(all(decision.decision == "unknown" for decision in selected))

    def test_retention_evicts_inactive_session(self):
        monitor = RemoteIdIntegrityMonitor(retention_s=5.0)
        first = generate_session("normal", seed=5, session_number=5, frames=2)[0]
        second = generate_session("normal", seed=6, session_number=6, frames=2)[0]
        second["received_at_s"] = 20.0
        second["time_mark_s"] = 20.0
        monitor.update(first)
        monitor.update(second)
        self.assertEqual(monitor.retained_sessions, 1)

    def test_monitor_outperforms_schema_baseline(self):
        report = evaluate_dataset(generate_dataset(seed=7, sessions_per_scenario=3))
        self.assertGreater(report["summary"]["monitor"]["recall"], report["summary"]["schema_baseline"]["recall"])
        self.assertEqual(report["summary"]["monitor"]["false_positive_rate"], 0.0)
        self.assertEqual(report["summary"]["low_signal_unknown_rate"], 1.0)


if __name__ == "__main__":
    unittest.main()
