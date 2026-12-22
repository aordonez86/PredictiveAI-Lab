# THERMIS Battery Safety

THERMIS is a civil backup-power health-screening research MVP. It combines
temperature, voltage, current, impedance, and missingness evidence to prioritize
battery series for qualified human inspection. Intended users include hospitals,
telecommunications operators, microgrids, building managers, and solar-storage
teams.

A THERMIS flag is an anomaly-screening result. It does not diagnose a battery,
predict a fire, or replace manufacturer procedures and certified protection
systems.

## Evidence boundary

The committed benchmark is fully synthetic. Four controlled conditions are
injected after a hidden onset point.

- Temperature rise
- Resistance growth with load-related voltage sag
- Cooling-response loss
- Intermittent sensor dropout

Train, calibration, and test use distinct cell-group identifiers and seeds. The
held-out partition changes ambient temperature, load variability, sensor noise,
and anomaly severity.

## Method

1. Create short rolling windows from clean training series.
2. Extract twelve interpretable thermal, electrical, correlation, and data-quality features.
3. Fit robust medians and median absolute deviations using clean evidence only.
4. Select a series-level threshold on calibration data under a false-positive constraint.
5. Compare the frozen multichannel pipeline with a temperature-only baseline.
6. Report average precision, precision, recall, F1, false alarms, warning steps,
   and recall for each injected condition.

Warning steps are generated sample intervals. They have no real-time unit.

## Reproduce

Python 3.11 or newer is sufficient. No third-party package or network request is
required for the committed experiment.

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
    A[Battery telemetry window] --> B[Quality and health features]
    B --> C[Robust clean-reference model]
    C --> D[Calibrated review threshold]
    D --> E[Explainable maintenance evidence]
    E --> F[Qualified human inspection]
```

## Public-data adapters

`adapters.py` normalizes already-loaded NASA-style measurement records. It
performs no download. `sources.json` records Sandia degradation and calorimetry
data, NASA aging data, and a NASA variable-load battery dataset. A future
external experiment must freeze a source snapshot, preserve cell-level splits,
review dataset-specific terms, and publish its results separately from the
synthetic benchmark.

## Limitations

- Injected conditions simplify electrochemical and thermal behavior.
- A robust distance score is an engineering baseline rather than a certified safety model.
- The synthetic benchmark does not cover pack propagation or site-level protection systems.
- External datasets represent particular cell chemistries and laboratory protocols.
- Field evaluation requires equipment-specific limits, representative operating
  regimes, prospective labels, and qualified safety review.

## Sources and licensing

Primary repositories, intended uses, and access notes are listed in
`sources.json`. Only original code and generated synthetic evidence are
committed. External datasets retain their individual terms and citations.
