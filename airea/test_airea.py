import unittest
from airea import stations,synthetic_measurements,estimate,routes,exposure,distance_km
class TestAirea(unittest.TestCase):
    def setUp(self):self.rows=stations();self.data=synthetic_measurements(self.rows)
    def test_schema_and_reproducibility(self):
        self.assertEqual(len(self.rows),5);self.assertEqual(len(self.data),120);self.assertEqual(self.data,synthetic_measurements(self.rows));self.assertTrue(all(x["synthetic"] for x in self.data))
    def test_distance_and_interpolation(self):
        self.assertEqual(distance_km((4.7,-74.1),(4.7,-74.1)),0);value=estimate((4.72,-74.08),12,self.rows,self.data);self.assertGreater(value["pm25"],0);self.assertGreater(value["nearest_km"],0)
    def test_route_metrics_are_positive(self):
        for points in routes().values():
            report=exposure(points,7,self.rows,self.data);self.assertTrue(all(value>0 for value in report.values()))
if __name__=="__main__":unittest.main()
