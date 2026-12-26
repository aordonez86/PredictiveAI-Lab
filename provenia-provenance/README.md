# PROVENIA — Software Provenance Assurance

Offline research verifier for civil software artifact provenance. It checks a restricted canonical JSON claim, Ed25519 signature under an independently provided trusted public key, SHA-256 artifact digest and an explicit builder/source/revision/build-type policy.

## Reproduction

Python 3.12, dependencies pinned in requirements.txt.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python provenia.py
python ../scripts/render_assurance_labs.py provenia-provenance
```

Open index.html. The public function verify(artifact, claim, signature, trusted_key, policy) accepts bytes and a cryptography Ed25519 public-key object. The policy must supply all four expectation fields. The experiment uses ephemeral generated signing keys exclusively in memory; no keys or signatures are persisted. All artifact bytes and identities are fictional.

## Evaluation

Six paired families of 50 synthetic artifacts each: correct claim, wrong builder, wrong revision, untrusted signer, modified bytes, and modified claim. The baseline checks just the artifact digest. Report acceptance and rejection reasons. The experiment audits a deliberately constructed profile and cannot establish real-world false acceptance rates.

Source: [SLSA 1.2 artifact verification](https://slsa.dev/spec/v1.2/verifying-artifacts) and [build provenance](https://slsa.dev/spec/v1.2/build-provenance). This is an educational restricted format inspired by those expectations, rather than a complete in-toto/DSSE/SLSA implementation. No certification, network trust discovery, key lifecycle or transparency log validation. Public key and policy must be established independently. Original synthetic data; repository license applies to code; cryptography retains its own upstream license.
