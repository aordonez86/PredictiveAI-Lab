import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pilot import zero_failure_n
class AuditTest(unittest.TestCase):
    def test_small_target_rate(self):
        self.assertEqual(zero_failure_n(.01),299)
        self.assertGreater(zero_failure_n(1e-18),10**18)
