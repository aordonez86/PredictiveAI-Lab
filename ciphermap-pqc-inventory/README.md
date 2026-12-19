# CIPHERMAP

CIPHERMAP is a local cryptographic-inventory analyzer and post-quantum migration planner. It converts an explicitly declared inventory into classified findings, explainable priorities and a bounded planning estimate.

The project is a defensive research prototype. It performs no network probing, certificate interception, key recovery or cryptographic exploitation. The committed example is fully synthetic.

## Why this project exists

Post-quantum migration starts with visibility. NIST IR 8547 identifies quantum-vulnerable public-key standards and transition targets. CISA guidance recommends mapping cryptographic use across protocols, applications, libraries, firmware updates and delivery pipelines. CIPHERMAP turns that guidance into a small reproducible workflow.

## Capabilities

- Validates a typed JSON inventory before analysis.
- Distinguishes quantum-vulnerable, unknown and monitored primitives.
- Maps declared uses to ML-KEM or ML-DSA planning targets.
- Produces an explainable risk score from criticality, exposure, protection lifetime and vendor dependency.
- Generates seeded P50 and P90 illustrative engineering-effort estimates.
- Preserves the evidence label attached to the submitted inventory.

## Quick start

```bash
cd ciphermap-pqc-inventory
python -m unittest -v
python evaluate.py
python ciphermap.py fixtures/synthetic_inventory.json --output ciphermap-report.json
```

Open `index.html` after running the evaluation. No web server is required.

## Input contract

The JSON Schema is in `schema/inventory.schema.json`. Each asset declares its criticality, exposure, protection lifetime, migration complexity, vendor dependency and cryptographic components. CIPHERMAP trusts this declaration and never infers an organization-specific inventory from external systems.

## Reproducibility

`evaluate.py` uses the committed synthetic inventory, seed `20261219` and 5,000 Monte Carlo draws. The generated `results.json`, `results.md` and `index.html` are checked by CI. Standard-library code performs inventory analysis. No cryptographic primitive is implemented by this project.

## Interpretation

The risk score is a transparent prioritization heuristic. Reference years 2030 and 2031 come from the US federal high-value-system transition described by NIST in 2026. They are useful planning anchors and do not establish Colombian legal requirements. Deployment decisions require current legal, protocol, vendor and interoperability review.

The effort model sums independent triangular work-item estimates and reports sequential engineer-days. It is an experiment over synthetic assumptions, not a quotation or delivery commitment.

## Evidence and limitations

- All committed organizations, systems and dependencies are fictional.
- Catalog coverage is intentionally bounded. Unknown algorithms remain visible for human investigation.
- Algorithm recommendations do not confirm provider certification or protocol compatibility.
- CIPHERMAP does not claim that a migrated system is secure.

See `docs/METHODOLOGY.md` and `sources.json` for the scoring contract and primary references.
