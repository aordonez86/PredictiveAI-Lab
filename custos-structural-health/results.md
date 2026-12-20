# CUSTOS synthetic benchmark

> Evidence label: **synthetic**. Review scores do not confirm structural damage.

Seed `20261220` · 720 windows · 4 fictional assets

| Synthetic asset | Archetype | Test windows | Review labels | Unknown labels | Environmental accuracy | Raw baseline accuracy |
|---|---|---:|---:|---:|---:|---:|
| SYN-CONCRETE-01 | reinforced_concrete | 60 | 50 | 0 | 76.7% | 23.3% |
| SYN-STEEL-01 | steel | 60 | 0 | 13 | 100.0% | 100.0% |
| SYN-PRESTRESSED-01 | prestressed_concrete | 60 | 50 | 0 | 88.3% | 16.7% |
| SYN-COMPOSITE-01 | composite | 60 | 0 | 0 | 100.0% | 100.0% |

## Held-out test comparison

- Environmentally normalized accuracy: 91.2%
- Raw-frequency baseline accuracy: 60.0%
- Environmentally normalized review precision: 100.0%
- Environmentally normalized review recall: 79.0%
- Environmentally normalized false-positive rate: 0.0%
- Sensor-fault unknown recall: 100.0%

## Chronological partition

- Training: days 0-89 with 360 windows
- Validation: days 90-119 with 120 windows
- Held-out test: days 120-179 with 240 windows

## Interpretation boundary

- All vibration windows, damage labels and asset identifiers are synthetic.
- The signal model is a simplified modal mixture and is not a finite-element bridge model.
- Public inventory metadata supplies context and does not provide damage labels.
- A review score cannot establish structural damage or replace a professional inspection.
