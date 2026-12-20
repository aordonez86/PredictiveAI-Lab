import unittest
from dataclasses import replace

from custos import EnvironmentalModel, evaluate, extract_features, generate_windows, validate_window


class CustosTests(unittest.TestCase):
    def test_generator_is_reproducible(self):
        self.assertEqual(generate_windows(seed=4), generate_windows(seed=4))

    def test_sensor_dropout_is_visible_in_features(self):
        windows = generate_windows(seed=5)
        window = next(item for item in windows if item.fault_kind == "sensor_dropout")
        features = extract_features(window)
        self.assertGreater(features.zero_fraction, 0.25)

    def test_rejects_archetype_mismatch(self):
        window = generate_windows(seed=15)[0]
        with self.assertRaisesRegex(ValueError, "archetype"):
            validate_window(replace(window, archetype="steel"))

    def test_model_is_fit_only_on_supplied_partitions(self):
        features = [extract_features(item) for item in generate_windows(seed=6)]
        training = [item for item in features if item.day <= 89]
        validation = [item for item in features if 90 <= item.day <= 119]
        model = EnvironmentalModel()
        model.fit(training, validation)
        self.assertEqual(set(model.models), {item.asset_id for item in training})

    def test_report_is_reproducible_and_improves_accuracy(self):
        first = evaluate(seed=7)
        second = evaluate(seed=7)
        self.assertEqual(first, second)
        self.assertGreater(
            first["test_metrics"]["environmental_model"]["accuracy"],
            first["test_metrics"]["raw_frequency_baseline"]["accuracy"],
        )

    def test_unknown_sensor_faults_are_not_called_damage(self):
        report = evaluate(seed=8)
        steel = next(item for item in report["asset_results"] if item["asset_id"] == "SYN-STEEL-01")
        self.assertEqual(steel["environmental_model"]["unknown_recall"], 1.0)


if __name__ == "__main__":
    unittest.main()
