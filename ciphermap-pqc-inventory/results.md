# CIPHERMAP synthetic evaluation

Evidence label: **synthetic**  
Inventory date: **2026-12-19**

## Coverage

- Assets: 4
- Cryptographic components: 9
- Quantum-vulnerable components: 5
- Unknown components: 1
- Monitored components: 3

## Prioritized findings

| Priority | Asset | Algorithm | Use | Score | Planning target |
| --- | --- | --- | --- | ---: | --- |
| critical | Synthetic citizen service portal | ECDH-P256 | key_establishment | 100.0 | ML-KEM-768 or validated hybrid |
| critical | Synthetic citizen service portal | ECDSA-P256 | signature | 100.0 | ML-DSA-65 |
| high | Synthetic long-term document archive | RSA-3072 | key_establishment | 73.8 | ML-KEM-768 or validated hybrid |
| high | Synthetic environmental sensor gateway | ED25519 | signature | 62.5 | ML-DSA-65 |
| high | Synthetic legacy integration adapter | RSA-2048 | signature | 58.7 | ML-DSA-65 |
| medium | Synthetic legacy integration adapter | VENDOR-PROTECT-7 | key_establishment | 44.1 | identify primitive and obtain vendor evidence |
| monitor | Synthetic long-term document archive | SHA-384 | hash | 0.0 | retain and monitor standards |
| monitor | Synthetic citizen service portal | AES-256-GCM | encryption | 0.0 | retain with sound key management |
| monitor | Synthetic environmental sensor gateway | SHA-256 | hash | 0.0 | retain and monitor standards |

## Illustrative effort uncertainty

- P50: 128.2 sequential engineer-days
- P90: 141.2 sequential engineer-days
- Simulations: 5000 with seed 20261219

Illustrative planning output. It is not a delivery commitment.

## Interpretation

The fixture is synthetic. Scores rank declared work items and do not establish legal compliance or operational security.
