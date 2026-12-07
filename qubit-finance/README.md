# QUBIT — Quantum Finance Laboratory

A transparent quantum-finance research prototype. It compares exact and heuristic classical portfolio selection, ideal QAOA-style statevector simulation with two mixers, readout noise, and ideal quantum amplitude estimation for finite-tree option pricing.

All portfolios and market parameters are synthetic. No brokerage, asset recommendations or actual quantum hardware execution.

## Run

Python 3.12, NumPy and SciPy; C++20 compiler and Rust 1.74+ for independent reference and ingestion.

```sh
python -m pip install -r requirements.txt
g++ -std=c++20 -O2 -Wall -Wextra -Werror src/exact.cpp -o /tmp/qubit-exact
cargo test --locked --manifest-path rust/Cargo.toml
cargo run --locked --quiet --manifest-path rust/Cargo.toml -- data/synthetic.txt > /tmp/qubit-input.txt
/tmp/qubit-exact < /tmp/qubit-input.txt
QUBIT_BINARY=/tmp/qubit-exact python -m unittest discover -s tests
OPENBLAS_NUM_THREADS=1 python -m qubit.experiment > results.json
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/web/. The static dashboard compares measured, precomputed simulation outputs; changing selectors does not execute quantum circuits.

## Methods

**1.0:** equal-weight cardinality-constrained mean-variance selection. For binary x with k selected assets, minimize 2 xᵀΣx/k² − μᵀx/k. Python verifies covariance PSD; C++ independently enumerates subsets; Rust checks the interchange format, dimensions, finiteness and symmetry.

**2.0:** diagonal QUBO energy normalizes the raw objective over all binary states and adds 2(Σx−k)². Its penalty exceeds the normalized objective range, so the exact energy minimizer is feasible.

**3.0:** NumPy complex statevectors, X mixer with penalty versus ordered ring of XY pair rotations on a uniform fixed-cardinality starting state. The latter is a product-form number-conserving mixer, not the exact exponential of the summed ring Hamiltonian. Three restarts of COBYLA, up to 90 objective evaluations each, p=1 or 2 layers. Independent bit-flip readout errors of 0%, 1%, 5% are applied to final probabilities. This is a readout channel, not a full device error model. We measure feasibility, optimal-state probability and best feasible cost in 256 seeded samples. Uniform feasible sampling and multi-start swap search are baselines.

**4.0:** ideal phase-estimation amplitude estimation in the Grover invariant subspace, using inverse QFT. A six-step risk-neutral binomial call option provides an exact finite-distribution reference. The ideal amplitude oracle is assumed, not built at circuit level. The experiment compares exact distribution QAE RMSE with direct-payoff and Bernoulli Monte Carlo (2,000 independent replications). Reports M−1 controlled Grover calls, 2M−1 ideal state-preparation/inverse calls and M classical samples separately. These are not equivalent hardware costs. Five strike values expose finite-register sensitivity.

**5.0:** cross-size benchmark (6, 8, 10, 12 assets; three generated instances each), classical parity, uncertainty/noise comparison, research landscape and static dashboard.

## Research context

See [international research and platform comparison](docs/RESEARCH.md) and [Spanish mathematical guide](docs/LEARNING_ES.md). The simulator is deliberately dependency-light; Qiskit and physical-device integration are future extensions. Results do not establish quantum advantage. Classical exact enumeration is exponential but very strong at these sizes; local search is a second baseline. Timings are simulator wall time, not quantum hardware runtime.

## Sources, license and limitations

Synthetic instances use seeded factors and diagonal idiosyncratic variance; covariance is PSD by construction. The original code and synthetic data follow the included MIT license. Papers and platform descriptions are linked, not redistributed. Financial objectives use abstract annualized expectations, no transaction costs, liquidity constraints, execution or market calibration. No actual market datasets or trades. The option reference is a finite tree, not continuous Black–Scholes. Uniform feasible state preparation is assumed and its physical cost is not measured. Full gate-level error, transpilation, hardware shots, error correction and oracle synthesis are outside this prototype.

## Measured results (local classical simulator)

The classical multi-start swap search reached the enumerated optimum in all 12 instances. No quantum advantage was demonstrated.

| Method | Mean feasible probability | Mean optimal probability | Feasible probability at 5% readout flip |
|---|---:|---:|---:|
| Uniform feasible | 100% | 1.73% | — |
| x_p1 | 56.72% | 1.08% | 45.79% |
| x_p2 | 73.41% | 1.56% | 53.98% |
| xy_p1 | 100.00% | 3.00% | 67.06% |
| xy_p2 | 100.00% | 3.04% | 67.06% |

The 6-step call reference at strike 105 is 7.3288383089068105. At 128 phase bins, ideal QAE RMSE is 0.136 versus direct-payoff MC 1.0605. Across the five strike values QAE is not uniformly better; the grid can resonate with some amplitudes. See results.json for all budgets and strike cases.
