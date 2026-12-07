import unittest
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from model import score
class AuditTest(unittest.TestCase):
    def test_zero_denominator_and_shape(self):
        self.assertIsNone(score([0,0],[0,1])["wape_pct"])
        with self.assertRaises(ValueError): score([1,2],[1])
        self.assertEqual(score([2],[1])["wape_pct"],50)
