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

For the original v1.0 benchmark, Python 3.11 or newer is sufficient. It makes
no network calls and uses no third-party packages. For the full suite and
v1.1 audit, follow the setup in Version 1.1 below.

```bash
python -m unittest discover -s tests -p test_capsafe.py -v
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

## Version 1.1 — official schema and exercise lifecycle

Install the explicit dependency and acquire the unmodified official OASIS CAP
1.2 schema locally. The schema is not redistributed in this repository.

```sh
python -m pip install -r requirements-v11.txt
curl --fail --location https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2.xsd -o /tmp/CAP-v1.2.xsd
export CAP_SCHEMA=/tmp/CAP-v1.2.xsd
python -m unittest discover -s tests -v
python evaluate_v11.py --schema "$CAP_SCHEMA"
```

`conformance.py` checks the SHA-256 of the schema, parses without external
entity resolution or network access, rejects DOCTYPEs, bounds XML size, checks
schema conformance and exercises sender/identifier/sent references to active
messages. The existing geometry, language and local policy checks remain in
v1.0. Results and an offline summary are available in [results-v11.json](results-v11.json)
and [conformance.html](conformance.html).

The bounded study matched all expected issue sets across 200 generated cases
from ten known families, including 40 clean controls. No clean control was
rejected. The original checker flagged only the missing-severity family among
these mutations. The known families are construction-based tests, not an
independent sample of real alerts. This is a partial lifecycle policy for
exercise messages, not full semantic or digital-signature certification.
The normative schema is from [OASIS CAP 1.2](https://docs.oasis-open.org/emergency/cap/v1.2/CAP-v1.2.xsd).
