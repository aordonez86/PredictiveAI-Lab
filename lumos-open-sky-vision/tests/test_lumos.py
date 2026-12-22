import unittest

from lumos import ALL_CLASSES, evaluate, feature_vector, fit_model, generate_frame, generate_partition, tune_open_set


class LumosTests(unittest.TestCase):
    def test_generation_is_deterministic(self):
        self.assertEqual(generate_frame(1, "S1", 44, "drone"), generate_frame(1, "S1", 44, "drone"))

    def test_classes_have_distinct_features(self):
        vectors = {label: feature_vector(generate_frame(1, "S1", 9, label).pixels) for label in ALL_CLASSES}
        self.assertGreater(len(set(vectors.values())), 2)

    def test_partitions_are_session_disjoint(self):
        train = generate_partition(0, 2, 4, 1)
        test = generate_partition(10, 2, 4, 2)
        self.assertTrue({item.session_id for item in train}.isdisjoint(item.session_id for item in test))

    def test_open_set_evaluation_is_bounded(self):
        train = generate_partition(0, 4, 12, 4)
        calibration = generate_partition(10, 3, 12, 5)
        test = generate_partition(20, 3, 12, 6, shift=0.8)
        model = tune_open_set(fit_model(train), calibration)
        result = evaluate(model, test)
        for value in result["metrics"].values():
            self.assertGreaterEqual(value, 0.0)
            self.assertLessEqual(value, 1.0)

    def test_model_has_no_persistent_identifier_output(self):
        train = generate_partition(0, 3, 12, 7)
        model = fit_model(train)
        label, probabilities = model.predict(train[0])
        self.assertIn(label, ALL_CLASSES)
        self.assertEqual(set(probabilities), set(ALL_CLASSES))


if __name__ == "__main__":
    unittest.main()
