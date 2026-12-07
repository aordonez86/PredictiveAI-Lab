import unittest
from evaluate import summarize
class AuditTest(unittest.TestCase):
    def test_empty_outcomes(self):
        with self.assertRaisesRegex(ValueError,"No simulation outcomes"): summarize([])
