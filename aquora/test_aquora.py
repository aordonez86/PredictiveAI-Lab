import unittest
from aquora import generate,evaluate,CALIBRATION,END
class TestAquora(unittest.TestCase):
    def test_temporal_split_and_labels(self):
        flow,events,truth=generate(100);self.assertEqual(len(flow),END);self.assertGreaterEqual(min(truth),CALIBRATION);self.assertEqual(len(truth),sum(event["duration"] for event in events))
    def test_repeatable_and_bounded_metrics(self):
        first=evaluate(101);self.assertEqual(first,evaluate(101))
        for row in first[0]:
            for metric in ("precision","recall","event_recall"):self.assertLessEqual(row[metric],1);self.assertGreaterEqual(row[metric],0)
        self.assertGreater(first[1]["coverage"],0);self.assertLessEqual(first[1]["coverage"],1)
if __name__=="__main__":unittest.main()
