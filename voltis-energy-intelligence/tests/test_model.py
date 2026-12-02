import unittest
import numpy as np
from src.model import (BASELINE, JOBS, LIMIT, PRICE, features, job_load, load_data, optimize, run)


class TestModel(unittest.TestCase):
    def test_data(self):
        meta, dates, y = load_data()
        self.assertEqual(meta["raw_rows"], 19735)
        self.assertEqual(y.shape, (136, 24))

    def test_no_future_features(self):
        _, dates, y = load_data()
        changed = y.copy()
        changed[10:] = 10000
        np.testing.assert_array_equal(features(dates, y, 10), features(dates, changed, 10))

    def test_energy_conservation(self):
        self.assertAlmostEqual(job_load(BASELINE).sum(), sum(p*d for p,d in JOBS))
        self.assertAlmostEqual(job_load((22,21)).sum(), 2.4)

    def test_invalid_window(self):
        with self.assertRaises(ValueError):
            job_load((6, 18))

    def test_optimal(self):
        base = np.zeros(24)
        starts = optimize(base)
        self.assertAlmostEqual(PRICE @ job_load(starts), 550*1.2+0.4*(1100+550+550))
        self.assertLessEqual(max(base+job_load(starts)), LIMIT)

    def test_infeasible(self):
        self.assertIsNone(optimize(np.full(24, 3)))

    def test_pipeline(self):
        r = run()
        self.assertEqual(r["split"]["test"], 28)
        for day in r["days"]:
            self.assertAlmostEqual(sum(day["baseline"]), sum(day["optimized"]))
            if day["feasible"]:
                self.assertLessEqual(max(np.array(day["upper"])+day["optimized"]), LIMIT+1e-9)


if __name__ == "__main__":
    unittest.main()
