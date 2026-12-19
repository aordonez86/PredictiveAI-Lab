import copy
import json
import unittest
from pathlib import Path

from vesta import (
    Checkpoint,
    MerkleLog,
    canonical_json,
    create_checkpoint,
    deterministic_demo_key,
    merkle_root,
    verify_checkpoint,
    verify_consistency,
    verify_inclusion,
)


EVENTS = Path(__file__).parent / "fixtures" / "synthetic_events.json"


class VestaTests(unittest.TestCase):
    def setUp(self):
        self.events = json.loads(EVENTS.read_text(encoding="utf-8"))

    def _log(self, count=None):
        log = MerkleLog()
        for event in self.events[:count]:
            log.append(event)
        return log

    def test_canonical_json_ignores_mapping_order(self):
        left = {"b": 2, "a": {"z": 3, "y": 1}}
        right = {"a": {"y": 1, "z": 3}, "b": 2}
        self.assertEqual(canonical_json(left), canonical_json(right))

    def test_every_inclusion_proof_verifies_for_irregular_tree_sizes(self):
        for size in range(1, len(self.events) + 1):
            log = self._log(size)
            for index, event in enumerate(log.events):
                with self.subTest(size=size, index=index):
                    self.assertTrue(verify_inclusion(event, index, size, log.inclusion_proof(index), log.root))

    def test_tampering_breaks_inclusion(self):
        log = self._log()
        changed = copy.deepcopy(self.events[3])
        changed["payload"]["decision"] = "normal"
        self.assertFalse(verify_inclusion(changed, 3, log.tree_size, log.inclusion_proof(3), log.root))

    def test_consistency_proofs_cover_every_prefix(self):
        for new_size in range(1, len(self.events) + 1):
            full = self._log(new_size)
            for old_size in range(1, new_size + 1):
                old_root = merkle_root(self.events[:old_size])
                proof = full.consistency_proof(old_size)
                with self.subTest(old_size=old_size, new_size=new_size):
                    self.assertTrue(verify_consistency(old_size, new_size, old_root, full.root, proof))

    def test_consistency_rejects_wrong_old_root(self):
        full = self._log()
        proof = full.consistency_proof(6)
        self.assertFalse(verify_consistency(6, full.tree_size, b"x" * 32, full.root, proof))

    def test_consistency_rejects_mutated_proof(self):
        full = self._log()
        proof = full.consistency_proof(6)
        proof[0] = b"x" * 32
        self.assertFalse(
            verify_consistency(6, full.tree_size, merkle_root(self.events[:6]), full.root, proof)
        )

    def test_signed_checkpoint_and_key_rotation(self):
        log = self._log()
        first_key = deterministic_demo_key("first")
        second_key = deterministic_demo_key("second")
        checkpoint = create_checkpoint(log, second_key, key_id="key-2", timestamp="2026-12-19T11:00:00Z")
        keyring = {"key-1": first_key.public_key(), "key-2": second_key.public_key()}
        self.assertTrue(verify_checkpoint(checkpoint, keyring))
        altered = Checkpoint(**{**checkpoint.__dict__, "tree_size": checkpoint.tree_size + 1})
        self.assertFalse(verify_checkpoint(altered, keyring))

    def test_duplicate_event_id_is_rejected(self):
        log = MerkleLog()
        log.append(self.events[0])
        with self.assertRaisesRegex(ValueError, "duplicate event"):
            log.append(self.events[0])

    def test_invalid_timestamp_order_is_rejected(self):
        invalid = copy.deepcopy(self.events[0])
        invalid["recorded_at"] = "2026-12-19T09:59:59Z"
        with self.assertRaisesRegex(ValueError, "must not precede"):
            MerkleLog().append(invalid)


if __name__ == "__main__":
    unittest.main()
