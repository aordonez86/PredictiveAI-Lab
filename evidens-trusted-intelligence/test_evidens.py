import unittest
from dataclasses import replace
from evidens import verify,normalize,retrieve,load_public
from evaluate import fixtures,evaluate

class EvidensTests(unittest.TestCase):
    def test_all_fixtures(self):
        for label,claim,records in fixtures():self.assertEqual(verify(claim,records),label)
    def test_units(self):self.assertEqual(normalize('1','m'),normalize('100','cm'))
    def test_invalid_value(self):
        with self.assertRaises(ValueError):normalize('NaN','m')
    def test_duplicate_ids(self):
        _,claim,records=next(fixtures())
        with self.assertRaises(ValueError):verify(claim,records+[records[0]])
    def test_retrieval(self):self.assertIn('ungrd-guide-year',retrieve('UNGRD community risk guide publication year',load_public(),2))
    def test_public_examples(self):self.assertEqual([r['verdict'] for r in evaluate()['public_demonstrations']],['supported','contradicted','citation_mismatch'])

if __name__=='__main__':unittest.main()
