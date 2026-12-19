# Defensive sensing integrity gate

This directory verifies the shared contracts of SPECTRA, AERIS, SONORA, CIRRUS, VIGIA Fusion and PULSEGUARD.

```bash
cd defensive-sensing-validation
python -m unittest -v
python evaluate.py
```

The gate checks that every committed result identifies synthetic evidence, all new projects separate their master seeds, SONORA has zero source-group overlap, core probabilities remain bounded and the CIRRUS input schema contains no coordinates or identity fields.

The evaluator regenerates `validation.json`, `results.md` and `index.html`. Passing this suite establishes repository consistency only. Physical-sensor and field validation require separate evidence.

