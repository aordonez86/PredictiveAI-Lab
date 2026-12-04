import sys
import unittest
from pathlib import Path
import importlib.util
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))


@unittest.skipUnless(importlib.util.find_spec("torch"),"Optional neural dependencies not installed")
class NeuralTests(unittest.TestCase):
    def test_shape_and_gradient(self):
        import torch
        from advanced import UNet,loss
        torch.set_num_threads(1)
        m=UNet()
        x=torch.rand(2,3,112,112);y=torch.zeros(2,1,112,112)
        z=m(x);self.assertEqual(tuple(z.shape),tuple(y.shape))
        l=loss(z,y);l.backward()
        self.assertTrue(torch.isfinite(l))
        self.assertTrue(any(p.grad is not None for p in m.parameters()))

    def test_inference_and_patch(self):
        from advanced import UNet,predict,patch_fit,patch_predict
        x=np.random.default_rng(1).integers(0,255,(2,3,112,112),dtype=np.uint8)
        m=UNet()
        p,v=predict(m,x,passes=3)
        self.assertEqual(p.shape,(2,112,112))
        self.assertTrue((v>=0).all())
        self.assertFalse(m.training)
        q=patch_predict(x,patch_fit(x,[{"class":0},{"class":1}]))
        self.assertEqual(q.shape,p.shape)
        self.assertTrue(((q>=0)&(q<=1)).all())

if __name__=="__main__":unittest.main()
