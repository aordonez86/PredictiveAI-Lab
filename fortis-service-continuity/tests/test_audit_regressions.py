import unittest
from fortis import metrics
class AuditTest(unittest.TestCase):
    def test_undefined_service_ratio(self):
        with self.assertRaises(ValueError): metrics([])
        with self.assertRaises(ValueError): metrics([{"demand":0}])
