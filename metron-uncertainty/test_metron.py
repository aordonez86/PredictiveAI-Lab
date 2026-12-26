import unittest
from metron import evaluate, coverage, MODELS

class MetronTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=evaluate()["models"]

    def test_linear(self):
        r=self.result["linear_transfer"]
        self.assertAlmostEqual(r["linear_sd"],r["exact_sd"],places=6)

    def test_exact_moments(self):
        for r in self.result.values():
            self.assertLess(abs(r["mc_mean"]-r["exact_mean"]),.12)
            self.assertLess(abs(r["mc_sd"]-r["exact_sd"]),.2)

    def test_independent_coverage(self):
        for r in self.result.values():
            self.assertTrue(.94<=r["mc_coverage"]<=.96)

    def test_zero_gradient(self):
        r=self.result["quadratic_near_zero"]
        self.assertEqual(r["linear_coverage"],0)
        self.assertGreater(r["mc_coverage"],.94)

    def test_coverage_boundary(self):
        self.assertEqual(coverage([0,1,2],(0,1)),2/3)

    def test_covariance_contribution(self):
        self.assertGreater(MODELS["correlated_product"][1]**2,325)
