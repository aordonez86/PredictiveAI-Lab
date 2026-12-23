import os
import unittest
from conformance import audit,schema_from_file
from evaluate_v11 import case

class ConformanceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schema=schema_from_file(os.environ['CAP_SCHEMA'])
    def test_valid_chain(self):
        messages,expected=case(10,'clean_chain');self.assertEqual(audit(messages,self.schema),expected)
    def test_invalid_fields_and_lifecycle(self):
        for family in ('enum','order','extra','duplicate_element','scope_metadata','missing_severity','bad_reference','cancelled_reference'):
            with self.subTest(family=family):
                messages,expected=case(10,family);self.assertEqual(audit(messages,self.schema),expected)
    def test_xml_rejects_dtd(self):
        self.assertEqual(audit(['<!DOCTYPE x><x/>'],self.schema),['xml'])
