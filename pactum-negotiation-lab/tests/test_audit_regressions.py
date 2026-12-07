import unittest
from train import train,evaluate
from negotiation import generate,fixed
class AuditTest(unittest.TestCase):
    def test_iterator_and_invalid_count(self):
        scenarios=generate(11,10)
        self.assertEqual(evaluate(fixed,scenarios),evaluate(fixed,iter(scenarios)))
        with self.assertRaises(ValueError): train(0)
        with self.assertRaises(ValueError): evaluate(fixed,[])
