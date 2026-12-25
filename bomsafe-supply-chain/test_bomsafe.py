import unittest
from bomsafe import audit, fixture, evaluate


class AuditTests(unittest.TestCase):
    def test_clean(self):
        self.assertTrue(audit(fixture(1))["profile_pass"])

    def test_each_defect(self):
        for defect in ("duplicate", "dangling", "license", "row", "orphan", "version"):
            with self.subTest(defect=defect):
                self.assertFalse(audit(fixture(1, defect))["profile_pass"])

    def test_cycle_terminates(self):
        bom = fixture(1)
        bom["dependencies"][-1]["dependsOn"].append("c0")
        self.assertTrue(audit(bom)["profile_pass"])

    def test_unsupported_format(self):
        with self.assertRaises(ValueError):
            audit({"bomFormat": "other"})

    def test_license_object(self):
        bom = fixture(1)
        bom["components"][0]["licenses"] = [{"license": {}}]
        self.assertIn("invalid_license_declaration", audit(bom)["findings"])

    def test_benchmark(self):
        result = evaluate()
        self.assertEqual(result["defects_detected"], 300)
        self.assertEqual(result["false_positives"], 0)
