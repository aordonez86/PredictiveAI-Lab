# Methodology

## Classification

The bounded catalog separates public-key transition findings from symmetric primitives and hashes. RSA, finite-field Diffie-Hellman and elliptic-curve public-key components are marked `quantum_vulnerable`. AES and SHA-2 entries are marked `monitor`. An unrecognized declaration is marked `unknown`; it is never silently treated as safe.

## Priority score

For a quantum-vulnerable component, CIPHERMAP computes

\[
100(0.35C + 0.25E + 0.25L + 0.15V),
\]

where `C` is normalized criticality, `E` is the declared exposure weight, `L` is protection lifetime capped at ten years and `V` is the vendor-dependency indicator. Unknown components receive 75% of this score with a floor of 35 so that missing evidence remains visible. Monitored primitives receive no migration-priority score.

The score is ordinal. It is designed to rank items inside one declared inventory and should not be compared across organizations without recalibration.

## Effort uncertainty

Each actionable work item receives a synthetic base estimate from declared migration complexity and vendor dependency. Monte Carlo draws come from a triangular distribution between 75% and 175% of that base, with the base as mode. CIPHERMAP sums the draws under a sequential-work assumption and reports empirical P50 and P90.

The model omits staffing, parallel work, procurement, testing environments and contract lead times. Its purpose is to expose assumptions and demonstrate uncertainty-aware planning.

## Governance

A migration record should retain the source inventory, analysis version, decision owner, compatibility evidence, test results and rollback plan. CIPHERMAP produces only the first two elements. Human approval remains mandatory.
