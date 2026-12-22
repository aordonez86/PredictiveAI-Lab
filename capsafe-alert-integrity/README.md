# CAPSAFE Alert Integrity

CAPSAFE is a bounded Common Alerting Protocol message-assurance MVP for civil
emergency communication. It checks structural fields, timestamps, polygons,
message references, duplicate identifiers, declared senders, bilingual
coverage, and instruction clarity before a trained person reviews an exercise
message.

The software does not originate, approve, publish, or distribute public
warnings. Every committed message is a synthetic exercise fixture.

## Decision supported

An XML document can be syntactically readable while still containing an expired
instruction, an invalid polygon, a missing translation, or a broken update
chain. CAPSAFE converts those conditions into explicit issue codes and keeps
the evidence available for human review.

## Validation layers

| Layer | Examples | Authority |
| --- | --- | --- |
| CAP structure | Required root and information fields | OASIS CAP 1.2 |
| Lifecycle | Update and cancel references, identifier uniqueness | OASIS CAP 1.2 |
| Geometry and time | Closed coordinate polygon, coordinate range, expiry order | Deterministic software invariant |
| Local exercise profile | `en-US` and `es-CO`, declared sender registry | Configurable policy |
| Language support | Action, location, timing, vague phrasing | Experimental bilingual lint |

The MVP is a bounded profile validator. It is not a complete XSD, IPAWS, WMO,
or national conformance certification.

## Evaluation

The generator creates valid alerts and nine controlled corruption families.
Calibration and held-out cases use separate seeds and identifiers. The clarity
threshold is selected on calibration cases and frozen before the final test.

Reported metrics include micro precision, recall and F1, exact issue-set match,
clean-message false rejection, and precision and recall for every corruption.

## Reproduce

Python 3.11 or newer is sufficient. The reproducible benchmark makes no network
calls and uses no third-party packages.

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
python evaluate.py
python -m json.tool results.json >/dev/null
```

Open `index.html` for the generated accessible dashboard.

## Architecture

```mermaid
flowchart TD
    A[CAP exercise messages] --> B[Parse and structural checks]
    B --> C[Lifecycle and provenance checks]
    C --> D[Time, area, and language checks]
    D --> E[Explainable issue report]
    E --> F[Authorized human review]
```

## External data boundary

`sources.json` records the OASIS specification, FEMA IPAWS archive, WMO CAP
resources, and the UNGRD early-warning guide. Historical messages are not
downloaded during tests. A future adapter must preserve the FEMA publication
delay, source terms, and the distinction between archived and active alerts.

## Limitations

- Controlled corruptions cannot enumerate every operational or semantic error.
- Sender registration is supplied by the operator and is not a digital-signature validator.
- The bilingual clarity score is an experimental lint signal.
- Geographic validation covers polygon integrity rather than jurisdiction authority.
- An authorized alerting organization remains responsible for content and dissemination.

## Sources and licensing

Primary references, source terms, and intended uses are listed in
`sources.json`. Only original code and generated exercise evidence are
committed. External specifications and datasets retain their own terms.
