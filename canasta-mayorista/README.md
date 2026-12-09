# Canasta Mayorista

Weekly wholesale-price research for Colombian small businesses. The tool validates a normalized CSV, evaluates forecasts on chronological windows and generates an offline Spanish dashboard and a machine-readable report. Python 3.11+, standard library only.

```sh
python -m unittest discover -s tests
python canasta.py --output build --kg 10
```

Open `build/index.html`. The checked-in index.html is the default demonstration. Use `--input path.csv` to evaluate a normalized historical export. Required fields are shown in data/sipsa_sample.csv. Use Friday week-end dates, consistent product and market names, and positive COP/kg prices. Convert other units before import with a documented weight conversion; the validator rejects unspecified units and duplicates.

## Data and provenance

The observed fixture contains four manually transcribed weekly average observations for Papa R-12 roja in Corabastos from the [2025 DANE SIPSA weekly archive](https://www.dane.gov.co/index.php/estadisticas-por-tema/agropecuario/sistema-de-informacion-de-precios-sipsa/mayoristas-boletin-semanal-1/boletin-mayorista-semanal-2025). Each row links to its bulletin. These isolated observations illustrate provenance and missingness, and are too sparse to fit or evaluate a weekly model. The DANE bulk export could not be retrieved from the execution environment; no bulk data are redistributed or licensing rights asserted. Confirm source terms before further redistribution.

The separate synthetic case has five products and three fictional markets, seeded at 20261208. It tests the pipeline, never represents observed prices and is not a purchasing quote. The software and original synthetic generator use the accompanying MIT license.

## Evaluation

Compare previous-week persistence with persistence plus the change at a 52-week lag. Use common eligible forecast origins, no forward fill. Split chronologically into method selection, residual calibration and final evaluation. Require at least 36 eligible observations per series. The interval uses rank ceil(0.9(n+1)) of absolute calibration errors. Report attained coverage; temporal dependence means the nominal target is not a distribution-free guarantee. Convert the price interval to a budget via user-supplied kilograms, without transport or retail margins.

Default synthetic run: 15 series evaluated, none improved held-out MAE versus persistence. Average per-series MAE was COP 99.25/kg for both; mean empirical interval coverage was 86.67% against the 90% target. The observed fixture yields no forecast. Production evaluation requires a complete dated export, release-lag checks and a prospective holdout. No current price or retail savings is inferred.
