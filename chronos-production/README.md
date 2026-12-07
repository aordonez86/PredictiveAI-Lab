# CHRONOS — Production scheduling laboratory

A C++20 job-shop optimization prototype for workshop and manufacturing planning. It compares two deterministic construction heuristics and a genetic algorithm, with Rust input validation, independent Python schedule verification and a static Gantt dashboard. A separate synthetic supervised regression experiment illustrates processing-time estimation.

## Reproduce

Requirements: C++20 compiler, Rust 1.74+, Python 3.12, NumPy 2.3.5 for regression only.

```sh
cargo test --locked --manifest-path rust/Cargo.toml
cargo run --locked --quiet --manifest-path rust/Cargo.toml -- data/workshop.txt > /tmp/chronos-input.txt
g++ -std=c++20 -O2 -Wall -Wextra -Werror src/main.cpp -o /tmp/chronos
/tmp/chronos /tmp/chronos-input.txt genetic 42 100
python tests/evaluate.py /tmp/chronos > results.json
python -m pip install -r requirements.txt
python tests/duration_model.py > duration-results.json
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/web/ for the Gantt chart. The browser displays precomputed schedules from results.json; it does not rerun the optimizer. Select ordered, shortest operation, or genetic. The CLI accepts a benchmark instance, method, seed and generation budget.

## Mathematical model

Each job is an ordered chain of operations. Each machine processes at most one operation at a time. Operations cannot be preempted. The objective is minimum makespan, the maximum completion time. All jobs are available at time zero. A lower bound is the maximum of the longest job processing sum and largest machine workload.

The chromosome repeats each job ID once per operation. Its nth occurrence denotes the nth operation of that job. An earliest-feasible-insertion decoder respects precedence and machine capacity. Crossover copies selected job IDs from one parent and fills remaining slots using the other parent's ordering; swap mutation preserves multiplicities. The population retains its two best solutions and starts with both deterministic heuristics. The heuristic named shortest selects the next operation with shortest duration among unfinished jobs during construction, not a real-time dispatch policy. A genetic result need not be optimal.

```mermaid
flowchart TD
 A[Job-shop instance] --> B[Rust validation]
 B --> C[C++ chromosome decoder]
 C --> D[Heuristics and genetic search]
 D --> E[Independent Python feasibility checks]
 E --> F[JSON and Gantt chart]
```

## Data and evaluation

The workshop example (6 jobs, 4 machines) and ten additional instances (8 jobs, 5 machines) are original synthetic instances, distributed under the accompanying MIT license. Five stochastic seeds per extra instance, fixed population of 48 and 100 generations. The verified schedules satisfy every operation, precedence, duration and machine capacity constraint. The regression example fits least squares on 900 synthetic operations and evaluates 300 held-out simulated operations. Its known generator is intentionally simple and its errors do not establish predictive accuracy on real factories. Predicted durations are not yet connected to the optimizer.

The external Fisher–Thompson FT06 benchmark (6 jobs, 6 machines) was also evaluated with 10 seeds and 200 generations. Its published optimum is 55. Its raw instance is not redistributed here because the source repository did not provide a LICENSE in the inspected path. Obtain an authorized copy from [JSPLIB FT06](https://github.com/tamy0612/JSPLIB/blob/master/instances/ft06) and run:

```sh
python tests/benchmark_ft06.py /tmp/chronos /path/to/ft06
```

Benchmark provenance: [OR-Library job shop](https://people.brunel.ac.uk/~mastjjb/jeb/orlib/jobshopinfo.html), [JSPLIB metadata](https://github.com/tamy0612/JSPLIB/blob/master/instances.json). Algorithmic reference: [A Genetic Approach to the Job Shop Scheduling Problem with Interval Uncertainty](https://pmc.ncbi.nlm.nih.gov/articles/PMC7274742/). This implementation is independent and uses deterministic durations.

## Limitations

No personnel availability, shift calendars, due dates, machine breakdowns, setup times, parallel alternatives or material inventory. Time units are abstract. The Rust tool validates an integer format (one operation per machine for every job). Runtime and randomized sequences vary by compiler/library; compare feasibility and objective, not bit-identical schedules between platforms. The dashboard is a research visualization. No real customer data or productivity claims.

## Measured results

| Workshop method | Makespan |
|---|---:|
| ordered | 48 |
| shortest | 53 |
| genetic | 39 |
| Lower bound | 34 |

Mean reduction against the stronger heuristic on each of ten synthetic instances: 27.43%. FT06 best 55, optimum 55, ten runs [55, 55, 55, 58, 55, 55, 55, 55, 55, 55]. Synthetic duration MAE: constant baseline 6.385, regression 1.727. See the three results JSON files.

## Version 5.0 — constrained and risk-aware production planning

The original C++ genetic solver and Rust validator remain independently usable. Python extends the serial schedule generator to release dates, due dates, priorities, worker skills, shift intervals and fixed machine routes, with C++ providing one seed chromosome. The original Rust validator covers the classic job-shop instance, not the new JSON scenario configuration.

```sh
python -m pip install -r requirements.txt
python -m chronos.experiment /tmp/chronos > results-v5.json
CHRONOS_BINARY=/tmp/chronos python -m unittest discover -s tests -p test_v5.py
python -m http.server 8000 --bind 127.0.0.1
```

Open http://127.0.0.1:8000/web/planning.html. Choose a policy and view machine or worker allocations, metrics and the Pareto frontier. Modify data/scenario.json and rerun the experiment to recalculate. The dashboard displays precomputed results for the checked-in scenario, not live optimization.

### Stages and differentiators

- 2.0: earliest feasible insertion with simultaneous machine and qualified-worker availability; non-preemptive operations must fit within a shift. Weighted tardiness is measured against job deadlines.
- 3.0: a synthetic regression model trained on 900 examples predicts operation durations; 300 held-out examples measure error. Predictions feed nominal scheduling.
- 4.0: paired Monte Carlo duration perturbations and machine downtime. Fixed machine and worker order is replayed without advancing planned starts. A scenario is assumed known during replay, so this is an anticipatory stress test, not a fully online breakdown process. Failed runs count separately and receive an explicit 10,000-unit penalty.
- 5.0: compare nominal cost minimization and CVaR90 minimization, approximate Pareto frontier, independent 100-scenario evaluation, paired bootstrap interval and Gantt visualization.

The cost is makespan plus twice priority-weighted tardiness by default (configurable in the JSON). CVaR90 averages the highest 10% of empirical costs. The candidate pool includes fixed job order, earliest due date, C++ genetic seed and 60 mutations. Pareto points are non-dominated **within that pool**; no global optimality claim. Twenty scenarios are used for plan selection, with separate seeds for 100 test scenarios. All feasible schedules and replays are independently checked for duration, precedence, resource exclusivity, skills, shifts and downtime. All data and results are synthetic; the cost units are abstract, not COP.

References:
- [Simulation modeling and analysis of due-date assignment methods and scheduling decision rules](https://www.sciencedirect.com/science/article/pii/S092552731000349X)
- [Stability-oriented evaluation of rescheduling strategies](https://www.sciencedirect.com/science/article/pii/S0166361507000681)

### Version 5 measured results

| Held-out metric | Nominal policy | Robust policy |
|---|---:|---:|
| Mean cost | 810.01 | 684.64 |
| CVaR90 | 1277.70 | 1140.70 |
| Mean feasible makespan | 229.79 | 218.10 |
| Mean feasible on-time fraction | 36.67% | 57.00% |
| Failed runs | 0 | 0 |

The robust policy reduced mean cost by 125.37 units (paired bootstrap 95% interval 73.47–176.72) and won 70 of 100 scenarios. It has worse nominal weighted tardiness, demonstrating a trade-off. These results describe this simulated scenario and are not evidence of factory savings. Regression MAE 1.788 vs constant baseline 6.473 simulated minutes.

### Independent nominal comparator audit (2026-12-06)

The historical v5 results remain unchanged. A supplied chromosome was independently decoded against the recorded nominal durations, with all 24 operations verified. It has makespan 173, zero weighted tardiness and nominal cost 173; this is a feasible comparator, not an optimality certificate.

Run `python -m chronos.audit_comparator > audit-comparator-results.json`. All three fixed plans are evaluated on the same 200 fresh synthetic scenarios (seeds 2000–2199, separate from original tuning and test seeds).

| Plan | Nominal cost | Fresh mean cost | Fresh CVaR90 | Failed replays |
|---|---:|---:|---:|---:|
| Historical nominal | 324 | 785.615 | 1191.60 | 0/200 |
| Historical robust | 460 | 700.845 | 1221.45 | 0/200 |
| New nominal comparator | 173 | 626.855 | 1417.15 | 0/200 |

The new comparator improves mean cost but has higher tail cost than either historical plan; neither historical policy is universally preferable. The paired mean cost reduction versus historical robust is 73.99 (95% bootstrap interval 36.65–110.46). These are conditional synthetic results; replay assumes outage information in advance, not online rescheduling. The original dashboard displays the historical two-plan experiment. See [audit results](audit-comparator-results.json) for all three plans.

Reference: [Google OR-Tools job-shop model](https://developers.google.com/optimization/scheduling/job_shop). No CP-SAT solve or certified bound was performed in this audit.
