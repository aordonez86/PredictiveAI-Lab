import random
import unittest
from privata import Budget, evaluate, laplace, release_synthetic_count

class PrivacyTests(unittest.TestCase):
    def test_budget(self):
        b=Budget(1000000)
        for _ in range(4):
            self.assertEqual(b.reserve(250000),.25)
        with self.assertRaises(ValueError):
            b.reserve(1)
        self.assertEqual(b.spent,1000000)

    def test_invalid_cost(self):
        for cost in (0,-1,True,2.5):
            with self.assertRaises(ValueError):
                Budget(10).reserve(cost)

    def test_invalid_count(self):
        b=Budget(10)
        with self.assertRaises(ValueError):
            release_synthetic_count(-1,1,b,random.Random(1))
        self.assertEqual(b.spent,0)

    def test_invalid_epsilon(self):
        for e in (0,-1,float("inf"),float("nan")):
            with self.assertRaises(ValueError):
                laplace(random.Random(1),e)

    def test_reproducible(self):
        self.assertEqual(evaluate(),evaluate())

    def test_utility(self):
        for row in evaluate()["scenarios"]:
            self.assertLess(abs(row["mae"]/row["expected_mae"]-1),.05)
            self.assertLess(abs(row["empirical_sd"]/row["expected_sd"]-1),.05)
