import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from portfolio import generate, select, experiment


class PortfolioTests(unittest.TestCase):
    def test_reproducibility(self):
        a,p=generate(8,2)
        b,q=generate(8,2)
        np.testing.assert_array_equal(p,q)
        for k in a:
            np.testing.assert_array_equal(a[k],b[k])
            self.assertTrue((a[k]>=0).all())

    def test_budget_and_optimum(self):
        a=[{"capex_cop":0,"npv_cop":0},{"capex_cop":8,"npv_cop":20}]
        b=[{"capex_cop":0,"npv_cop":0},{"capex_cop":4,"npv_cop":4}]
        self.assertEqual(select([a,b],8),(1,0))
        self.assertEqual(select([a,b],8,True),(0,1))
        self.assertEqual(select([a,b],0),(0,0))

    def test_negative_npv(self):
        a=[{"capex_cop":0,"npv_cop":0},{"capex_cop":1,"npv_cop":-5}]
        self.assertEqual(select([a],10),(0,))

    def test_invalid(self):
        with self.assertRaises(ValueError):
            select([],10)

    def test_pipeline(self):
        r=experiment()
        self.assertEqual(r["combinations"],343)
        for budget,v in r["budgets"].items():
            self.assertGreaterEqual(v["calibration_npv_pooled"]+1e-6,v["calibration_npv_equal"])
            for strategy in ("equal","pooled"):
                c=v[strategy]
                self.assertLessEqual(c["capex_cop"],int(budget))
                self.assertAlmostEqual(c["savings_cop"],c["baseline_cop"]-c["bill_cop"],places=4)
                self.assertEqual(len(c["clients"]),3)


if __name__=="__main__":
    unittest.main()
