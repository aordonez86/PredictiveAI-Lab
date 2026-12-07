import unittest
from aegis import evaluate,generate
class AuditTest(unittest.TestCase):
    def test_invalid_evaluation(self):
        with self.assertRaises(ValueError): evaluate([],0.5)
        with self.assertRaises(ValueError): evaluate(generate(1,2),1.1)
        self.assertEqual(evaluate(generate(1,2),0.5)["n"],2)
