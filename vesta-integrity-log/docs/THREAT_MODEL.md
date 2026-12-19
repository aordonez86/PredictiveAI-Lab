# Threat model

## Protected property

VESTA is designed to reveal later modification of an accepted event sequence when a verifier holds an authentic checkpoint or obtains it from an independent witness.

## Considered failures

- Modification of a stored event.
- Replacement or reordering of accepted events.
- Presentation of a later tree that does not extend a known earlier tree.
- Modification of signed checkpoint fields.
- Verification with an unknown or retired key identifier.

## Outside the claim

- Fabricated sensor events submitted before commitment.
- Omission of observations that were never accepted by the log.
- Compromise of a production signing key.
- Deliberate split views shown to isolated clients.
- Availability, long-term archival and trusted timestamping.
- Identification, tracking or targeting of people.

Independent checkpoint witnesses, protected key custody and operational governance are required to address several of these risks.
