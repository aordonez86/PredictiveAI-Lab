"""Tamper-evident event log with Merkle proofs and signed checkpoints."""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable, Sequence

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


REQUIRED_EVENT_FIELDS = {
    "event_id", "occurred_at", "recorded_at", "source_system",
    "event_type", "evidence_label", "payload",
}
EVIDENCE_LABELS = {"synthetic", "public_aggregate", "user_provided"}


def canonical_json(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def validate_event(event: dict[str, Any]) -> None:
    missing = REQUIRED_EVENT_FIELDS - event.keys()
    if missing:
        raise ValueError(f"event is missing fields: {sorted(missing)}")
    if event["evidence_label"] not in EVIDENCE_LABELS:
        raise ValueError(f"unsupported evidence label: {event['evidence_label']}")
    for field in ("event_id", "source_system", "event_type"):
        if not isinstance(event[field], str) or not event[field].strip():
            raise ValueError(f"{field} must be a non-empty string")
    try:
        occurred_at = datetime.fromisoformat(event["occurred_at"])
        recorded_at = datetime.fromisoformat(event["recorded_at"])
    except (TypeError, ValueError) as error:
        raise ValueError("event timestamps must be ISO 8601 values") from error
    if occurred_at.tzinfo is None or recorded_at.tzinfo is None:
        raise ValueError("event timestamps must include a timezone")
    if recorded_at < occurred_at:
        raise ValueError("recorded_at must not precede occurred_at")
    if not isinstance(event["payload"], dict):
        raise ValueError("payload must be an object")


def leaf_hash(event: dict[str, Any]) -> bytes:
    validate_event(event)
    return hashlib.sha256(b"\x00" + canonical_json(event)).digest()


def node_hash(left: bytes, right: bytes) -> bytes:
    if len(left) != 32 or len(right) != 32:
        raise ValueError("Merkle nodes must be SHA-256 digests")
    return hashlib.sha256(b"\x01" + left + right).digest()


def _largest_power_of_two_less_than(value: int) -> int:
    if value < 2:
        raise ValueError("value must be at least two")
    return 1 << ((value - 1).bit_length() - 1)


def merkle_root_from_hashes(hashes: Sequence[bytes]) -> bytes:
    if not hashes:
        return hashlib.sha256(b"").digest()
    if len(hashes) == 1:
        return hashes[0]
    split = _largest_power_of_two_less_than(len(hashes))
    return node_hash(
        merkle_root_from_hashes(hashes[:split]),
        merkle_root_from_hashes(hashes[split:]),
    )


def merkle_root(events: Iterable[dict[str, Any]]) -> bytes:
    return merkle_root_from_hashes([leaf_hash(event) for event in events])


def inclusion_proof_from_hashes(hashes: Sequence[bytes], index: int) -> list[bytes]:
    if not 0 <= index < len(hashes):
        raise IndexError("leaf index outside tree")
    if len(hashes) == 1:
        return []
    split = _largest_power_of_two_less_than(len(hashes))
    if index < split:
        return inclusion_proof_from_hashes(hashes[:split], index) + [merkle_root_from_hashes(hashes[split:])]
    return inclusion_proof_from_hashes(hashes[split:], index - split) + [merkle_root_from_hashes(hashes[:split])]


def verify_inclusion(
    event: dict[str, Any], index: int, tree_size: int, proof: Sequence[bytes], expected_root: bytes
) -> bool:
    if tree_size <= 0 or not 0 <= index < tree_size:
        return False
    leaf_index = index
    last_node = tree_size - 1
    candidate = leaf_hash(event)
    for sibling in proof:
        if len(sibling) != 32:
            return False
        if leaf_index & 1 or leaf_index == last_node:
            candidate = node_hash(sibling, candidate)
            while leaf_index and not (leaf_index & 1):
                leaf_index >>= 1
                last_node >>= 1
        else:
            candidate = node_hash(candidate, sibling)
        leaf_index >>= 1
        last_node >>= 1
    return last_node == 0 and candidate == expected_root


def _consistency_subproof(
    hashes: Sequence[bytes], old_size: int, complete_subtree: bool
) -> list[bytes]:
    new_size = len(hashes)
    if old_size == new_size:
        return [] if complete_subtree else [merkle_root_from_hashes(hashes)]
    split = _largest_power_of_two_less_than(new_size)
    if old_size <= split:
        return _consistency_subproof(hashes[:split], old_size, complete_subtree) + [
            merkle_root_from_hashes(hashes[split:])
        ]
    return _consistency_subproof(hashes[split:], old_size - split, False) + [
        merkle_root_from_hashes(hashes[:split])
    ]


def consistency_proof_from_hashes(hashes: Sequence[bytes], old_size: int) -> list[bytes]:
    if not 0 < old_size <= len(hashes):
        raise ValueError("old_size must be within the current tree")
    if old_size == len(hashes):
        return []
    return _consistency_subproof(hashes, old_size, True)


def verify_consistency(
    old_size: int,
    new_size: int,
    old_root: bytes,
    new_root: bytes,
    proof: Sequence[bytes],
) -> bool:
    """Verify an RFC 6962-style Merkle consistency proof."""

    if old_size <= 0 or old_size > new_size:
        return False
    if old_size == new_size:
        return not proof and old_root == new_root
    if not proof:
        return False

    old_index = old_size - 1
    new_index = new_size - 1
    while old_index & 1:
        old_index >>= 1
        new_index >>= 1

    proof_index = 0
    if old_index == 0:
        old_candidate = old_root
        new_candidate = old_root
    else:
        old_candidate = proof[0]
        new_candidate = proof[0]
        proof_index = 1

    for sibling in proof[proof_index:]:
        if len(sibling) != 32:
            return False
        if old_index & 1 or old_index == new_index:
            old_candidate = node_hash(sibling, old_candidate)
            new_candidate = node_hash(sibling, new_candidate)
            while old_index and not (old_index & 1):
                old_index >>= 1
                new_index >>= 1
        else:
            new_candidate = node_hash(new_candidate, sibling)
        old_index >>= 1
        new_index >>= 1

    return new_index == 0 and old_candidate == old_root and new_candidate == new_root


@dataclass(frozen=True)
class Checkpoint:
    version: str
    tree_size: int
    root_hash: str
    timestamp: str
    key_id: str
    algorithm: str
    signature: str

    def signed_fields(self) -> dict[str, Any]:
        return {
            "algorithm": self.algorithm,
            "key_id": self.key_id,
            "root_hash": self.root_hash,
            "timestamp": self.timestamp,
            "tree_size": self.tree_size,
            "version": self.version,
        }


class MerkleLog:
    def __init__(self) -> None:
        self._events: list[dict[str, Any]] = []
        self._event_ids: set[str] = set()

    def append(self, event: dict[str, Any]) -> int:
        validate_event(event)
        if event["event_id"] in self._event_ids:
            raise ValueError(f"duplicate event id: {event['event_id']}")
        self._events.append(json.loads(json.dumps(event)))
        self._event_ids.add(event["event_id"])
        return len(self._events) - 1

    @property
    def events(self) -> tuple[dict[str, Any], ...]:
        return tuple(json.loads(json.dumps(event)) for event in self._events)

    @property
    def tree_size(self) -> int:
        return len(self._events)

    @property
    def hashes(self) -> tuple[bytes, ...]:
        return tuple(leaf_hash(event) for event in self._events)

    @property
    def root(self) -> bytes:
        return merkle_root_from_hashes(self.hashes)

    def inclusion_proof(self, index: int) -> list[bytes]:
        return inclusion_proof_from_hashes(self.hashes, index)

    def consistency_proof(self, old_size: int) -> list[bytes]:
        return consistency_proof_from_hashes(self.hashes, old_size)


def create_checkpoint(
    log: MerkleLog,
    private_key: Ed25519PrivateKey,
    *,
    key_id: str,
    timestamp: str,
) -> Checkpoint:
    unsigned = {
        "algorithm": "Ed25519",
        "key_id": key_id,
        "root_hash": log.root.hex(),
        "timestamp": timestamp,
        "tree_size": log.tree_size,
        "version": "vesta-checkpoint-v1",
    }
    signature = private_key.sign(canonical_json(unsigned))
    return Checkpoint(signature=base64.b64encode(signature).decode("ascii"), **unsigned)


def verify_checkpoint(checkpoint: Checkpoint, public_keys: dict[str, Ed25519PublicKey]) -> bool:
    if checkpoint.algorithm != "Ed25519" or checkpoint.key_id not in public_keys:
        return False
    try:
        signature = base64.b64decode(checkpoint.signature, validate=True)
        public_keys[checkpoint.key_id].verify(signature, canonical_json(checkpoint.signed_fields()))
    except (InvalidSignature, ValueError):
        return False
    return True


def deterministic_demo_key(label: str) -> Ed25519PrivateKey:
    """Return an explicitly non-secret key for reproducible synthetic fixtures."""

    seed = hashlib.sha256(("VESTA PUBLIC DEMO KEY " + label).encode("utf-8")).digest()
    return Ed25519PrivateKey.from_private_bytes(seed)


def encode_proof(proof: Sequence[bytes]) -> list[str]:
    return [item.hex() for item in proof]


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a local tamper-evident log from JSON events.")
    parser.add_argument("events", type=Path)
    parser.add_argument("--output", type=Path, default=Path("vesta-bundle.json"))
    args = parser.parse_args()

    events = json.loads(args.events.read_text(encoding="utf-8"))
    log = MerkleLog()
    for event in events:
        log.append(event)
    key = deterministic_demo_key("cli")
    checkpoint = create_checkpoint(
        log, key, key_id="public-demo-cli", timestamp="2026-12-19T12:00:00Z"
    )
    bundle = {
        "warning": "The deterministic demonstration key is public and must never protect real evidence.",
        "checkpoint": checkpoint.__dict__,
        "events": events,
        "proofs": [encode_proof(log.inclusion_proof(index)) for index in range(log.tree_size)],
    }
    args.output.write_text(json.dumps(bundle, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"wrote {args.output} with {log.tree_size} events")


if __name__ == "__main__":
    main()
