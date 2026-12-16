import unittest
from benchmark import STRATEGIES,generate,run,verify
class TestBenchmark(unittest.TestCase):
    def test_all_strategies_preserve_every_piece(self):
        for instance in generate(19,4):
            for strategy in STRATEGIES:
                result=run("./pack",instance,strategy);verify(instance,result);self.assertGreaterEqual(result["rows"],result["lower_bound"])
    def test_repeatable(self):
        instance=generate(7,1)[0];self.assertEqual(run("./pack",instance,"local"),run("./pack",instance,"local"))
if __name__=="__main__":unittest.main()
