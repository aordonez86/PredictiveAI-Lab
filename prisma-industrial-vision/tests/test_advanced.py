import sys
import unittest
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from economics import policy,cost,evaluate_costs,weighted_cost
from spc import limit,experiment
from calibration import calibration_summary


class DecisionTests(unittest.TestCase):
    def test_policy_boundaries(self):
        np.testing.assert_array_equal(policy(np.array([.1,.3,.8]),.3,.8),[0,2,1])

    def test_cost_accounting(self):
        r=cost(np.array([.1,.8,.5]),np.array([True,False,True]),.2,.7,20,5,2)
        self.assertEqual(r["total_cop"],27)
        self.assertEqual(r["reviews"],1)

    def test_binary_no_review(self):
        r=evaluate_costs(np.array([.1,.9]),np.array([False,True]),np.array([.1,.9]),np.array([False,True]))
        self.assertTrue(all(x["binary_policy"]["reviews"]==0 for x in r))

    def test_prevalence_weighting(self):
        r=weighted_cost(np.array([.1,.1]),np.array([False,True]),.2,.7,20000,5000,2000,.02)
        self.assertAlmostEqual(r["expected_cop_per_item"],400)
        self.assertEqual(r["false_negative_rate"],1)

    def test_calibration_bins(self):
        r=calibration_summary(np.array([.1,.2,.8,.9]),np.array([False,False,True,True]),resamples=20)
        self.assertEqual(sum(b["n"] for b in r["reliability_bins"]),4)
        self.assertAlmostEqual(r["calibrated_auc"],1)

    def test_spc_exact_bound(self):
        r=experiment()
        self.assertLessEqual(r["cases"][0]["exact_alarm_rate"],r["alpha"])
        self.assertGreater(r["cases"][-1]["exact_alarm_rate"],r["cases"][0]["exact_alarm_rate"])
        with self.assertRaises(ValueError):limit(0,.02,.01)


if __name__=="__main__":unittest.main()
