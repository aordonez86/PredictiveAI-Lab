# PRISMA — Industrial Visual Intelligence

A reproducible binary stitch-defect segmentation benchmark and offline inspection research dashboard. Version 1 implements data provenance, audit, classical and supervised lightweight baselines, and reserved evaluation. No production inspection or automatic rejection is implemented.

## Run locally

Python 3.12 recommended.
```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/demo.py
python -m http.server 8000 --bind 127.0.0.1 --directory public
```
Open http://127.0.0.1:8000. The dashboard contains measured aggregate benchmark results and separately labeled procedural examples. To regenerate the real benchmark, follow [dataset provenance](docs/DATA_SOURCES.md), download the checksum-verified archive, and run `python src/prisma.py StitchingNet-Seg.zip`. The manifest is local; the full benchmark is optional for CI.

## Architecture

```mermaid
flowchart TD
    A[Verified archive] --> B[Audit and split screen]
    B --> C[Training features]
    C --> D[Validation thresholds]
    D --> E[Reserved evaluation]
    E --> F[Aggregate JSON report]
    G[Procedural examples] --> H[Dashboard]
    F --> H
```

See [model card](docs/MODEL_CARD.md) for the experiment and limitations. The source images and weights are excluded; the benchmark relies on authorized research access to the original archive. Code licensing awaits maintainer selection.

## Measured results

Full archived dataset: 10,836 decoded images. After removing 1,624 cross-partition hash collisions, 5,644 train, 1,800 validation and 1,768 test images remain. Test defect prevalence: 81.56%. Results:

| Method | Pooled pixel Dice | Mean Dice on defect images | Image AUROC | Image AP |
|---|---:|---:|---:|---:|
| Local residual | 0.0661 | 0.1494 | 0.5146 | 0.8043 |
| Logistic pixel classifier | 0.1331 | 0.0913 | 0.5489 | 0.8372 |

The random-ranking AP reference equals the defect prevalence (0.8156). The models offer limited discrimination and weak localization. The supervised classifier improves pooled Dice but worsens average defect-image Dice. The results justify progressing to spatial/structural models and independent group validation. The current prototype is a technical benchmark and does not meet production inspection requirements.
