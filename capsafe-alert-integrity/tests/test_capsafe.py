import unittest
from datetime import datetime, timedelta, timezone

from capsafe import build_alert, evaluate, generate_case, generate_partition, instruction_clarity, parse_alert, tune_clarity_threshold, validate_batch


class CapsafeTests(unittest.TestCase):
    def test_valid_bilingual_alert_passes(self):
        xml = build_alert("A", datetime(2026, 1, 1, tzinfo=timezone.utc))
        issues = validate_batch([xml], {"alerts@example.gov"}, {"en-US", "es-CO"}, 0.5)
        self.assertEqual(issues, ())

    def test_lifecycle_reference_is_checked(self):
        sent = datetime(2026, 1, 1, tzinfo=timezone.utc)
        base = build_alert("A", sent)
        update = build_alert("B", sent + timedelta(minutes=10), "Update", "A")
        self.assertNotIn("broken_reference", validate_batch([base, update], {"alerts@example.gov"}, {"en-US", "es-CO"}, 0.5))
        broken = build_alert("C", sent + timedelta(minutes=10), "Update", "MISSING")
        self.assertIn("broken_reference", validate_batch([broken], {"alerts@example.gov"}, {"en-US", "es-CO"}, 0.5))

    def test_parser_rejects_malformed_xml(self):
        record, issues = parse_alert("<alert>")
        self.assertIsNone(record)
        self.assertIn("malformed_xml", issues)

    def test_clarity_distinguishes_actionable_text(self):
        clear = instruction_clarity("Avoid the river corridor until 18:00 and move to the municipal shelter.")
        vague = instruction_clarity("Take appropriate action.")
        self.assertGreater(clear, vague)

    def test_every_mutation_is_detected(self):
        for index, mutation in enumerate(("missing_required", "time_order", "invalid_polygon", "broken_reference",
                                          "duplicate_identifier", "unregistered_sender", "language_gap",
                                          "ambiguous_instruction", "malformed_xml")):
            case = generate_case(index, mutation)
            predicted = validate_batch(case.messages, {"alerts@example.gov"}, {"en-US", "es-CO"}, 0.5)
            self.assertIn(mutation, predicted)

    def test_evaluation_is_reproducible_and_bounded(self):
        cases = generate_partition(0, 80, 99)
        threshold = tune_clarity_threshold(cases)
        first = evaluate(cases, threshold)
        self.assertEqual(first, evaluate(cases, threshold))
        for key in ("micro_precision", "micro_recall", "micro_f1", "exact_match", "clean_false_rejection_rate"):
            self.assertGreaterEqual(first[key], 0)
            self.assertLessEqual(first[key], 1)


if __name__ == "__main__":
    unittest.main()
