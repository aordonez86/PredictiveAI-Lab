import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from pilot import analyze,synthetic_rows,kappa,confusion,zero_failure_n,validate


class PilotTests(unittest.TestCase):
    def test_kappa(self):
        self.assertEqual(kappa([0,1],[0,1])["kappa"],1)
        self.assertIsNone(kappa([1,1],[1,1])["kappa"])

    def test_confusion(self):
        x=confusion([1,1,0,0],[1,0,1,0])
        self.assertEqual((x["tp"],x["fn"],x["fp"],x["tn"]),(1,1,1,1))
        self.assertIsNone(confusion([0,0],[0,1])["fnr"])

    def test_sample_size(self):
        self.assertEqual(zero_failure_n(.05),59)
        self.assertLessEqual(.95**59,.05)

    def test_validation(self):
        r=synthetic_rows()
        with self.assertRaises(ValueError):validate([r[0],r[0]])
        a=dict(r[0],manual_seconds="nan")
        with self.assertRaises(ValueError):validate([a])

    def test_reproducible(self):
        a=analyze(synthetic_rows(),True)
        self.assertEqual(a,analyze(synthetic_rows(),True))
        self.assertEqual(a["groups"],60)
        self.assertEqual(a["n"],240)
        self.assertEqual(sum(a["manual"][k] for k in ("tp","tn","fp","fn")),240)


if __name__=="__main__":unittest.main()
