import tempfile
import unittest
from pathlib import Path

from firms_adapter import load_firms_csv


class FirmsAdapterTests(unittest.TestCase):
    def test_loads_supported_firms_shape(self):
        content = (
            "latitude,longitude,bright_ti4,acq_date,acq_time,satellite,instrument,confidence,frp\n"
            "4.65,-74.08,341.2,2026-12-19,0735,N20,VIIRS,n,18.4\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "firms.csv"
            path.write_text(content, encoding="utf-8")
            records = load_firms_csv(path)
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0].confidence_category, "nominal")
        self.assertIsNone(records[0].confidence_pct)
        self.assertEqual(records[0].acquired_at_utc, "2026-12-19T07:35:00Z")

    def test_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.csv"
            path.write_text("latitude,longitude\n4.65,-74.08\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "missing FIRMS columns"):
                load_firms_csv(path)

    def test_numeric_confidence_remains_numeric(self):
        content = (
            "latitude,longitude,brightness,acq_date,acq_time,satellite,instrument,confidence,frp\n"
            "4.65,-74.08,341.2,2026-12-19,735,AQUA,MODIS,82,18.4\n"
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "firms.csv"
            path.write_text(content, encoding="utf-8")
            record = load_firms_csv(path)[0]
        self.assertEqual(record.confidence_pct, 82.0)
        self.assertIsNone(record.confidence_category)


if __name__ == "__main__":
    unittest.main()
