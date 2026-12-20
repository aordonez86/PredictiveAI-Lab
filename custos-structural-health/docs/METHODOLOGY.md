# CUSTOS methodology

## Evidence layers

The executable benchmark and every reported metric use synthetic vibration windows from four fictional assets. The INVÍAS adapter is a separate local boundary for public inventory metadata. Its rows provide no benchmark labels and are never interpreted as evidence of damage.

## Synthetic signal

Each eight-second window contains 256 samples at 32 hertz. Three sinusoidal modes, random phase and Gaussian noise form the acceleration-like signal. Mode frequencies shift with temperature using a declared linear coefficient. Two fictional assets receive a gradual reduction in the first two modes from day 130. One other asset receives an alternating-sample dropout from days 145 through 157.

This process is a regression fixture. It is not a finite-element model, vehicle-bridge interaction model or calibrated accelerometer simulation.

## Features

Targeted spectral power is evaluated over a 1.6-hertz band around each declared mode in 0.05-hertz increments. The maximum defines the peak estimate. RMS and kurtosis summarize signal magnitude and shape. Exact-zero fraction supports a transparent dropout gate.

## Environmental model

For each asset and mode, ordinary least squares fits

\[
f_k(T)=a_k+b_kT.
\]

The median residual centers the model. A scaled median absolute deviation estimates residual scale with a 0.025-hertz floor. The window score is the largest absolute standardized residual across the three modes.

The training partition covers days 0 through 89. The 99th percentile of validation scores on days 90 through 119 sets the threshold, with a minimum of 3.5. Test days 120 through 179 are not used during fitting or threshold selection.

## Decisions

An exact-zero fraction above 0.25 or RMS below 0.05 produces `unknown`. Remaining windows above the learned score threshold produce `review`. All others produce `accept`.

The raw comparator estimates robust centers and scales directly from training frequencies. It uses the same chronological split and decision gates while omitting temperature normalization.

## Metrics

Three-state accuracy counts exact agreement with the injected label. Review precision and recall treat `review` as the positive class. False-positive rate uses all windows that are not labeled for review, including sensor-fault intervals. Unknown recall measures the injected dropout interval.

Asset-level results expose the heterogeneity hidden by the aggregate score. The benchmark is deterministic at the committed seed, while a field study would require multiple sites, seasons and prospective inspection outcomes.

## Interpretation

A high score means a modal feature is inconsistent with its learned temperature relationship. It cannot establish the presence, type, location or severity of structural damage. A qualified structural engineer retains every inspection and safety decision.
