import unittest
import tempfile
from pathlib import Path
from build_report import load_indicators
class AuditTest(unittest.TestCase):
    def test_empty_indicators(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"empty.csv"
            path.write_text("indicator,period_start,period_end,source,value\n")
            with self.assertRaises(ValueError):
                load_indicators(path)
