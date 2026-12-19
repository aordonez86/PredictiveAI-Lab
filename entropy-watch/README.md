# ENTROPY WATCH

ENTROPY WATCH is a streaming health monitor for binary entropy-source samples. It implements the Repetition Count Test and Adaptive Proportion Test described by NIST SP 800-90B, then reports separate experimental diagnostics for bias, serial dependence and repeated restart prefixes.

It is a defensive research prototype for device and firmware teams. It does not generate keys, recover keys, certify hardware or replace an accredited entropy-source validation.

## Capabilities

- Processes binary samples one at a time with bounded state.
- Derives the repetition cutoff from the configured min-entropy assumption and alpha.
- Derives an adaptive-proportion cutoff from a conservative binomial tail and checks both binary values.
- Reports first health-test alert position and test evidence.
- Computes a conservative binary most-common-value diagnostic.
- Flags strong short-lag correlation as a separately labelled experimental diagnostic.
- Detects exact duplicate prefixes across synthetic restart streams.

## Quick start

```bash
cd entropy-watch
python -m unittest -v
python evaluate.py
python entropy_watch.py path/to/bits.txt --output entropy-report.json
```

The input file may contain whitespace. Every `0` and `1` character is interpreted as one binary sample. Open `index.html` to inspect the committed experiment.

## Experiment

The reproducible benchmark uses four seeded streams of 8,192 samples.

- `healthy` uses a seeded balanced binary generator.
- `biased` emits one with probability 0.82.
- `stuck_run` inserts a run of 192 identical samples.
- `periodic` repeats `0011` and demonstrates why balance alone does not establish entropy.

The fixture uses a declared minimum entropy of 0.8 bits per binary sample, the 1,024-sample binary APT window specified by SP 800-90B and alpha `2^-20`. It also applies the standard's permitted binary extension by watching the count of both symbols. A real source requires justified parameters, raw-noise characterization, restart testing, conditioning analysis and the full SP 800-90B validation process.

## Interpretation boundaries

RCT and APT are labelled `health tests`. The MCV estimate, autocorrelation and exact-prefix audit are labelled `diagnostics`. Passing any combination of them does not prove independence, unpredictability or a particular entropy rate.

NIST notes two errata for SP 800-90B as of May 2025. Implementers must review the current publication record and validation guidance before operational use.

See `docs/METHODOLOGY.md` and `sources.json`.
