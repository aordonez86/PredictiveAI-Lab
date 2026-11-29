import unittest
from negotiation import Scenario, generate, utilities, accepts, feasible, play, nash_offer, frontier, fixed, concession
from train import train, evaluate

class NegotiationTests(unittest.TestCase):
    def test_accounting(self):
        self.assertEqual(utilities(Scenario(70,125,1,10),(100,7)),(23,21))

    def test_rejection_and_deadline(self):
        s=Scenario(70,100,0,10)
        self.assertFalse(accepts(s,(100,14),0))
        self.assertTrue(accepts(s,(100,14),3))
        self.assertEqual(play(s,lambda c,t:(100,14)),(30,0,True,4,(100,14)))

    def test_walk_and_invalid_offer(self):
        s=Scenario(90,100,0,10)
        self.assertEqual(play(s,lambda c,t:None),(0,0,False,1,None))
        with self.assertRaises(ValueError):
            play(s,lambda c,t:(60,3))

    def test_nash(self):
        s=Scenario(70,125,1,10)
        a=nash_offer(s)
        p,q=utilities(s,a)
        self.assertGreaterEqual(p,0)
        self.assertGreaterEqual(q,0)
        self.assertIn((p,q),frontier(s))
        for b in feasible(s.cost)[:-1]:
            x,y=utilities(s,b)
            if y>=0:
                self.assertGreaterEqual(p*q,x*y)

    def test_no_surplus(self):
        s=Scenario(90,75,3,5)
        self.assertIsNone(nash_offer(s))
        self.assertEqual(frontier(s),{(0,0)})

    def test_seed_and_policy(self):
        self.assertEqual(generate(5,5),generate(5,5))
        policy=train(200,5)
        self.assertEqual(policy,train(200,5))
        for c,actions in policy.items():
            self.assertTrue(all(a in feasible(int(c)) for a in actions))
        m,_=evaluate(lambda c,t:policy[str(c)][t],generate(6,50))
        self.assertTrue(0<=m['agreement_rate']<=1)
        self.assertAlmostEqual(m['seller_mean']+m['buyer_mean'],m['joint_surplus'])

    def test_baselines_feasible(self):
        for cost in (50,70,90):
            for t in range(4):
                self.assertIn(fixed(cost,t),feasible(cost))
                self.assertIn(concession(cost,t),feasible(cost))

if __name__=='__main__':
    unittest.main()
