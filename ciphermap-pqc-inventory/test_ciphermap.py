import copy
import json
import unittest
from pathlib import Path

from ciphermap import analyze_inventory, build_report, profile_for, validate_inventory


FIXTURE = Path(__file__).parent / "fixtures" / "synthetic_inventory.json"


class CiphermapTests(unittest.TestCase):
    def setUp(self):
        self.inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))

    def test_fixture_is_valid_and_all_components_are_classified(self):
        validate_inventory(self.inventory)
        findings = analyze_inventory(self.inventory)
        expected = sum(len(asset["components"]) for asset in self.inventory["assets"])
        self.assertEqual(len(findings), expected)
        self.assertTrue(all(item.rationale for item in findings))

    def test_usage_selects_rsa_migration_target(self):
        self.assertEqual(profile_for("RSA-2048", "signature").migration_target, "ML-DSA-65")
        self.assertIn("ML-KEM", profile_for("RSA-2048", "key_establishment").migration_target)

    def test_public_long_lived_asset_ranks_ahead_of_monitor_items(self):
        findings = analyze_inventory(self.inventory)
        self.assertEqual(findings[0].asset_id, "asset-citizen-portal")
        self.assertEqual(findings[-1].priority, "monitor")

    def test_unknown_algorithm_requires_review(self):
        finding = next(item for item in analyze_inventory(self.inventory) if item.component_id == "cmp-legacy-unknown")
        self.assertEqual(finding.quantum_status, "unknown")
        self.assertIn("vendor evidence", finding.migration_target)

    def test_duplicate_component_is_rejected(self):
        invalid = copy.deepcopy(self.inventory)
        invalid["assets"][1]["components"][0]["id"] = "cmp-portal-kex"
        with self.assertRaisesRegex(ValueError, "duplicate component"):
            validate_inventory(invalid)

    def test_invalid_date_and_usage_are_rejected(self):
        invalid_date = copy.deepcopy(self.inventory)
        invalid_date["as_of"] = "someday"
        with self.assertRaisesRegex(ValueError, "ISO 8601"):
            validate_inventory(invalid_date)
        invalid_usage = copy.deepcopy(self.inventory)
        invalid_usage["assets"][0]["components"][0]["usage"] = "unspecified"
        with self.assertRaisesRegex(ValueError, "unsupported usage"):
            validate_inventory(invalid_usage)

    def test_report_is_seed_reproducible(self):
        first = build_report(self.inventory, seed=42)
        second = build_report(self.inventory, seed=42)
        self.assertEqual(first, second)
        self.assertGreater(first["effort_model"]["p90"], first["effort_model"]["p50"])


if __name__ == "__main__":
    unittest.main()
