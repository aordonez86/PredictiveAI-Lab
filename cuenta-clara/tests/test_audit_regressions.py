import unittest
import json
from evaluate import parse
class AuditTest(unittest.TestCase):
    def test_conflicting_full_numbers(self):
        a={"fecha":"2026-01-01","n_mero":"1234","sorteo":"1"}
        b={**a,"n_mero":"4324"}
        with self.assertRaisesRegex(ValueError,"Conflicting duplicate"):
            parse(json.dumps([a,b]))
