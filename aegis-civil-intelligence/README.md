# AEGIS — Civil Intelligence Lab

An offline research prototype for human review of synthetic public-service notices. It compares document pairs and identifies possible duplicates, differing statements requiring review, and unrelated records. It does not establish truth or issue real alerts.

## Quick start

Python 3.10+; no third-party dependencies.

```sh
python -m unittest discover -s tests -v
python aegis.py
python -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open http://127.0.0.1:8000 in a browser. Stop the server with Ctrl+C. The checked-in report is reproducible using fixed seeds.

## Method

Compare exercise period and service, then structured status and Jaccard token overlap. Conflicting statements require human review. The threshold is selected from four candidates on 150 synthetic calibration pairs (seed 11), then evaluated on 300 separately sampled pairs (seed 27). The baseline uses structured fields only. All cases are generated from shared templates; separation by seed does not establish generalization to independent real documents.

```mermaid
flowchart LR
    A[Synthetic notices] --> B[Pair comparison]
    B --> C[Evaluation report]
    C --> D[Human review UI]
```

## Evaluation

Inspect public/report.json for the confusion matrix, baseline, selected threshold and examples. Accuracy measures agreement with synthetic labels, not factual reliability. False negatives include terse paraphrases. It is acceptable to send ambiguous cases for review. No production claims are supported.

## Scope and sources

Data are synthetic, generated locally. No personal or live security data are collected. The design draws on public communication principles from [UNDRR Early Warnings for All](https://www.undrr.org/implementing-sendai-framework/sendai-framework-action/early-warnings-for-all) and [FEMA alert exercises](https://preptoolkit.fema.gov/web/em-toolkits/alert-and-warning/). Neither organization endorses this prototype. No external dataset is redistributed.

See [design notes](docs/DESIGN.md).
