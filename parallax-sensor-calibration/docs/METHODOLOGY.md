# PARALLAX methodology

## Evidence contract

The benchmark uses one anonymous synthetic calibration beacon observed by two simulated sensors. The code does not expose a live ingestion interface. Committed data contain no real coordinates, device identifiers or human trajectories.

## Transform model

For source point \(p_i\), target point \(q_i\), rotation \(R(\theta)\) and translation \(t\), the estimator minimizes the aligned residual

\[
\lVert R(\theta)p_i+t-q_i\rVert_2.
\]

The two-dimensional closed-form fit uses centered point sets. A grid from -120 to 120 milliseconds in five-millisecond steps aligns target timestamps to source timestamps. Linear interpolation produces paired points at each candidate bias.

## Robustness and identifiability

Four iterations retain the 78 percent of pairs with the smallest residual. This is a deterministic trimmed estimator designed for the injected outlier fixture. It is not a universal contamination model.

The covariance eigenvalue ratio of the source path measures geometric spread. Ratios below 0.02 produce `unknown` because a near-linear trajectory cannot reliably identify the full planar transform.

## Decision gates

| Check | Review threshold |
|---|---:|
| Rotation difference from declaration | over 1.0 degree |
| Translation difference from declaration | over 0.8 metres |
| Clock-bias difference from declaration | over 40 milliseconds |
| Trimmed residual RMSE | over 0.35 metres |

Thresholds are declared research assumptions. A geometry failure takes precedence and produces `unknown`.

## Evaluation protocol

Six scenarios receive fourteen independently seeded trials each. Decision accuracy compares `accept`, `review` and `unknown` with the injected synthetic label. Parameter errors exclude insufficient-geometry sessions because those parameters are deliberately unidentifiable.

The comparator fixes time bias to zero and uses an untrimmed rigid fit. Its role is to test whether bounded time alignment and robust trimming contribute value in this fixture.

## Interpretation

An alert establishes inconsistency with the declared calibration under this model. It does not identify the physical cause, attribute intent or certify a sensor. Field use requires a traceable calibration procedure and accountable human review.
