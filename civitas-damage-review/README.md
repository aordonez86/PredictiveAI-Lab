# CIVITAS Damage Review

CIVITAS is a civil post-disaster image-review MVP. It registers synthetic
before-and-after grids, produces a change surface, separates a narrow uncertainty
band for human review and compares the registered pipeline with an unregistered
baseline. Highlighted cells are review candidates and do not confirm damage.

## Evidence boundary

Every committed scene, mask and result is seeded synthetic evidence. The scene
generator creates infrastructure-like rectangular surfaces, controlled changes,
sensor noise and integer misregistration. Calibration and test use separate
seeds, and test scenes contain stronger noise.

Copernicus Emergency Management Service is the documented future data boundary.
Its public mapping products cover floods, fires, earthquakes, storms and other
emergencies. `adapters.py` normalizes polygon metadata from a locally supplied
CEMS GeoJSON product. The repository downloads or redistributes no CEMS imagery.

## Method

1. Estimate an integer translation using a robust trimmed absolute-difference score.
2. Align the after-image to the before-image.
3. Compute an absolute change surface.
4. Select the change threshold on calibration scenes.
5. Mark near-threshold cells for human review.
6. Evaluate registered and unregistered pipelines on held-out scenes.

## Reproduce

Requires Python 3.11 or newer and no third-party packages.

```bash
python -m unittest discover -s tests -v
python evaluate.py
python -m json.tool results.json >/dev/null
```

Open `index.html` for the generated dashboard and accessible SVG review surface.

## Architecture

```mermaid
flowchart TD
    A[Before and after evidence] --> B[Robust registration]
    B --> C[Change surface]
    C --> D[Calibrated threshold]
    D --> E[Review band]
    E --> F[Human assessment]
```

## Evaluation

The benchmark reports precision, recall, Dice, IoU, false-positive rate,
registration accuracy and review fraction. The unregistered comparison isolates
the contribution of alignment. Both policies are evaluated on the same two-cell
interior crop. Metrics apply only to the synthetic generator.

## Privacy and civil scope

The system operates on infrastructure surfaces and aggregate grid cells. It
contains no person detection, identity, trajectories or automated emergency
action. Real deployments should aggregate published outputs and protect precise
locations when disclosure could create risk.

## Limitations

- Integer translation is a small subset of real geometric and radiometric change.
- Clouds, viewing angle, seasons and sensor differences require dedicated handling.
- CEMS product terms and attribution must be checked for each external artifact.
- Field use requires expert review and prospective validation.

## Sources and licensing

Primary documentation and terms appear in `sources.json`. This repository
redistributes only code and generated synthetic evidence.

