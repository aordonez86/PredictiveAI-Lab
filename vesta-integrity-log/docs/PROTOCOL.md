# Protocol

## Event commitment

Events are UTF-8 JSON objects serialized with lexicographically sorted keys and compact separators. A leaf is

\[
L(e)=\operatorname{SHA256}(\texttt{0x00}\,\|\,\operatorname{canonical}(e)).
\]

An internal node is

\[
N(a,b)=\operatorname{SHA256}(\texttt{0x01}\,\|\,a\,\|\,b).
\]

The largest power of two below the current subtree size determines the split for a non-perfect tree. This matches the history-tree structure used by Certificate Transparency.

## Checkpoint

A checkpoint commits to the protocol version, tree size, root hash, UTC timestamp, key identifier and signature algorithm. These fields are canonically serialized and signed with Ed25519. The signature is Base64 encoded for JSON transport.

## Verification

An inclusion proof reconstructs the root from one event and the minimum required sibling hashes. A consistency proof reconstructs both an earlier root and the current root from one append-only history. Verifiers reject malformed digest lengths, invalid sizes, absent keys and invalid signatures.

## Algorithm agility

The checkpoint explicitly records its signature algorithm and key identifier. Version 1 accepts Ed25519 only. A future post-quantum adapter must use an established provider, independent interoperability fixtures and a new protocol version before acceptance.
