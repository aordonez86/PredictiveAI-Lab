"""Integration checks of the C++ extension through normal Python calls."""
import math
import random
import unittest
import axiom_native as engine


class BindingTests(unittest.TestCase):
    def test_option_parity(self):
        p=engine.black_scholes(engine.Option(100,100,.05,.2,1))
        self.assertAlmostEqual(p.call,10.450583572,places=8)
        self.assertAlmostEqual(p.call-p.put,100-100*math.exp(-.05),places=10)

    def test_parallel(self):
        rng=random.Random(22)
        z=[rng.gauss(0,1) for _ in range(50000)]
        market=engine.Market(100,.05,.2,1)
        serial=engine.sample(market,z,True)
        parallel=engine.parallel_sample(market,z,True,4)
        self.assertAlmostEqual(serial.mean,parallel.mean,places=9)
        self.assertAlmostEqual(serial.se,parallel.se,places=10)
        self.assertEqual(parallel.paths,100000)
        self.assertEqual(parallel.mean,engine.parallel_sample(market,z,True,2).mean)

    def test_portfolio(self):
        cov=[[.04,.01,0],[.01,.09,.02],[0,.02,.16]]
        scenarios=engine.returns([.04,.06,.08],cov,1,1000,42)
        weights=engine.min_cvar(scenarios,.95,-1)
        self.assertAlmostEqual(sum(weights),1)
        r=engine.risk(scenarios,weights,.95)
        self.assertGreaterEqual(r.cvar,r.var)
        with self.assertRaises(ValueError):engine.risk(scenarios,[.5,.5,.5],.95)


if __name__=="__main__":unittest.main()
