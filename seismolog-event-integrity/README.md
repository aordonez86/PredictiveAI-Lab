# SEISMOLOG Event Integrity

SEISMOLOG is a civil seismic-bulletin reconciliation MVP. It links likely
representations of the same event across two catalogs while preserving source,
revision and uncertainty. Ambiguous candidates enter an abstention state for
human review. Cross-source agreement is evidence about consistency and does not
confirm an earthquake or replace an official bulletin.

## Evidence boundary

The committed benchmark contains seeded synthetic events located within a broad
Colombian bounding region. The generator models missing reports, duplicates,
location and time perturbations, magnitude and depth differences, and close
event clusters. Truth identifiers exist only for evaluation and never enter the
linkage score.

`adapters.py` normalizes locally saved responses from the official SGC ArcGIS
service and USGS FDSN GeoJSON interface. Reproduction uses no network calls and
commits no downloaded catalog records.

## Method

The pair score combines time, geodesic distance, magnitude and depth differences
with declared scales. A one-to-one greedy assignment accepts candidates above a
calibrated threshold. Small separation between the two strongest candidates
causes abstention. Threshold and ambiguity margin are selected on calibration
data and evaluated once on a noisier held-out catalog pair.

## Reproduce

Requires Python 3.11 or newer and no third-party packages.

```bash
python -m unittest discover -s tests -v
python evaluate.py
python -m json.tool results.json >/dev/null
```

Open `index.html` for the generated dashboard.

## Architecture

```mermaid
flowchart TD
    A[Official response or synthetic fixture] --> B[Normalized event]
    B --> C[Spatiotemporal candidates]
    C --> D[Probabilistic score]
    D --> E{Clear match?}
    E -->|Yes| F[Versioned link]
    E -->|Ambiguous| G[Human review]
```

## Evaluation

The report measures linkage precision, recall, F1, false-link rate, abstention,
median temporal error and median geodesic error. Synthetic truth makes these
metrics reproducible. Real cross-source matching requires a separately curated
reference set and prospective review.

## Limitations

- Catalog schemas and field names can change.
- Dense aftershock sequences create genuine ambiguity.
- Different networks can publish materially different solutions for valid reasons.
- The MVP provides integrity evidence and does not disseminate public alerts.

## Sources and licensing

Primary source links and intended uses appear in `sources.json`. The repository
redistributes only source code and generated synthetic evidence. Users must
retain official attribution and verify current access terms before storing or
redistributing external records.

