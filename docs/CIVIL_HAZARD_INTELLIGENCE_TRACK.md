# Civil Hazard Intelligence Track

This track contains three independent research MVPs for accountable civil
hazard evidence. Each project supports a different review decision and shares a
strict provenance and evaluation contract.

| Decision | Project | Committed evidence | External validation boundary |
| --- | --- | --- | --- |
| Is a weather-radar volume suitable for interpretation? | NIMBUS | Seeded synthetic volumes and injected degradations | IDEAM raw radar archive and NOAA NEXRAD |
| Do two seismic records plausibly describe the same event? | SEISMOLOG | Seeded paired catalogs with known identities | SGC catalog and USGS ComCat/FDSN |
| Which post-event image cells should a reviewer inspect? | CIVITAS | Seeded pre/post grids and controlled change masks | Copernicus Emergency Management Service |

## Shared contract

1. External source metadata and intended use are recorded in `sources.json`.
2. Committed evaluations use generated evidence and fixed seeds.
3. Calibration and test partitions use separate seeds and index ranges.
4. Every output states its evidence type and operational limitation.
5. Evaluation scripts regenerate JSON, Markdown and HTML artifacts.
6. CI checks tests, compilation, JSON validity and artifact reproducibility.
7. Uncertainty and abstention route difficult cases to a human reviewer.

## Architecture

```mermaid
flowchart TD
    A[Official local file or synthetic generator] --> B[Source-specific normalization]
    B --> C[Bounded analytical model]
    C --> D[Calibrated decision evidence]
    D --> E[Human review]
    E --> F[Logged disposition outside the MVP]
```

## Civil and privacy boundary

The projects evaluate sensor quality, catalog consistency and aggregate
infrastructure change. Their interfaces exclude person identity, trajectories,
target selection, tactical planning, signal interference, exploitation and
automated physical response. The dashboards do not confirm incidents or issue
public warnings.

## Evaluation interpretation

Synthetic metrics verify algorithms against known controlled truth. They are
not estimates of field performance. A real pilot requires a frozen source
snapshot, licensing review, prospective labels, operator acceptance criteria
and independent analysis of false alarms and missed cases.

