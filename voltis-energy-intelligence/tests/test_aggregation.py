import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from aggregation import game, shapley, audit, max_min_core, experiment, minimum_fee


class AggregationTests(unittest.TestCase):
    def test_additive_game(self):
        np.testing.assert_allclose(shapley({0:0,1:10,2:20,3:30},2),[10,20])

    def test_symmetry(self):
        np.testing.assert_allclose(shapley({0:0,1:0,2:0,3:12},2),[6,6])

    def test_core_and_efficiency(self):
        values={0:0,1:2,2:3,3:10}
        x=max_min_core(values,2)
        self.assertTrue(audit(values,x,2)["in_core"])
        self.assertFalse(audit(values,[0,10],2)["in_core"])
        self.assertFalse(audit(values,[10,10],2)["efficient"])

    def test_empty_core(self):
        values={0:0,1:0,2:0,3:8,4:0,5:8,6:8,7:10}
        self.assertFalse(audit(values,max_min_core(values,3),3)["in_core"])

    def test_contract(self):
        gross,net=game([200,200],.2)
        self.assertEqual(gross[1],0)
        self.assertEqual(gross[3],16000)
        self.assertEqual(net[3],12800)
        with self.assertRaises(ValueError):
            game([1,-1],.2)

    def test_minimum_fee(self):
        periods=[[400,400,400],[300,300,300]]
        self.assertAlmostEqual(minimum_fee(periods,1.),21000/(900*125))
        self.assertIsNone(minimum_fee([[1,1,1]],1.))

    def test_report(self):
        r=experiment()
        self.assertEqual(r["test_periods"],120)
        for cases in r["scenarios"].values():
            for c in cases.values():
                e=c["example"]
                self.assertAlmostEqual(e["client_net_cop"]+e["revenue_cop"],e["gross_cop"],places=4)
                for a in e["allocations"].values():
                    self.assertAlmostEqual(sum(a["values"]),e["client_net_cop"],places=4)
                self.assertGreaterEqual(e["allocations"]["max_min"]["minimum_slack_cop"]+1e-5,
                                        e["allocations"]["shapley"]["minimum_slack_cop"])


if __name__=="__main__":
    unittest.main()
