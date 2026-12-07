import os
import subprocess
import unittest
import numpy as np
from qubit.portfolio import instance,landscape,exact,local_search
from qubit.quantum import probabilities,readout_noise
from qubit.amplitude import option_tree,qae_distribution,experiment

class Tests(unittest.TestCase):
    def test_classical_reference(self):
        for n in (6,8,10,12):
            for seed in (31,32,33):
                mu,cov,k=instance(n,seed)
                c,e,f=landscape(mu,cov,k)
                i=exact(c,f)
                self.assertTrue(f[np.argmin(e)])
                self.assertAlmostEqual(c[i],c[f].min())
                self.assertGreaterEqual(c[local_search(c,n,k,seed)],c[i]-1e-12)
                binary=os.environ.get("QUBIT_BINARY")
                if binary:
                    data=f"{n} {k}\n"+" ".join(map(str,mu))+"\n"+" ".join(map(str,cov.ravel()))
                    state,cost=subprocess.check_output([binary],input=data,text=True).split()
                    self.assertTrue(f[int(state)])
                    self.assertAlmostEqual(float(cost),c[i],places=12)

    def test_invalid_covariance(self):
        with self.assertRaises(ValueError):landscape([.1,.2],[[1,2],[2,1]],1)

    def test_quantum_normalization_and_budget(self):
        c,e,f=landscape(*instance(6,31))
        for kind in ('x','xy'):
            p=probabilities([.2,.3,.4,.5],e,f,6,kind)
            self.assertAlmostEqual(p.sum(),1)
            if kind=='xy':self.assertAlmostEqual(p[f].sum(),1)
            noisy=readout_noise(p,6,.05)
            self.assertAlmostEqual(noisy.sum(),1)
            self.assertTrue((noisy>=0).all())

    def test_phase_estimation(self):
        for a in (0,.5,1):
            p=qae_distribution(a,5)
            self.assertAlmostEqual(p.sum(),1)
            estimates=np.sin(np.pi*np.arange(32)/32)**2
            self.assertAlmostEqual(float(p@estimates),a)
        p,payoff,discount=option_tree()
        self.assertAlmostEqual(p.sum(),1)
        self.assertAlmostEqual(float(p@payoff*discount),experiment()['reference_price'])

if __name__=='__main__':unittest.main()
