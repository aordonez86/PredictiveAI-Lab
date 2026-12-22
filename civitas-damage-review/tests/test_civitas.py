import unittest

from adapters import normalize_cems_geojson
from civitas import generate_partition, generate_scene, register, segmentation_metrics, tune_threshold


class CivitasTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_scene(1, 44), generate_scene(1, 44))

    def test_registration_recovers_seeded_shift(self):
        scenes = generate_partition(0, 12, 2)
        accuracy = sum(register(scene) == scene.true_shift for scene in scenes) / len(scenes)
        self.assertGreaterEqual(accuracy, 0.8)

    def test_threshold_and_metrics_are_bounded(self):
        calibration = generate_partition(0, 15, 3)
        test = generate_partition(100, 15, 4, noise=2.0)
        threshold, _ = tune_threshold(calibration)
        metrics = segmentation_metrics(test, threshold)
        self.assertGreater(threshold, 0)
        for key in ("precision", "recall", "dice", "iou", "false_positive_rate", "review_fraction", "registration_accuracy"):
            self.assertGreaterEqual(metrics[key], 0)
            self.assertLessEqual(metrics[key], 1)

    def test_cems_adapter_uses_polygon_metadata(self):
        payload = {"features": [{"id": "x", "properties": {"grading": "damaged", "obj_type": "building"},
                                 "geometry": {"type": "Polygon", "coordinates": [[[1, 2], [3, 2], [3, 4], [1, 2]]]}}]}
        records = normalize_cems_geojson(payload)
        self.assertEqual(records[0]["bbox"], [1.0, 2.0, 3.0, 4.0])
        self.assertEqual(records[0]["source"], "Copernicus EMS")


if __name__ == "__main__":
    unittest.main()

