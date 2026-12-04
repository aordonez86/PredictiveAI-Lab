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

## Versions 2–4

Optional full neural experiment (CPU, no pretrained weights). After running the v1 audit to produce the local manifest:
```sh
python -m pip install -r requirements-advanced.txt
python src/advanced.py StitchingNet-Seg.zip
python src/spc.py
```
Open `/advanced.html` on the same local server. Includes compact U-Net, normal-only patch-kNN, independent validation/calibration, photometric stress checks, MC Dropout, synthetic exact-binomial SPC, and hypothetical review-cost decisions with prevalence sensitivity. See [advanced model specification](docs/ADVANCED_MODELS.md). The benchmark uses the same reserved split as v1; external workshop validation is still required. Only aggregate metrics are published.

### Advanced measured benchmark

| Method | Pooled pixel Dice | Defect-image Dice | Image AUROC |
|---|---:|---:|---:|
| U-Net | 0.3506 | 0.3302 | 0.6855 |
| Patch-kNN | 0.1897 | 0.1636 | 0.7814 |

Two complete CPU runs produced identical reported v2 metrics. The U-Net suffered a sharp Dice drop on darkened images (0.3511 to 0.1311 on the same 256-image subset). MC variance did not provide monotonic risk–coverage improvement. Calibrated Brier score was 0.1482 vs 0.1504 for constant prevalence.

In the hypothetical cost scenario with COP 20,000 omission, 5,000 false rejection and 2,000 review costs, unconstrained minimization rejects all 1,768 test items and falsely rejects 326. The calibration-constrained policy (FNR and FPR ≤5% on calibration) reviews 1,754, with no simulated false decisions under assumed perfect review. It costs COP 3,508,000 vs COP 3,536,000 for full manual review. This small simulated benefit does not justify autonomous inspection; a prospective external sample and cost validation are essential.

## Version 5: prospective workshop pilot

Run `python src/pilot.py`, then open `/pilot.html` on the local server. It analyzes 240 synthetic paired inspection records with group bootstrap, reference-based error metrics, inter-inspector agreement, material and order breakdowns and exact zero-failure sample planning. Import authorized local CSV records via the CLI and load the aggregate JSON locally. This is a pilot protocol and analysis tool, not an executed real workshop pilot. See [pilot protocol](docs/PILOT_PROTOCOL.md).
