import unittest

from adapters import normalize_nasa_measurements
from thermis import ANOMALIES, evaluate, feature_vector, fit_model, generate_partition, generate_series, tune_threshold


class ThermisTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_series(1, "G1", 44, "thermal_rise"), generate_series(1, "G1", 44, "thermal_rise"))

    def test_anomalies_change_relevant_features(self):
        clean = feature_vector(generate_series(1, "G1", 9, "clean"))
        thermal = feature_vector(generate_series(1, "G1", 9, "thermal_rise"))
        dropout = feature_vector(generate_series(1, "G1", 9, "sensor_dropout"))
        self.assertGreater(thermal[1], clean[1])
        self.assertGreater(dropout[0], clean[0])

    def test_model_requires_clean_training_data(self):
        with self.assertRaises(ValueError):
            fit_model([generate_series(1, "G1", 3, ANOMALIES[0])])

    def test_evaluation_is_bounded(self):
        train = generate_partition(0, 20, 1, 0.0)
        calibration = generate_partition(100, 30, 2, 0.5)
        test = generate_partition(200, 30, 3, 0.5, shift=0.8)
        model = fit_model(train)
        result = evaluate(model, tune_threshold(model, calibration), test)
        for key in ("precision", "recall", "f1", "false_positive_rate", "average_precision"):
            self.assertGreaterEqual(result["metrics"][key], 0)
            self.assertLessEqual(result["metrics"][key], 1)

    def test_local_nasa_adapter_preserves_missing_values(self):
        rows = [{"Time": "1", "Temperature_measured": "25.2", "Voltage_measured": "3.8",
                 "Current_measured": "2.1", "Battery_impedance": ""}]
        normalized = normalize_nasa_measurements(rows)
        self.assertEqual(normalized[0]["temperature_c"], 25.2)
        self.assertIsNone(normalized[0]["impedance_ohm"])


if __name__ == "__main__":
    unittest.main()
