import unittest
from provis import scenario,simulate,summarize

class ProvisTests(unittest.TestCase):
    def test_determinism(self):self.assertEqual(scenario(4),scenario(4))
    def test_stock_balance(self):
        r=simulate(scenario(5,True),'FEFO',30,40)
        self.assertEqual(r['served']+r['expired']+r['ending'],50+r['ordered'])
        self.assertEqual(r['served']+r['unmet'],r['demand'])
    def test_zero_demand_expiry(self):
        r=simulate(((0,)*60,(2,)*60,(10,)*60),'FEFO',0,0)
        self.assertEqual(r['expired'],50);self.assertEqual(r['served'],0)
    def test_expiry_order_matters(self):
        case=((4,)*60,(2,)*60,(10,)*60)
        self.assertLess(simulate(case,'FEFO',0,0)['expired'],simulate(case,'FIFO',0,0)['expired'])
    def test_bounded_fill(self):
        r=summarize([simulate(scenario(6),'FIFO',30,40)])
        self.assertTrue(0<=r['fill_rate']<=1)

if __name__=='__main__':unittest.main()
