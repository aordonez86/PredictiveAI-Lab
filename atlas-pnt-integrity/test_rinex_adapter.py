import tempfile
import unittest
from pathlib import Path

from rinex_adapter import summarize_rinex


def header(value: str, label: str) -> str:
    return f"{value:<60}{label}"


class RinexAdapterTests(unittest.TestCase):
    def test_summarizes_rinex_observation_file(self):
        content = "\n".join([
            f"{'3.04':>9}{'':11}O{'':39}RINEX VERSION / TYPE",
            header("SYNTHETIC TEST STATION", "MARKER NAME"),
            header("15.000", "INTERVAL"),
            header("", "END OF HEADER"),
            "> 2026 12 20 00 00  0.0000000  0  4",
            "> 2026 12 20 00 00 15.0000000  0  6",
            "",
        ])
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.rnx"
            path.write_text(content, encoding="ascii")
            summary = summarize_rinex(path)
        self.assertEqual(summary.version, 3.04)
        self.assertEqual(summary.marker_name, "SYNTHETIC TEST STATION")
        self.assertEqual(summary.epochs, 2)
        self.assertEqual(summary.maximum_satellites, 6)

    def test_rejects_missing_header_end(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.rnx"
            path.write_text(f"{'3.04':>9}{'':11}O\n", encoding="ascii")
            with self.assertRaisesRegex(ValueError, "END OF HEADER"):
                summarize_rinex(path)


if __name__ == "__main__":
    unittest.main()
