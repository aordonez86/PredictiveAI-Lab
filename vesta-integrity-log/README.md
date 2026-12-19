# VESTA

VESTA is a local tamper-evident event log for anonymous civil-sensor evidence. It provides deterministic event serialization, domain-separated SHA-256 Merkle trees, inclusion and consistency proofs, and Ed25519-signed checkpoints.

The project detects changes to recorded evidence. It does not establish that a sensor observation was accurate, prevent an operator from omitting an event before submission or replace a governed evidence-management system.

## Capabilities

- Validates a bounded event contract and rejects duplicate identifiers.
- Serializes JSON deterministically before hashing.
- Uses `0x00` leaf and `0x01` node domain separation.
- Generates and verifies logarithmic Merkle inclusion proofs.
- Generates and verifies append-only consistency proofs for every historical prefix.
- Signs checkpoints with Ed25519 through the maintained `cryptography` package.
- Supports key identifiers so verifiers can retain public keys across rotations.

## Quick start

```bash
cd vesta-integrity-log
python -m pip install -r requirements.txt
python -m unittest -v
python evaluate.py
python vesta.py fixtures/synthetic_events.json --output vesta-bundle.json
```

Open `index.html` to review the committed synthetic experiment.

## Evidence contract

The fixture contains aggregate, anonymous and fictional outputs modelled after the civil defensive-sensing track. Raw audio, precise locations, personal identifiers and operational instructions are outside the schema.

The CLI uses a deterministic, publicly derivable demonstration key so that its output is reproducible. That key provides no secrecy and must never protect real evidence. Production deployments must load protected keys from an approved key-management service and define rotation, revocation, witness and retention procedures.

## Security properties

Given an authentic signed checkpoint, a verifier can test whether an event belongs to the committed tree and whether a later tree consistently extends an earlier one. A changed event produces a different leaf hash. A changed checkpoint invalidates its signature.

VESTA does not implement its own signature primitive. Ed25519 is supplied by `cryptography`. The Merkle construction follows the domain-separation and tree-shape conventions used by Certificate Transparency.

## Limitations

- A single log can present inconsistent views unless independent witnesses compare checkpoints.
- Signed checkpoints authenticate the log state, not the truth of an event.
- System time and event identity need external governance.
- Ed25519 is the implemented baseline. Post-quantum signatures require a separately validated provider and migration protocol.
- The committed benchmark is synthetic and is not a field deployment.

See `docs/PROTOCOL.md`, `docs/THREAT_MODEL.md` and `sources.json`.
