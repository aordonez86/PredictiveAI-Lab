# AIREA

AIREA is a geospatial software prototype for comparing estimated particulate
exposure across routes and departure times. The committed station coordinates
come from Bogotá's Secretariat of Environment. All concentration values and
routes in this MVP are generated locally and marked synthetic.

## Reproduce

Use Python 3.12 standard library from this directory.

    python -m unittest -v
    python evaluate.py

Open `index.html` for the dark, keyboard-readable report. The interpolation
uses inverse squared distance and reports weighted spread and maximum distance
to a contributing station. Leave-one-station-out error is evaluated against
the known synthetic measurements. Exposure is the sum of estimated PM2.5
concentration multiplied by segment duration. It is a comparative simulation,
not a personal dose or health-risk estimate.

`sources.json` records the official station page, data portal, historical
report interface and access date. The official portal supports downloads by
date, pollutant and station. This repository does not automate the interactive
portal or redistribute official concentration measurements. A future adapter
must ingest an authorized export, validate units, timezone, missingness and
quality flags, and preserve the source timestamp.

The five-station sample is sparse and the interpolator ignores terrain, wind,
street geometry and personal activity. The routes are illustrative. Operational
recommendations require validated official measurements and domain review.
