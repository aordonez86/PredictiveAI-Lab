# PRIVATA — Differential Privacy Lab

Synthetic statistical-release laboratory for civil public reporting. Quantifies the expected utility cost of a Laplace count mechanism and demonstrates sequential privacy-budget accounting using integer millionths of epsilon.

## Reproduction

Python 3.12, standard library only.

```sh
python -m unittest -v
python privata.py
python ../scripts/render_assurance_labs.py privata-differential-privacy
```

Open index.html to compare five epsilon settings, each with 20,000 seeded synthetic releases. Report mean absolute error and standard deviation against their theoretical values. A separate six-request demonstration permits four quarter-epsilon releases within a unit budget and rejects two subsequent requests.

## Mathematical assumptions

Under add/remove-one adjacency for a single count and unit contribution per person, sensitivity is 1. The ideal continuous Laplace mechanism has scale 1/epsilon, expected absolute error 1/epsilon and standard deviation sqrt(2)/epsilon. Basic sequential composition sums individual epsilons. The experiment measures noise alone using fictional counts, not private records.

The implementation uses seeded pseudorandom simulation and finite precision. It is an educational model only: it does not claim production differential privacy or protection of real data. A real implementation requires a verified mechanism, secure randomness, contribution bounding, persistent transactional budget state and review of every release. No real or personal data are accepted by the command-line experiment.

Source: [NIST SP 800-226, Guidelines for Evaluating Differential Privacy Guarantees](https://csrc.nist.gov/pubs/sp/800/226/final). Original synthetic data; repository license applies to code.
