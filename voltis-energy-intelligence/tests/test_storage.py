import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from storage import greedy, oracle, solar_profile, finance, experiment


class StorageTests(unittest.TestCase):
    def test_solar(self):
        self.assertAlmostEqual(solar_profile(1,1).sum(),4)
        self.assertTrue(np.all(solar_profile(1,1)[:6]==0))

    def test_balance(self):
        load=np.array([0.,2.,1.])
        pv=np.array([2.,0.,0.])
        flow=greedy(load,pv,2)
        np.testing.assert_allclose(load,flow["grid"]+flow["direct"]+flow["discharge"])
        np.testing.assert_allclose(pv,flow["direct"]+flow["charge"]+flow["curtailment"])
        np.testing.assert_allclose(np.diff(np.r_[0,flow["soc"]]),.95*flow["charge"]-flow["discharge"]/.95)
        self.assertLessEqual(max(flow["soc"]),2)
        self.assertGreaterEqual(min(flow["soc"]),-1e-9)

    def test_no_storage(self):
        flow=greedy([2,1],[1,2],0)
        np.testing.assert_allclose(flow["grid"],[1,0])
        np.testing.assert_allclose(flow["curtailment"],[0,1])

    def test_oracle(self):
        load=np.array([0.,1.,1.])
        pv=np.array([1.,0.,0.])
        price=np.array([1.,1.,10.])
        g=greedy(load,pv,1)
        o=oracle(load,pv,price,1)
        self.assertLessEqual(o["grid"]@price,g["grid"]@price)
        self.assertAlmostEqual(o["soc"][-1],0)

    def test_finance(self):
        f=finance(0,28,1,0)
        self.assertIsNone(f["simple_payback_years"])
        self.assertLess(f["npv_cop"],0)

    def test_invalid(self):
        with self.assertRaises(ValueError):
            greedy([1],[1],-1)

    def test_pipeline(self):
        result=experiment()
        self.assertEqual(len(result["configs"]),12)
        for c in result["configs"]:
            self.assertLessEqual(c["oracle"]["bill_cop"],c["causal"]["bill_cop"]+1e-5)

if __name__=="__main__":
    unittest.main()
