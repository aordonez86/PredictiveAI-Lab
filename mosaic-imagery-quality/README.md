# MOSAIC — Satellite Image Quality Intelligence

Retrospective observation-quality screening for civil disaster assessment. It measures how much anonymous optical imagery remains usable under different conservative cloud masks.

## Reproduce

Python 3.12, standard library only. From this directory:

```sh
python -m unittest -v
python mosaic.py
python ../scripts/render_protective_quality.py mosaic-imagery-quality
python mosaic.py example.json --radius 1
```

`example.json` is a synthetic matrix of scene classes. Open `index.html` for the report. A local SCL grid in JSON format can be provided without coordinates; raster conversion must preserve integer class codes and original resolution.

## Model

Land/water classes 4, 5 and 6 are eligible. Class 3 (cloud shadow) and classes 8–10 (cloud/cirrus) seed a circular dilation in pixel units. Other classes, including snow, no-data and unclassified pixels, are conservatively excluded. The denominator is all pixels including no-data. Radius is a policy parameter in pixels, not a physical distance.

The same 120 seeded, 32×32 synthetic scenes are evaluated with radii 0, 1 and 2, split into sparse and dense cloud scenarios. Simulated contamination near clouds is generated independently of the mask decision. Compare contamination among retained pixels, rejected clean pixels and coverage. Synthetic labels encode a hypothetical contamination process; actual atmospheric effects may differ.

## Sources and limitations

- [Copernicus Sentinel-2 L2A collections and SCL band](https://documentation.dataspace.copernicus.eu/APIs/openEO/federation/backends/collections.html)
- [Copernicus openEO SCL dilation example](https://documentation.dataspace.copernicus.eu/APIs/openEO/openeo-community-examples/python/30_openeo-processing/scl-dilation-mask/scl-dilation-mask.html)

No actual satellite imagery is bundled or evaluated. No imagery acquisition, location ranking, tracking, damage confirmation or emergency decision is performed. The local adapter accepts only a rectangular integer class matrix. A real validation study needs independently labeled cloud and shadow masks across sensors, seasons and processing versions. Synthetic fixtures are original project data; repository license applies to code.
