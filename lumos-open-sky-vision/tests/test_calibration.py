import unittest
from calibration import fit_isotonic, isotonic, metrics, temperature, bootstrap_delta

class CalibrationTests(unittest.TestCase):
    def test_equal_scores_pool_and_monotone(self):
        blocks=fit_isotonic([(0.1,1),(0.1,0),(0.2,0),(0.8,1)])
        self.assertEqual(isotonic(.1,blocks),isotonic(.2,blocks))
        self.assertLessEqual(isotonic(.2,blocks),isotonic(.8,blocks))
    def test_temperature_identity(self):
        self.assertAlmostEqual(temperature(.73,1),.73)
    def test_perfect_confidence(self):
        self.assertEqual(metrics([(1.,1),(0.,0)])['brier'],0)
    def test_paired_bootstrap_identity(self):
        self.assertEqual(bootstrap_delta([[(.1,0)],[(.7,1)]],lambda p:p),[0.,0.])
