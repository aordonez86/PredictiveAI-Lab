import json
from pathlib import Path
import subprocess
import tempfile
import unittest

from spectra import (
    Detection,
    Target,
    calibrate_threshold,
    generate_scene,
    generate_scenes,
    match_detections,
    run_benchmark,
)


ROOT = Path(__file__).resolve().parent


class SpectraTests(unittest.TestCase):
    def test_scene_is_deterministic(self):
        first = generate_scene(86)
        second = generate_scene(86)
        self.assertEqual(first, second)
        self.assertGreater(len(first.power), 0)

    def test_calibration_scenes_contain_no_targets(self):
        scenes = generate_scenes(8, 100, include_targets=False)
        self.assertTrue(all(not scene.targets for scene in scenes))
        threshold = calibrate_threshold(
            scenes,
            "CA-CFAR",
            target_cell_false_alarm_rate=0.01,
        )
        self.assertGreater(threshold, 1.0)

    def test_matching_is_one_to_one(self):
        targets = [Target(5, 5, 9)]
        detections = [Detection(5, 5, 10.0), Detection(5, 6, 9.0)]
        matches, false_detections = match_detections(targets, detections)
        self.assertEqual(len(matches), 1)
        self.assertEqual(len(false_detections), 1)

    def test_benchmark_is_deterministic_and_bounded(self):
        first = run_benchmark(calibration_frames=10, test_frames=20)
        second = run_benchmark(calibration_frames=10, test_frames=20)
        self.assertEqual(first, second)
        for detector in first["detectors"]:
            self.assertGreaterEqual(detector["probability_of_detection"], 0.0)
            self.assertLessEqual(detector["probability_of_detection"], 1.0)
            self.assertGreaterEqual(detector["false_alarms_per_frame"], 0.0)

    def test_cpp_reference_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            binary = Path(directory) / "spectra-reference"
            subprocess.run(
                ["g++", "-std=c++20", "-O2", str(ROOT / "reference.cpp"), "-o", str(binary)],
                check=True,
            )
            completed = subprocess.run([str(binary)], check=True, text=True, capture_output=True)
            payload = json.loads(completed.stdout)
            self.assertTrue(payload["verified"])
            self.assertEqual(payload["detected_count"], 1)


if __name__ == "__main__":
    unittest.main()
