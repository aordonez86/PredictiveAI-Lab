import unittest
from thermis import generate_series
from residual import residual_features,fit_reference,trace,evaluate_traces,average_precision

class ResidualTests(unittest.TestCase):
    def test_future_independence(self):
        s=generate_series(1,'G1',17,'resistance_growth')
        self.assertEqual(residual_features(s,60),residual_features(s.prefix(60),60))
    def test_prefix_trace(self):
        s=generate_series(1,'G1',17)
        model=fit_reference([s])
        self.assertEqual(trace(s,model)[:3],trace(s.prefix(60),model))
    def test_delay_is_relative_to_onset(self):
        s=generate_series(1,'G1',17,'resistance_growth')
        m=evaluate_traces([s],[[(s.onset+3,2.)]],1.)
        self.assertEqual(m['median_post_onset_delay_samples'],2)

    def test_average_precision_ties(self):
        self.assertEqual(average_precision([1,0],[1.,1.]),.5)
