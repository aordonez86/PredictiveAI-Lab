import unittest

from validate_track import (
    PROHIBITED_SCHEMA_FIELDS,
    run_validation,
    schema_field_names,
)


class TrackValidationTests(unittest.TestCase):
    def test_current_track_passes(self):
        result = run_validation()
        self.assertEqual(result["projects_verified"], 6)
        self.assertTrue(all(project["status"] == "verified" for project in result["projects"]))

    def test_schema_field_inventory_is_recursive(self):
        schema = {"properties": {"scores": {"properties": {"radar": {"type": "number"}}}}}
        self.assertEqual(schema_field_names(schema), {"scores", "radar"})
        self.assertFalse(schema_field_names(schema) & PROHIBITED_SCHEMA_FIELDS)


if __name__ == "__main__":
    unittest.main()

