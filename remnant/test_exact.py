import unittest
from exact_benchmark import exact,small_cases
from benchmark import verify
class TestExact(unittest.TestCase):
    def test_exact_layouts_are_valid_and_repeatable(self):
        for instance in small_cases(9,3):
            first=exact(instance);self.assertEqual(first,exact(instance));verify(instance,first);self.assertGreaterEqual(first["rows"],first["lower_bound"])
if __name__=="__main__":unittest.main()
