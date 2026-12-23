# LUMOS Open-Sky Vision

LUMOS is a privacy-bounded computer-vision research MVP for civil airspace
review. It classifies one anonymous image candidate as `drone`, `bird`,
`aircraft`, or `unknown`, then discards the frame after producing review
evidence. It contains no object identity, trajectory, geolocation, targeting,
or automated response logic.

## Why this project exists

Small airborne objects can look similar under compression, blur, low contrast,
and changing backgrounds. A useful civil review system must measure bird false
alarms, recognize unfamiliar objects, and expose uncertainty. A closed-set
accuracy score alone does not cover those decisions.

The committed benchmark is fully synthetic. It tests the software and the
evaluation protocol. It does not estimate performance at an airport, event, or
infrastructure site.

## Method

1. Generate reproducible anonymous image candidates in disjoint capture sessions.
2. Extract fourteen interpretable silhouette and moment features.
3. Fit known-class centroids on training sessions.
4. select temperature and open-set rejection thresholds on calibration sessions.
5. Evaluate once on noisier, blurrier held-out sessions.
6. Report macro F1, drone average precision, bird-to-drone errors, Brier score,
   calibration error, confusion counts, and performance for every class.

## Reproduce

Python 3.11 or newer is sufficient. The reproducible path has no third-party
dependencies or network calls.

```bash
python -m unittest discover -s tests -v
python -m compileall -q .
python evaluate.py
python -m json.tool results.json >/dev/null
```

Open `index.html` to inspect the accessible dark dashboard. Running
`evaluate.py` must regenerate `results.json`, `results.md`, and `index.html`
byte for byte.

## Architecture

```mermaid
flowchart TD
    A[Anonymous candidate frame] --> B[Interpretable visual features]
    B --> C[Known-class model]
    C --> D[Calibration and unknown rejection]
    D --> E[Human review evidence]
    E --> F[Immediate frame disposal]
```

## External validation boundary

The IEEE Signal Processing Society has hosted a Drone-vs-Bird Detection
Challenge using video collected under varied conditions. Access requires a
request and a data usage agreement. LUMOS therefore records the source in
`sources.json` and does not redistribute its files. A future validation must
preserve capture-session grouping, comply with its agreement, and publish
synthetic and external results separately.

Aerocivil RAC 100 is used only to document the Colombian civil UAS context. It
does not certify this software or provide evaluation data.

## Limitations

- Synthetic silhouettes omit much of the appearance diversity of real scenes.
- Candidate generation is controlled and does not represent full-frame search.
- Open-set rejection is calibrated on generated unknown shapes.
- Field use requires lawful camera placement, privacy review, documented
  retention, representative labels, and independent acceptance criteria.
- Outputs support a human reviewer and do not confirm an aircraft type.

## Sources and licensing

Primary sources, access restrictions, and intended uses are recorded in
`sources.json`. Only original code and generated synthetic evidence are
committed. Repository licensing does not override external data terms.

## Version 1.1 — confidence audit

Run `python evaluate_v11.py` to regenerate [results-v11.json](results-v11.json)
and the offline [confidence audit](confidence.html). The original evaluation
and decision rule remain available. A new 24-session calibration partition and
30 held-out sessions (480 frames) compare the raw output score with binary
correctness calibration using temperature scaling and isotonic regression.
Four session-grouped folds select the method by log loss before test evaluation.
The score describes correctness of the existing output, including rejection.
It is not a class probability. The temperature baseline operates on the binary
correctness score rather than the original multiclass logits.

Isotonic calibration reduced Brier loss from 0.2575 to 0.0974 and ten-bin ECE
from 0.4102 to 0.0350; accuracy stayed at 88.75%. The strongest synthetic shift
had ECE 0.1193 after calibration. Session bootstrap intervals, reliability bins
and descriptive risk/coverage points are reported in the JSON. The fixed
classifier is not retrained, and these results do not establish calibration on
real images. See [Guo et al., ICML 2017](https://proceedings.mlr.press/v70/guo17a.html)
for calibration methodology.
