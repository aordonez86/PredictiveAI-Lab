import unittest
from dataclasses import replace
from aegis import Bulletin, compare, generate, run, similarity


class VerificationTests(unittest.TestCase):
    def setUp(self):
        self.notice = Bulletin("1", "exercise", "water", "open", "water open", "Synthetic")

    def test_identical(self):
        self.assertEqual(compare(self.notice, self.notice, .5), "duplicate_candidate")

    def test_status_conflict_requires_review(self):
        self.assertEqual(compare(self.notice, replace(self.notice, status="paused"), .5), "review")

    def test_other_period(self):
        self.assertEqual(compare(self.notice, replace(self.notice, period="later"), .5), "unrelated")

    def test_empty_text(self):
        self.assertEqual(similarity("", ""), 0)

    def test_reproducible(self):
        self.assertEqual(generate(11, 10), generate(11, 10))
        self.assertNotEqual(generate(11, 10), generate(27, 10))

    def test_report(self):
        result = run()
        self.assertEqual(sum(map(sum, result["matrix"])), 300)
        self.assertGreaterEqual(result["accuracy"], result["baseline_accuracy"])


if __name__ == "__main__":
    unittest.main()
