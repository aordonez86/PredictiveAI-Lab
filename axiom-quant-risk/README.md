# AXIOM — Quantitative Risk Engine

A C++20 numerical research engine for exact terminal geometric Brownian motion (GBM), Monte Carlo estimation, antithetic variance reduction and cross-language benchmarking. All parameters and Gaussian draws are synthetic. No market feeds, brokerage integration or investment recommendations.

## Build and run

CMake 3.20+, C++20 compiler (GCC or Clang), Python 3.10+ for benchmark and dashboard server. No external C++ dependencies.

```sh
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
ctest --test-dir build --output-on-failure
./build/axiom_mc 100 0.05 0.2 1 1000000 42
python3 scripts/benchmark.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open http://127.0.0.1:8000. CLI arguments are spot, annual drift, annual volatility, years, even path count and unsigned seed. The optional benchmark file mode uses a whitespace-separated list of normal draws, spot and volatility; drift=.05 and years=1. The C++ standard random engine is seeded, but normal_distribution sequences need not match across implementations. The shared-draw benchmark provides numerical parity.

## Mathematical model

For GBM, S(T) = S(0) exp((mu - sigma²/2)T + sigma sqrt(T) Z), Z standard normal. Expected terminal value is S(0) exp(mu T). Variance is E[S(T)]² expm1(sigma² T). Sample mean and variance are calculated using Welford updates. Antithetic pairs use the average of values at Z and -Z; statistical uncertainty is computed across independent pair averages, not individual correlated paths. Both methods use the same even number of simulated paths.

Approximate 95% confidence intervals use mean ± 1.959964 standard errors. They are asymptotic simulation uncertainty, not prediction intervals for asset prices. One simulation may fall outside the interval. The benchmark evaluates 100 independent seeded simulations at 10,000 paths and reports empirical coverage.

## Benchmark

Compare the same scalar Welford algorithm over identical generated normals in compiled C++ and scalar Python. Median of five measured kernel repetitions excludes file I/O, setup and random-number generation. Test numerical parity by tolerance at 10k, 100k, 1m paths. Platform and versions are recorded, and performance depends on machine/compiler/load. No comparison to optimized NumPy or GPU is claimed. See public/report.json for the measured run.

## Architecture

```mermaid
flowchart TD
    A[Synthetic parameters] --> B[C++ GBM kernel]
    B --> C[Welford statistics]
    C --> D[Analytic comparison]
    A --> E[Shared normal draws]
    E --> B
    E --> F[Python scalar benchmark]
    D --> G[JSON report]
    F --> G
    G --> H[Local dashboard]
```

## Next versions

European option pricing, portfolio risk measures and optimization, parallel benchmark, Python bindings. The v1 model assumes constant drift/volatility and lognormal terminal values. It does not include market calibration, transaction costs, liquidity, jumps, correlations, or stochastic volatility. See [numerical notes](docs/NUMERICS.md).

### Measured reference run

At 1,000,000 paths the analytic mean is 105.12710964. Ordinary Monte Carlo estimates 105.15958089 (SE 0.02123072); antithetic estimates 105.11662584 (SE 0.00417626). The empirical estimator variance ratio is 25.84. The antithetic 95% interval happens to miss the analytic mean in this single draw; across 100 seeded trials, empirical coverage is 97/100 ordinary and 94/100 antithetic. In the recorded GNU 14.2.0 run, C++ scalar kernels were about 13.35× and 15.62× faster than the corresponding Python scalar loops. Exact timings are machine-specific.
