import unittest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from provenia import canonical, evaluate, fixture, POLICY, verify

class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.key=Ed25519PrivateKey.generate()
        self.other=Ed25519PrivateKey.generate()

    def check(self, kind):
        a,c,s=fixture(0,kind,self.key,self.other)
        return verify(a,c,s,self.key.public_key(),POLICY)

    def test_clean(self):
        self.assertEqual(self.check("clean"),"accepted")

    def test_digest(self):
        self.assertEqual(self.check("changed_artifact"),"digest_mismatch")

    def test_signature(self):
        for case in ("changed_claim","untrusted_signer"):
            self.assertEqual(self.check(case),"invalid_signature_or_claim")

    def test_policy(self):
        for case in ("wrong_builder","wrong_revision"):
            self.assertEqual(self.check(case),"policy_mismatch")

    def test_extra_field(self):
        _,claim,_=fixture(0,"clean",self.key,self.other)
        claim["extra"]="value"
        with self.assertRaises(ValueError):
            canonical(claim)

    def test_incomplete_policy(self):
        a,c,s=fixture(0,"clean",self.key,self.other)
        with self.assertRaises(ValueError):
            verify(a,c,s,self.key.public_key(),{})

    def test_experiment(self):
        cases=evaluate()["outcomes"]
        self.assertEqual(cases[0]["decisions"],{"accepted":50})
        self.assertTrue(all("accepted" not in c["decisions"] for c in cases[1:]))
