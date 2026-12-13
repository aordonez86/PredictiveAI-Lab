# Scope & Haul 3.0

A local flooring contractor pilot for estimating, job tracking, bidding and
reusing materials. Prices, competitor scenarios and schedules are synthetic.
Use project codes only. No external data, accounts or credentials are required.

## Try it

From this directory run `python3 -m http.server 8000 --bind 127.0.0.1` and open
http://127.0.0.1:8000. Use the same browser profile and origin to reopen jobs.
Run `node --test *.test.mjs` with Node 22+. The browser smoke test uses Chrome,
playwright-core 1.51.1 and port 8177 as shown in the [workflow](../.github/workflows/scope-and-haul.yml).

1. Enter area, waste, labor and material costs. Alternatively select shared or
   separate cartons for three rooms. Shared allocation assumes compatible lots.
   At 170, 170 and 160 sq ft with 10% waste and 24 sq ft per carton, shared
   purchasing needs 23 cartons versus 24 separately. Check cut feasibility.
2. Compare discounts in BIDWISE. The estimate uses integer cents per line and
   rounds cost divided by one minus target contribution margin up to a cent.
   Taxes, overhead and permits require separate review.
3. Accept under a unique job ID with customer and supplier codes. Record
   multiple changes, deciding each before the next. Approved changes add time,
   cost and revenue once. The customer print view excludes internal figures.
4. Record receipts by unique reference per job. The balance is approved sales
   less payments. Projected contribution is approved sales less estimated cost.
   These are simulated records, without payment processing or signatures.
5. Create another job with New estimate. In RECLAIM enter +3 unopened cartons
   on A and -2 on B using the same SKU, lot and pack code. At $75 per carton
   on B, the plan avoids $150 in gross purchases. Confirm transfers separately.

## Models and evidence

- BIDWISE models a first-price procurement game against fixed synthetic rival
  minima. A strict lower bid wins. For each whole discount from 0 to 30 percent
  satisfying the margin floor, a Beta(1,1) prior gives posterior mean
  (wins + 1)/(observations + 2). Rank by that mean times contribution assuming
  zero payoff on loss. On the default eight observations, 6% leads at $678.94
  expected contribution. This is an in-sample best response, not an equilibrium
  or calibrated market forecast. Saved jobs use the original bid for comparison.
- RECLAIM maximizes gross replacement value within each interchangeable group
  by filling the highest unit costs first. Moving one box from a lower to a
  higher unmet value cannot reduce the objective. Transport, condition checks
  and stock reservations remain outside the simulation.
- Operations uses elapsed days and finish-to-start constraints. Its illustrative
  cost close and dispatch are separate from job receipts. One vehicle serves
  up to five orders with capacity and hard time windows. The synthetic comparison
  uses 72 miles independently versus 28 pooled, including 36 versus 10 empty.
- IndexedDB stores estimates and history locally. Revision checks reject stale
  writes in one transaction. Clearing browser data removes records. This
  single-device prototype has no cross-device synchronization or backup.

## References

[Armstrong carton guide](https://www.homedepot.com/hdus/en_US/DTCCOM/HomePage/Brand_Pages/Armstrong/Docs/armstrong_flooring_guide.pdf),
[Buildertrend scheduling](https://buildertrend.com/help-article/schedule-overview/),
[Buildertrend costing](https://buildertrend.com/help-article/job-costing-budget-overview/),
[OR-Tools routing](https://developers.google.com/optimization/routing/vrptw).
The demo generates its own examples and redistributes no third-party datasets.
