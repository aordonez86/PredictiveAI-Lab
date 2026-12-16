# LUMEN

LUMEN is a reproducible allocation audit for tutoring and laboratory sessions.
It compares first-in-first-out, seeded lottery and a transparent min-cost-flow
policy on synthetic requests.

## Reproduce

Use Python 3.12 standard library from this directory.

    python -m unittest -v
    python evaluate.py

Open `index.html`. The benchmark uses 20 frozen generation seeds, 100 synthetic
students and 20 sessions per seed. `results.json` includes every run. The
example decision file uses anonymous synthetic codes and short explanations.

The optimizer gives every feasible assignment a large common value, then adds
urgency and preference-rank terms. It searches group-B bonuses from 0 through
500 in fixed increments and selects maximum coverage, then the smallest
absolute coverage-rate gap, then utility. This is a documented policy search.
It is not a proof that the resulting allocation is legally or ethically fair.

Across the frozen benchmark, LUMEN averaged 0.899 coverage, 3.216 assigned
urgency, 0.253 zero-based preference rank and a 0.056 absolute group coverage
gap. FIFO averaged 0.875, 2.982, 0.338 and 0.062 respectively. These are
simulation results and do not establish effects in an educational institution.

All people, groups, submission times and preferences are generated locally.
Deployment requires community-defined priorities, accessibility review,
appeals, data-minimization controls and prospective evaluation. Sensitive
attributes should be restricted to authorized aggregate auditing.
