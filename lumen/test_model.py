import unittest
from model import generate,greedy,optimize,fairness_policy,validate,metrics
class TestLumen(unittest.TestCase):
    def test_capacity_eligibility_and_repeatability(self):
        students,capacities=generate(86);first=fairness_policy(students,capacities);self.assertEqual(first,fairness_policy(students,capacities));validate(students,capacities,first[0])
    def test_optimizer_reaches_at_least_greedy_coverage(self):
        for seed in range(5):
            students,capacities=generate(seed);fifo=greedy(students,capacities,range(len(students)));optimal,_=optimize(students,capacities);self.assertGreaterEqual(len(optimal),len(fifo));validate(students,capacities,optimal)
    def test_metrics_bounded(self):
        students,capacities=generate(9);assignments,_,_,report=fairness_policy(students,capacities)
        for key in ("coverage","group_gap"):self.assertGreaterEqual(report[key],0);self.assertLessEqual(report[key],1)
if __name__=="__main__":unittest.main()
