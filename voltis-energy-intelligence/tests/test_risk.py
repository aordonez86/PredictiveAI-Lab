import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"src"))
from risk import assess, choose, experiment, scenarios, tail_mean
from model import job_load, PRICE


class RiskTests(unittest.TestCase):
    def test_fractional_tail(self):
        self.assertAlmostEqual(tail_mean([1,2,3,4,5],.7),(5+.5*4)/1.5)

    def test_scenarios_clip(self):
        self.assertTrue((scenarios(np.zeros(24),-np.ones((2,24)))==0).all())

    def test_reject_invalid(self):
        with self.assertRaises(ValueError):
            choose(np.zeros(24),np.zeros((1,24)),-1)
        with self.assertRaises(ValueError):
            scenarios(np.zeros(23),np.zeros((1,24)))

    def test_zero_penalty_optimal_bill(self):
        choice = choose(np.zeros(24),np.zeros((2,24)),0)
        self.assertAlmostEqual(PRICE @ job_load(choice),1540)

    def test_excess_units(self):
        result = assess(np.ones(24)*3,(22,21))
        self.assertAlmostEqual(result["excess_kwh"],26.4)

    def test_pipeline(self):
        report = experiment()
        self.assertEqual(report["test_days"],28)
        self.assertEqual(report["calibration_days"],27)
        self.assertEqual(report["candidate_count"],240)
        for day in report["days"]:
            for r in day["policies"].values():
                self.assertAlmostEqual(job_load(tuple(r["starts"])).sum(),2.4)

if __name__ == "__main__":
    unittest.main()
