# AQUORA

Benchmark hourly consumption alerts for building managers. Use Python
3.12 in this directory.

    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt
    python evaluate.py

Open flow.html locally for the forecast and adjustable cost of injected
water. The cost uses known synthetic excess volume (1.26 cubic metres).
[Evaluation table](results.md) reports hourly precision and recall,
false-positive hours, events hit and first-alert delay among detected events.

The original synthetic generator uses seed 86, two daily demand levels
and clipped Gaussian noise. The first 28 days fit an hourly median and
Isolation Forest on residuals and trailing four-hour means. The next
14 days calibrate each 99th percentile threshold and a nominal 95%
absolute-error band. The final 28 days include nine isolated 12-hour
increases of 5, 10 or 20 litres per hour. The normal-hour forecast MAE
was 3.39 litres and empirical band coverage was 96.8%. See evaluate.py
for the time split and label checks.

All three methods flagged each event at least once. The trailing mean
captured the most affected hours but also produced 18 false-positive
hours. This single seed omits sensor gaps and seasonal drift. Field
validation requires authorized readings and independently verified events.
No external water records. [scikit-learn license](https://github.com/scikit-learn/scikit-learn/blob/main/COPYING).
