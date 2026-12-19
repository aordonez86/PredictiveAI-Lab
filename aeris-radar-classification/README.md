# AERIS

AERIS is a reproducible research MVP for **open-set classification of anonymous radar windows** in civil protective sensing. It compares a closed-set prototype classifier with an uncertainty-aware policy that can return `unknown` for human review.

All committed measurements use seeded synthetic IQ fixtures. They are software experiments, not claims about physical sensors, field accuracy or operational readiness.

## Why this project exists

Binary drone-versus-bird demonstrations can force every unfamiliar return into a known class. AERIS makes the rejection decision measurable alongside known-class accuracy, bird-to-drone false alerts, coverage and calibration.

## Reproduce

Python 3.11 or newer is sufficient for the committed benchmark.

```bash
cd aeris-radar-classification
python -m unittest -v
python evaluate.py
```

The evaluator deterministically regenerates `results.json`, `results.md` and `index.html`. Open `index.html` locally to inspect the minimal dashboard.

## Experiment design

- Independent training, calibration and test seeds.
- Interpretable temporal and spectral features from synthetic complex IQ windows.
- Nearest-prototype known-class comparator.
- Temperature calibration and distance-based open-set rejection.
- Identical held-out observations for both policies.
- Wilson intervals for the principal binomial rates.
- Five independently seeded held-out test sets with fixed training and calibration.

See [methodology](docs/METHODOLOGY.md) and the machine-readable [source register](sources.json).

## Optional public data

The KTH Royal Institute of Technology dataset is documented as a future validation source. It contains 75,868 segments and an approximately 1.6 GB 77 GHz FMCW archive under CC BY 4.0. The archive also includes human observations, which this project excludes.

```bash
python -m pip install -r requirements-real.txt
python download_kth.py --destination data/kth
```

Downloading does not produce or authorize a metric. Follow the [real-data protocol](docs/REAL_DATA_PROTOCOL.md), including session-disjoint splitting and an explicit class map. The archive remains outside Git.

## Files

- `aeris.py` contains generation, feature extraction, calibration and evaluation.
- `evaluate.py` regenerates committed evidence and the dashboard.
- `kth_adapter.py` verifies provenance and fails closed on unsafe archive loading.
- `download_kth.py` downloads from the canonical Zenodo record and verifies MD5.
- `test_aeris.py` covers determinism, metrics, exclusion and checksum behavior.

## Safety and privacy boundary

AERIS contains no coordinates, trajectories, identity inference, human classification, intent inference, targeting, interference, neutralization or automated response. Its output is an anonymous evidence label for accountable human review.

## Limitations

- Synthetic waveforms are pedagogical and do not reproduce a specific sensor or site.
- The synthetic `unknown` class is a narrow controlled fixture.
- Calibration under distribution shift requires new, independently collected data.
- No public archive or physical sensor has been run for the committed results.

## License and attribution

Repository code follows the portfolio license. External data retain their original terms. KTH data require CC BY 4.0 attribution to their authors and canonical DOI `10.5281/zenodo.5896641`.

