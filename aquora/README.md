# AQUORA 2.0

AQUORA benchmarks hourly water-consumption alerts for building managers using
fully synthetic time series. It evaluates an hourly residual, a trailing mean
and Isolation Forest across 20 held-out scenarios.

## Reproduce

    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    python -m unittest -v
    python evaluate.py

Open `flow.html` for the accessible dark interface. `results-v2.json` records
all generation seeds, a separate bootstrap seed, point estimates and 95%
bootstrap intervals. CI regenerates and compares the committed artifacts.

The first 28 days fit the hourly profile and Isolation Forest. The following
14 days calibrate thresholds. The final 28 days contain nine non-overlapping
step or gradual events. All reported detector outcomes use the final window.
Across 20 scenarios, the trailing mean obtained the highest mean hourly recall
at 0.572 and the highest mean event recall at 0.867. It also averaged 19.85
false-positive hours. The normal-hour forecast MAE averaged 3.950 litres and
the calibrated band covered 0.950 of normal holdout hours.

These results describe the generator in `aquora.py`. They do not estimate
performance on meters, buildings or verified leaks. The simulator omits sensor
outages, tariffs, holidays and long-term drift. Field use requires authorized
meter data, verified event labels and threshold recalibration. Dependency
license information is available in the
[scikit-learn repository](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING).
