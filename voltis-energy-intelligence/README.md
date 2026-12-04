# VOLTIS — Energy Intelligence & Flexibility Optimization

A day-ahead appliance-load forecasting benchmark and an exact scheduler for two hypothetical flexible tasks. Designed as a small, reproducible energy analytics prototype.

## Quick start

Python 3.12 recommended. Install pinned dependencies from the project directory:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python src/model.py
python -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open http://127.0.0.1:8000. The dashboard works with the committed report even without the Python model dependencies. Stop the server with Ctrl+C.

## Data and results

Candanedo, L. (2017). Appliances Energy Prediction [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5VC8G. CC BY 4.0. The measured appliance energy was aggregated into hourly totals, excluding incomplete days. It covers a single Belgian low-energy home in 2016, not Colombian enterprise demand. See [data provenance](docs/DATA_SOURCES.md).

74 training days, 27 calibration days and 28 held-out days (672 hourly predictions). The first seven complete days provide lag features only. Models use information available at the start of each day; prior observed test days can supply lag features. No refitting on test observations.

| Model | Test MAE (kWh) | RMSE (kWh) | WAPE |
|---|---:|---:|---:|
| Daily naive | 0.267262 | 0.485207 | 46.73% |
| Weekly naive | 0.251533 | 0.472857 | 43.98% |
| Ridge | 0.228480 | 0.378732 | 39.95% |
| Histogram gradient boosting | 0.269585 | 0.424473 | 47.13% |

Ridge was selected using calibration MAE. Empirical hourly interval coverage on the test period was 91.22%. The interval is based on calibration residuals; it is not a guaranteed simultaneous-day confidence bound.

A separate hypothetical COP tariff and two additional tasks were applied to the observed appliance load. The simulated cost fell from COP 388,837.90 to COP 358,709.90 (7.75%) over the test period. The observed hourly load limit was exceeded on 17 baseline days and 7 optimized days. These are simulation outputs, not measured monetary savings or a customer tariff.

## Architecture

```mermaid
flowchart TD
    A[UCI archive] --> B[Hourly validation and aggregation]
    B --> C[Temporal splits]
    C --> D[Forecast benchmark]
    D --> E[Calibration interval]
    E --> F[Exact scheduling]
    F --> G[Held-out replay]
    G --> H[JSON and dashboard]
```

## Scope

Version 1 focuses on the 24-hour forecast and scheduling experiment. Seven-day forecasting, real tariffs, market participation, industrial control and multi-client aggregation require separate validated inputs and future releases. See [model](docs/MATHEMATICAL_MODEL.md), [architecture](docs/ARCHITECTURE.md), [deployment](docs/DEPLOYMENT.md), and [model card](docs/MODEL_CARD.md).

## Version 2: scheduling under uncertainty

```sh
python src/risk.py
```

Open [public/risk.html](public/risk.html) through the local HTTP server. Compare reference, point, interval and CVaR schedules for four analytical penalties. Empirical day-level residual scenarios use calibration data exclusively. On the held-out period, CVaR and point scheduling produced identical reported costs and excess, so the added complexity did not demonstrate a benefit under the studied assumptions. See [risk model](docs/RISK_MODEL.md) for definitions, results and limitations.

## Version 3: solar and storage

```sh
python src/storage.py
```

Open [public/storage.html](public/storage.html) through the local HTTP server. The same historical consumption is replayed against 12 hypothetical solar and battery sizes. A causal self-consumption policy is compared with a perfect-foresight linear programming benchmark. The dashboard includes hourly energy balance, equivalent charge cycles, total and incremental battery NPV, and annual savings sensitivity. Under the assumed prices and annualization, all tested batteries have negative incremental NPV compared with the matching PV-only system. See [storage model](docs/STORAGE_MODEL.md) for assumptions and limitations.

## Version 4: multi-business investment portfolio

```sh
python src/portfolio.py
```

Open [public/portfolio.html](public/portfolio.html) through the local HTTP server. Three synthetic businesses share a hypothetical capital budget. Exact enumeration compares equal individual ceilings and pooled allocation, selecting on calibration days and evaluating on independently generated days. There is no shared electrical network or market participation. See [portfolio model](docs/PORTFOLIO_MODEL.md).

## Version 5: cooperative procurement economics

```sh
python src/aggregation.py
```

Open [public/aggregation.html](public/aggregation.html) through the local HTTP server. The new simulator uses a synthetic group discount, commission sensitivity, an empirical break-even fee selection rule, exact Shapley values and a max-min coalition-slack linear program. It evaluates 120 independent synthetic periods and reports customer savings separately from aggregator margin. Under the base assumptions, the selected 20% fee covers the illustrative operating cost on 119 of 120 test periods; a 50% discount reduction eliminates that viability. See [aggregation model](docs/AGGREGATION_MODEL.md).

## Colombia tariff validation

Run `python src/colombia.py`, then open `/colombia.html` on the local server. The EPM historical industrial/commercial regulated tariff snapshot (2016–2021, CC BY-SA 4.0) and separate official November 2026 reference are used for an illustrative replay. A constant unit price offers no pure time-shifting saving. See [provenance and limits](docs/COLOMBIA_VALIDATION.md).
