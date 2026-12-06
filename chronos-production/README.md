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
