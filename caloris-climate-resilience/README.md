# CALORIS — Climate Resilience Intelligence

Historical daily maximum air-temperature screening for civil resilience. Seasonal reference thresholds describe unusual values relative to a local historical baseline. The application does not issue alerts or provide medical advice.

## Reproduce

Python 3.12, standard library only. From this directory:

```sh
python -m unittest -v
python caloris.py
python ../scripts/render_protective_quality.py caloris-climate-resilience
python caloris.py data/bogota.json --cutoff 2023-01-01
```

Open `index.html` to inspect results. No internet access is required. Each historical input snapshot includes its original API URL, metadata and data values. Results store SHA-256 hashes of the snapshots.

## Method

For each calendar month, the empirical 95th percentile uses only dates before the cutoff and at least 60 valid reference days. A single pooled 95th percentile is the baseline. Strict threshold exceedances are counted over the held-out period; absent dates, NASA fill value -999 and impossible/nonfinite values are excluded. No threshold learns from test-period temperatures. A chronological synthetic experiment uses 10 independent seeded seasonal series with injected warm anomalies and missing values, reporting confusion counts, recall and false-positive rates over the same scored days.

Three historical grid-point samples near Bogotá, Cali and Barranquilla cover 2010–2025. Reference years 2010–2022 precede evaluation years 2023–2025. NASA POWER provides gridded reanalysis, not individual station observations, and its meteorology resolution is approximately 0.5° × 0.625°. These samples do not estimate citywide exposure, heat index, heat-related illness or incident probabilities. There are no ground-truth heat-event labels for historical samples. Counts are descriptive, not predictive accuracy.

## Data provenance and attribution

NASA POWER Daily API, T2M_MAX (Celsius), source MERRA-2 and POWER, local solar time, retrieval 2026-12-25. Snapshot serialization is normalized JSON with the request URL added. Data were obtained from NASA Langley Research Center's POWER project, funded by NASA Earth Science Division. See:
- [Daily API](https://power.larc.nasa.gov/docs/services/api/temporal/daily/)
- [Data services and resolution](https://power.larc.nasa.gov/docs/services/)
- [POWER data and project referencing guide](https://power.larc.nasa.gov/docs/referencing/)

Public source data retain NASA's original terms and attribution; repository license applies to project code and synthetic fixtures. The archive can change, so the frozen inputs make the experiment reproducible. The next research step is independent IDEAM station validation and a multi-year reference sensitivity study. No claim of operational forecasting or climate attribution is made.
