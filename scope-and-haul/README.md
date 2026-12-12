# PredictiveAI-Lab

Applied mathematics, machine learning, optimization and software engineering projects by **Alejandro Ordóñez Ocaña**, mathematician (Universidad El Bosque, Bogotá; graduated August 2026).

The portfolio covers mobility, consumer economics, civil-service analytics, industrial operations, energy and quantitative research. Each project documents its reproduction procedure, data provenance, assumptions, experiments and limitations.

## Research and engineering

- Python, R, SQL, TypeScript, JavaScript, C++20 and Rust.
- Statistical modeling, numerical methods, computer vision, information retrieval, reinforcement learning and operations research.
- Evidence-first evaluation: distinguish synthetic scenarios, public historical data and validated real-world outcomes.
- Reproducible experiments, automated tests and clear interfaces. Projects remain research prototypes unless explicitly validated otherwise.

## Manufacturing research track

Three complementary decisions form one manufacturing workflow:

| Decision | Project | Evidence |
| --- | --- | --- |
| Schedule orders and allocate constrained resources | [CHRONOS](chronos-production/) | Synthetic workshop scenarios and a published job-shop benchmark |
| Inspect garment defects and evaluate human-assisted review | [PRISMA](prisma-industrial-vision/) | Archived research benchmark and synthetic pilot protocol |
| Retrieve workshop procedures and textile-care guidance | [VECTOR Taller](vector-taller/) | Synthetic retrieval benchmark and sourced textile-care catalog |

The projects are separate tools, not a deployed integrated production system. Factory performance requires prospective validation; no private employer data are used.

## Getting started

Select a project below and follow its README to install and reproduce its results. Source datasets retain their original terms; see each project for licensing and access details.

- [Portfolio engineering audit](docs/PORTFOLIO_AUDIT_2026-12-06.md)

## Applied intelligence projects

| Project | Domain | Methods | Status |
| --- | --- | --- | --- |
| [Tanquea Mejor](tanquea-mejor/) | Mobility and household economics | Open-data validation, geospatial analysis, 2026 regulatory references, historical and monthly price comparison, route-cost optimization | MVP v0.2.0 |
| [Sentinel Bogotá](sentinel-bogota/) | Public safety and community services | Citywide statistical indicators, survey comparison, data quality, reproducible reporting | MVP v0.3.0 |
| [Bitácora de Aseo Urbano](bitacora-aseo-urbano/) | Urban sanitation | Episode reconstruction, missing-data bounds and break-even analysis | Offline prototype with synthetic data |
| [Andén al Paso](andenalpaso/) | Public transit | Route-specific boarding stops, arrival boards and expiring community reports | Bogotá MVP |
| [Cuenta Clara](cuenta-clara/) | Consumer economics | Exact prize accounting, probabilistic baselines and prequential validation | Reproducible audit |
| [Pactum](pactum-negotiation-lab/) | Negotiation and economics | Q-learning, Nash bargaining, Pareto efficiency and paired simulation | Interactive MVP |
| [Strategic Simulation Lab](strategic-simulation-lab/) | Business continuity | Scenario simulation, Monte Carlo, CVaR and Pareto trade-offs | Interactive synthetic MVP |
| [AEGIS](aegis-civil-intelligence/) | Civil-service document review | NLP similarity, synthetic holdout evaluation and human review | Offline prototype |
| [FORTIS](fortis-service-continuity/) | Civil service continuity | Exhaustive integer allocation, Monte Carlo, CVaR and paired bootstrap | Offline synthetic MVP |
| [VOLTIS](voltis-energy-intelligence/) | Energy analytics | Forecasting, risk, solar storage, investment portfolios and cooperative game theory | Offline MVP v5.1 |
| [PRISMA](prisma-industrial-vision/) | Industrial visual inspection | U-Net, patch anomaly detection, uncertainty, SPC and quality-constrained decision economics | Research MVP v5.0 (pilot protocol) |
| [AXIOM](axiom-quant-risk/) | Quantitative research | C++20 Monte Carlo, Black-Scholes, CVaR, parallel computing and pybind11 | Research MVP v5.0 |
| [VECTOR Taller](vector-taller/) | Garment workshop knowledge retrieval | Rust ingestion, C++20 TF-IDF, LSA, approximate retrieval, evidence API, dashboard and textile stain guide | Research MVP v5.2 |
| [CHRONOS](chronos-production/) | Manufacturing operations | C++20 job-shop scheduling, Rust validation, genetic search, duration regression, shift calendars, CVaR, paired simulation and Pareto frontier | Research MVP v5.0 |
| [QUBIT](qubit-finance/) | Quantum finance research | C++20 exact selection, Rust validation, QUBO, QAOA statevector mixers, readout noise and ideal amplitude estimation | Research MVP v5.0 |
| [Canasta Mayorista](canasta-mayorista/) | Food procurement | SIPSA provenance, weekly backtesting and budget intervals | MVP with synthetic benchmark |
| [Scope & Haul](scope-and-haul/) | Remodeling operations | Flooring estimates, dependency scheduling, cost reconciliation and constrained delivery consolidation | MVP v2.0 |

## Carton purchasing

Choose a purchase mode to price three rooms using the same flooring SKU. Enter
the measured area per room and the supplier's coverage and price per carton.
The waste allowance is applied before rounding. Shared purchasing rounds once
for the whole job. Separate allocation rounds each room independently.
The selected strategy updates the material line, selling price and operations
pilot. Surplus is measured relative to the requirement including waste.

The synthetic example requires 550 sq ft including waste. At 24 sq ft and
$76.80 per carton, it takes 23 shared cartons ($1,766.40) or 24 separate
cartons ($1,843.20). The model uses area coverage and does not lay out boards
or guarantee that offcuts can be reused. Verify product and lot compatibility.

Reference: [Armstrong flooring carton estimating guide](https://www.homedepot.com/hdus/en_US/DTCCOM/HomePage/Brand_Pages/Armstrong/Docs/armstrong_flooring_guide.pdf).

## Change order pilot

Calculate the quote, set the delivery delay and accept the estimate. Acceptance
locks the inputs in memory. Record one proposal with separate incremental cost,
customer charge and serial days before installation. Pending and rejected orders
leave the baseline intact. Approval updates the customer printout, projected
margin and finish day once. The original breakdown and synthetic operations
scenario stay visible as references. Save a PDF before refreshing the page.

Synthetic example with shared cartons and a one-day delay: adding $240 in cost,
$320 in revenue and two days moves the quote from $4,475.20 to $4,795.20 and
the finish from day 4 to day 6. Decisions are local simulations without signatures,
persistent storage or external notifications.
