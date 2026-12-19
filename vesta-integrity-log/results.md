# VESTA synthetic integrity evaluation

Evidence label: **synthetic**

| Check | Result |
| --- | --- |
| all inclusion proofs valid | PASS |
| append only consistency valid | PASS |
| first checkpoint signature valid | PASS |
| rotated checkpoint signature valid | PASS |
| tampered event rejected | PASS |
| tampered root changed | PASS |
| altered checkpoint rejected | PASS |

## Tree evidence

- Events: 12
- Root: `cae67129da8425124bbde412c2342f1dd78bdf408e8f3c052d225f5a1a68b368`
- Maximum inclusion proof length: 4 hashes
- Consistency proof length: 4 hashes

The signed fixtures use public deterministic demonstration keys. Passing checks characterize this implementation and fixture only.
