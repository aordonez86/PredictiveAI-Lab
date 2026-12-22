import unittest

from adapters import normalize_sgc_features, normalize_usgs_geojson
from seismolog import Event, audit_revisions, generate_catalog_pair, haversine_km, link_catalogs, tune_linker, evaluate_links


class SeismologTests(unittest.TestCase):
    def test_distance_is_symmetric(self):
        left = Event("A", "1", 0, 4.7, -74.1, 10, 3)
        right = Event("B", "2", 0, 5.0, -73.9, 10, 3)
        self.assertAlmostEqual(haversine_km(left, right), haversine_km(right, left))

    def test_generator_is_deterministic(self):
        self.assertEqual(generate_catalog_pair(7, 20), generate_catalog_pair(7, 20))

    def test_tuned_linker_outputs_bounded_metrics(self):
        left, right = generate_catalog_pair(8, 80)
        threshold, margin, _ = tune_linker(left, right)
        links, abstained = link_catalogs(left, right, threshold, margin)
        metrics = evaluate_links(left, right, links, abstained)
        for key in ("precision", "recall", "f1", "false_link_rate", "abstention_rate"):
            self.assertGreaterEqual(metrics[key], 0)
            self.assertLessEqual(metrics[key], 1)

    def test_revision_audit_detects_non_monotone_time(self):
        events = [Event("SGC", "x", 0, 0, 0, 1, 1, revision=1, updated_seconds=20),
                  Event("SGC", "x", 0, 0, 0, 1, 1, revision=2, updated_seconds=10)]
        self.assertTrue(audit_revisions(events))

    def test_official_response_adapters(self):
        usgs = normalize_usgs_geojson({"features": [{"id": "u1", "properties": {"time": 1000000, "updated": 2000000, "mag": 3.2},
                                       "geometry": {"coordinates": [-74, 5, 12]}}]})
        sgc = normalize_sgc_features({"features": [{"attributes": {"event_id": "s1", "event_time": 1000, "magnitude": 3.1, "depth": 9},
                                                    "geometry": {"x": -74.1, "y": 5.1}}]})
        self.assertEqual(usgs[0].source, "USGS")
        self.assertEqual(sgc[0].source, "SGC")


if __name__ == "__main__":
    unittest.main()

