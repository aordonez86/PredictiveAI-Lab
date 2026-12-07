# Research landscape

Research checked 7 December 2026. These examples describe public work by institutions, not a ranking of national capabilities. Product descriptions and experiments use different datasets and tasks, so their reported figures are not comparable to this prototype's outputs.

| Region | Primary source / platform | Evidence and design implication |
|---|---|---|
| United States / UK | [IBM and HSBC corporate bond trial](https://www.ibm.com/quantum/blog/hsbc-algorithmic-bond-trading), [HSBC release](https://www.hsbc.com/news-and-views/news/media-releases/2025/hsbc-demonstrates-worlds-first-known-quantum-enabled-algorithmic-trading-with-ibm) | Hybrid experiment on bond inquiry fill prediction, announced September 2025. Reported improvement up to 34% for that prediction task, not portfolio returns or general advantage. QUBIT uses an auditable offline benchmark rather than production trading. |
| United States / UK | [JPMorganChase, OQC and AMD collaboration](https://www.jpmorganchase.com/about/technology/blog/oqc-jpmc-amd-quantum-ai-platform) | Research infrastructure for hybrid applications, including portfolios. The announcement is research intent, not demonstrated investment performance. |
| IBM ecosystem | [Qiskit Finance formulation](https://qiskit-community.github.io/qiskit-finance/tutorials/01_portfolio_optimization.html), [Global Data Quantum portfolio function](https://qiskit.qotlabs.org/docs/guides/global-data-quantum-optimizer) | Binary mean-variance formulation and commercial dynamic portfolio function. QUBIT exposes the objective, penalty, constraint-preserving mixer and exact classical reference. |
| China | [UESTC journal, hard-constraint warm-start QAOA (2025)](https://www.juestc.uestc.edu.cn/article/doi/10.12178/1001-0548.2024162?viewType=citedby-info) | Investigates hard constraints and warm starts. QUBIT tests a number-conserving mixer and compares it with a penalty-based X mixer; it does not reproduce the paper's warm-start method. |
| Japan | [NEDO finance use cases](https://www.quantum-computing-use-cases.nedo.go.jp/english/use_cases/finance/) | Includes Fujitsu Digital Annealer studies. Quantum-inspired classical hardware is a distinct technology from gate-based quantum circuits. |
| Canada / US | [D-Wave portfolio annealing use case](https://www.dwavequantum.com/resources/application/financial-portfolio-optimization-using-quantum-annealing/) | Annealing is another optimization approach; the vendor case is not a reproducible benchmark for QUBIT. |
| International research | [Stopfer and Wagner, 2025](https://arxiv.org/abs/2509.17876) | Reports strong classical mixed-integer and problem-specific heuristic performance on large instances. QUBIT includes exact enumeration and multi-start swap search to avoid weak baselines. |
| US / European research | [Stamatopoulos et al., option pricing](https://quantum-journal.org/papers/q-2020-07-06-291/) | Amplitude estimation offers a theoretical query-complexity improvement under oracle assumptions. QUBIT simulates finite-tree amplitude estimation and compares direct-payoff MC, reporting finite-budget behavior. |

## Distinguishing research questions

1. What fraction of probability lies in the feasible cardinality subspace before and after readout errors?
2. Does the best of a fixed number of shots improve over uniform feasible sampling or classical local search?
3. How does the theoretical amplitude-estimation query budget translate into error at different strikes and register sizes?
4. What remains when realistic state preparation, gate decomposition, noise, classical optimization and data access are accounted for?

The project is an educational comparator with transparent negative as well as positive results. It neither reproduces those platforms' proprietary algorithms nor evaluates their hardware directly. The simulated data are original and have no connection to actual financial instruments.
