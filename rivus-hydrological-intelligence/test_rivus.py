import unittest
from datetime import datetime,timedelta
from rivus import examples, split, conformal_radius, load_data, metrics

class RivusTests(unittest.TestCase):
    def test_snapshot(self):
        self.assertGreater(len(load_data()),1000)
    def test_gap(self):
        d=datetime(2025,1,1); x={d+timedelta(hours=i):i for i in range(18)}
        self.assertEqual(len(examples(x)),1)
        del x[d+timedelta(hours=2)]
        self.assertEqual(examples(x),[])
    def test_boundaries(self):
        train,cal,test=split(examples(load_data()))
        self.assertLess(train[-1][1],cal[0][0]); self.assertLess(cal[-1][1],test[0][0])
    def test_order_statistic(self):
        self.assertEqual(conformal_radius(list(range(1,20))),18)
    def test_interval(self):
        r=(None,None,None,1.,2.)
        self.assertEqual(metrics([r],[(2.,3.,4.)])['coverage'],1.)

if __name__=='__main__':unittest.main()
