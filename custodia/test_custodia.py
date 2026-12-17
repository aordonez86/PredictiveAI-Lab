import unittest
from custodia import messages,split,redact,rules
class TestCustodia(unittest.TestCase):
    def test_dataset_and_group_split(self):
        rows=messages();self.assertEqual(len(rows),1000);train,test=split(rows);self.assertTrue({r.family for r in train}.isdisjoint({r.family for r in test}));self.assertEqual(len(test),300)
    def test_redaction_and_signals(self):
        clean=redact("visite https://example.test escriba a x@y.test código 123456");self.assertNotIn("example",clean);self.assertNotIn("123456",clean);self.assertIn("secret",rules(clean));self.assertIn("link",rules(clean))
    def test_repeatability(self):self.assertEqual(messages(),messages())
if __name__=="__main__":unittest.main()
