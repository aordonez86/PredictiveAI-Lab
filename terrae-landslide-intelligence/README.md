# TERRAE — Landslide Intelligence

An aggregate-only retrospective audit of Colombian landslide catalog evidence. Designed for civil-risk analysts to explore reporting coverage, missing attributes and concentration sensitivity. It does not estimate hazard, predict incidents, identify individual events or provide operational recommendations.

## Reproduce

Python 3.12, standard library only:

```sh
python -m unittest -v
python terrae.py
python ../scripts/render_evidence_resilience_dashboards.py terrae-landslide-intelligence
```

Open `index.html` locally. The pinned `data/aggregates.json` is verified against the recorded SHA-256. For a new source snapshot (which may differ), use `python terrae.py --refresh-to /tmp/terrae-new.json`. The refresh retrieves only the NASA attributes necessary for aggregates and an already aggregated SGC type table; it refuses incomplete counts and does not request or preserve geometry. It creates a new file rather than overwriting the frozen evidence. Dates are grouped by UTC calendar year; missing attributes are retained as unknown. Separate marginal tables preserve no individual-level records or coordinates.

## Sources and licensing

Snapshot date 2026-12-25. NASA COOLR Reports Points layer returned exactly 503 records matching Colombia. Source query and count were independently checked. The SGC federated open-data catalog links to a public inventory feature layer; server-side type counts sum to 6,826. SGC catalog metadata declares CC BY 4.0. Its aggregate derived counts are attributed to Servicio Geológico Colombiano. NASA aggregate counts are attributed to NASA Goddard Space Flight Center (COOLR). The source-specific content retains its terms; third-party source descriptions, source links, photographs, and raw point coordinates are not redistributed. [NASA data use guidance](https://www.earthdata.nasa.gov/engage/open-data-services-software-policies/data-use-guidance). See `data/provenance.json` for URLs, queries and hashes.

- [NASA COOLR Reports Points](https://gis.earthdata.nasa.gov/portal/rest/services/Landslides/COOLR_Reports_Points/FeatureServer/0).
- [SGC inventory catalog](https://www.datos.gov.co/d/ix2x-srre), [SGC FeatureServer](https://services1.arcgis.com/Og2nrTKe5bptW02d/arcgis/rest/services/Inventario_de_movimientos_en_masa/FeatureServer/0).
- [SGC SIMMA portal](https://simma.sgc.gov.co/simma/), context.

## Findings

NASA import-source groups: Combeima 366, GLC 127, LRC 10. Unknown reported trigger: 375/503 (74.55%). Excluding Combeima reduces the unknown-trigger fraction to 9/137 (6.57%). Tolima accounts for 371/501 known department labels (74.05%). Without Combeima, Tolima is 5/135 (3.70%). The Herfindahl concentration index uses known department labels; full catalog 0.555, excluding Combeima 0.093. These are descriptive perturbations of a catalog snapshot, not population estimates or statistical confidence intervals. Dates range 1985–2023; absent years cannot be treated as zero incidents.

SGC counts 3,900 records labelled Deslizamiento, 1,196 Caida, 1,064 Flujo, and other types. Its public layer exposes type fields but no occurrence-date or administrative-division attribute. Direct temporal/departmental comparison, event linkage, capture-recapture and hazard ranking are therefore not valid from these two snapshots. Source-specific categories remain distinct; group totals are checked for consistency. No record is assumed to represent a unique verified event. Further work needs compatible data definitions and independently validated occurrence records.
