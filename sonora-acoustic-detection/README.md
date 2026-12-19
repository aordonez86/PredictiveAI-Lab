# SONORA

SONORA is a privacy-conscious acoustic detection research MVP built around one rule: **overlapping windows from one recording interval must stay in one data partition**.

The repository commits only synthetic waveforms and aggregate results. It contains no field recordings, speech, location, identity or continuous tracking data.

## Reproduce

Python 3.11 or newer is sufficient.

```bash
cd sonora-acoustic-detection
python -m unittest -v
python evaluate.py
```

The evaluator regenerates `results.json`, `results.md` and `index.html`. The dashboard makes the invalid random-window result visually subordinate to the group-disjoint result.

## What the experiment tests

- Synthetic source sequences are cut into windows with 50% overlap.
- A flexible local classifier sees interpretable acoustic features.
- The invalid comparator randomly splits windows and shares source groups.
- The primary protocol partitions complete source groups into train, calibration and test.
- A fixed feature-noise perturbation measures sensitivity without claiming environmental realism.
- A frozen persistence and cooldown policy consolidates correlated window decisions into alert events.

See [methodology](docs/METHODOLOGY.md) for metric definitions.

## Optional public-data path

The ITU ARIS Lab Acoustic Drone Dataset reports 5,491 one-second segments at 22,050 Hz. Its publisher supplies source-interval groups and interval-disjoint/temporal splits. The approximately 244 MB corpus is CC BY 4.0 and remains outside Git.

```bash
python -m pip install -r requirements-real.txt
python download_itu.py --destination data/itu-aris
```

Download completion is not a benchmark result. Follow the [real-data protocol](docs/REAL_DATA_PROTOCOL.md), validate all group assignments and preserve the publisher's separation logic.

## Privacy boundary

SONORA derives anonymous acoustic features and discards waveform content in the intended pipeline. It performs no source localization, speech recognition, identity inference, person tracking or automated response. A real pilot would require lawful notice, retention controls, a speech audit and human oversight.

## Limitations

- Every committed metric comes from a synthetic waveform generator.
- The synthetic group fingerprint intentionally demonstrates leakage and is not a model of one environment.
- False-alert conversion assumes independent window decisions and no event consolidation.
- The public dataset and physical microphones have not been executed for committed results.

## License and attribution

Repository code follows the portfolio license. External data retain their original terms. The ITU ARIS Lab dataset requires CC BY 4.0 attribution and canonical DOI `10.5281/zenodo.22682339`.

