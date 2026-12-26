"""Offline verifier for a deliberately restricted, signed provenance profile."""
import hashlib
import json
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

FIELDS = {"artifact_sha256","builder","source","revision","build_type"}
POLICY = {"builder":"demo-builder","source":"https://example.invalid/civil-package",
          "revision":"demo-revision-1","build_type":"demo-build-v1"}


def canonical(claim):
    if not isinstance(claim,dict) or set(claim)!=FIELDS or any(
            not isinstance(v,str) or not v or len(v)>2048 for v in claim.values()):
        raise ValueError("Invalid restricted claim")
    digest=claim["artifact_sha256"]
    if len(digest)!=64 or any(c not in "0123456789abcdef" for c in digest):
        raise ValueError("Invalid digest")
    return json.dumps(claim, sort_keys=True, separators=(",",":"), ensure_ascii=True).encode()


def verify(artifact, claim, signature, trusted_key, policy):
    if set(policy)!=FIELDS-{"artifact_sha256"}:
        raise ValueError("Incomplete trust policy")
    try:
        payload=canonical(claim)
        trusted_key.verify(signature,payload)
    except (ValueError,TypeError,InvalidSignature):
        return "invalid_signature_or_claim"
    if hashlib.sha256(artifact).hexdigest()!=claim["artifact_sha256"]:
        return "digest_mismatch"
    if any(claim[k]!=v for k,v in policy.items()):
        return "policy_mismatch"
    return "accepted"


def fixture(index,kind,key,other):
    artifact=f"synthetic artifact {index}".encode()
    claim={"artifact_sha256":hashlib.sha256(artifact).hexdigest(),**POLICY}
    if kind=="wrong_builder":
        claim["builder"]="unapproved-demo"
    elif kind=="wrong_revision":
        claim["revision"]="other-demo"
    signature=(other if kind=="untrusted_signer" else key).sign(canonical(claim))
    if kind=="changed_artifact":
        artifact+=b" modified"
    elif kind=="changed_claim":
        claim["source"]="https://example.invalid/other"
    return artifact,claim,signature


def evaluate():
    key=Ed25519PrivateKey.generate()
    other=Ed25519PrivateKey.generate()
    outcomes=[]
    for kind in ("clean","wrong_builder","wrong_revision","untrusted_signer","changed_artifact","changed_claim"):
        decisions={}
        baseline_accepted=0
        for i in range(50):
            artifact,claim,sig=fixture(i,kind,key,other)
            decision=verify(artifact,claim,sig,key.public_key(),POLICY)
            decisions[decision]=decisions.get(decision,0)+1
            baseline_accepted+=hashlib.sha256(artifact).hexdigest()==claim["artifact_sha256"]
        outcomes.append({"case":kind,"cases":50,"decisions":decisions,
                         "digest_only_accepted":baseline_accepted})
    return {"evidence":"synthetic signed artifacts; ephemeral demonstration keys","cases":300,
            "outcomes":outcomes}


if __name__=="__main__":
    Path("results.json").write_text(json.dumps(evaluate(),indent=2)+"\n")
