# Scope & Haul 6.0

A local remodeling contractor pilot for room-level material planning, estimating,
job tracking, bidding and material reuse. The committed product offers remain
synthetic. Authorized retailer connectors are disabled until their credentials
or licensed feeds are supplied outside the repository. Use project codes only.

## 6.0 room material planner

Open `materials.html` to select a bathroom, kitchen, bedroom, living room or
laundry room. Enter dimensions and scope choices. The planner produces a
traceable material schedule with quantities, formulas, compatibility notes and
trade-review gates. The bathroom template covers floor and shower tile,
waterproofing, mortar, grout, drain, valve and trim, toilet, vanity, plumbing
connections, ventilation, GFCI, primer, paint, protection and cleanup supplies.

The market panel supports three explicitly different evidence sources:

- Lowe's partner API for store-level catalog, price and inventory. It requires
  an approved partner ID and short-lived bearer token.
- Home Depot's authorized daily affiliate feed after normalization to the
  documented local schema. The interface labels it as daily rather than live.
- Another retailer's written-authorized quote or feed through the same local
  normalized format.

The ZIP field supports Florida-wide searches. Ocala stores are convenient
presets, while an empty store ID allows ZIP-level results when the provider
supports that mode.

Every offer retains provider, retailer, product ID, declared store, declared ZIP code, observed
time, source frequency, stock state, package coverage and product URL. An
extended material subtotal is calculated only when unit or package coverage is
explicit. Missing coverage remains visible instead of using an inferred
conversion. Prices exclude tax, delivery and labor.

The committed synthetic button tests the interface without external calls and
marks every row `SYNTHETIC DEMO`. See [retailer data](docs/RETAIL_DATA.md) and
[room templates](docs/ROOM_TEMPLATES.md) for the contracts and assumptions.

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
  writes in one transaction. Clearing browser data removes records. Use the portfolio panel for explicit backups and shared snapshots.

## References

[Armstrong carton guide](https://www.homedepot.com/hdus/en_US/DTCCOM/HomePage/Brand_Pages/Armstrong/Docs/armstrong_flooring_guide.pdf),
[Buildertrend scheduling](https://buildertrend.com/help-article/schedule-overview/),
[Buildertrend costing](https://buildertrend.com/help-article/job-costing-budget-overview/),
[OR-Tools routing](https://developers.google.com/optimization/routing/vrptw).
The demo generates its own examples and redistributes no third-party datasets.

## Portfolio and device transfer

The original IndexedDB database remains available at the same origin. Use
Portfolio → Backup before changing browsers or hosts. The JSON contains all job
records in plaintext. Restore accepts version 1 exports up to 2 MB and rejects
missing local IDs, older revisions or conflicting equal revisions. A newer job
replaces the older version. Use a single writer and keep both backups before
switching devices. The English customer estimate is separate from bilingual
operator controls. Detailed scenario output remains in English.

For a shared demo and authorized catalog access use Node 24 and PostgreSQL 16 with a dedicated empty database.
Install the driver with `npm install --no-save --ignore-scripts pg@8.16.3`.
Set DATABASE_URL in your environment and set SCOPE_TOKEN to a random secret
of at least 32 characters shared only with authorized demo devices. Start
`node --experimental-strip-types server.mts` and open http://127.0.0.1:8177.
The API listens on loopback. Other devices require a trusted HTTPS reverse
proxy to that same server. Keep credentials outside the repository.

Enter the token in the Portfolio panel. Upload writes a single snapshot.
Fetch imports the latest snapshot. GET /api/snapshot returns revision and
payload. PUT requires the last known revision in If-Match and returns 409
on conflict. Both require a bearer token. No automatic background merge,
per-user accounts or hosted deployment is included. Use synthetic records.
The workflow tests a second isolated Chrome session against PostgreSQL.

Copy `.env.example` to a private deployment configuration. Lowe's credentials,
Home Depot feed paths and other retailer feed paths must remain outside source
control. The catalog endpoint is same-origin, bearer-authenticated, limited to
20 requests per user per minute, bounded to 40 material queries and cached for
five minutes. It accepts only the official Lowe's HTTPS host. Provider failures
are returned separately and never replaced with invented offers.

## RECLAIM Logistics

Save compatible positive and negative inventory on different jobs. Refresh
routes in Portfolio, then enter each fixed trip cost and per-box handling fee.
The exact bounded search maximizes avoided purchases less trip and handling
costs over integer quantities, respecting supply and demand. It can skip
every route. Each active pair requires one dedicated trip with enough capacity.
The solver rejects more than one million candidate combinations. It does not
model shared trucks, stop sequencing or live mileage. The old gross allocation
is available separately. A synthetic ten-box transfer at $85 each with $180
fixed cost and $9 handling per box saves $580 net. A $75 destination with
$10 fixed and identical handling instead yields $650. Run the tests to replay.

## 5.0 pilot

For a shared team, set SCOPE_USERS to a JSON array of records with name,
role (viewer or editor) and key (unique random bearer token, at least
32 characters). This overrides SCOPE_TOKEN. Viewers can fetch the entire
team portfolio but cannot publish changes. Local edits remain possible.
Use separate browser profiles per person, TLS behind a reverse proxy,
and keep keys outside source control. The server still binds to loopback.

Fetch before editing, then upload. After a 409 fetch again, review and
upload. Independent changes to receipts, orders and job details merge
against the last shared copy in browser storage. Conflicting edits within
a group stop the import. Export both copies and reconcile manually in
separate profiles. File recovery requires an empty profile. Existing v4
profiles with divergent copies require manual reconciliation too.
The summary reports booked contribution before overhead at page load.
Reload after edits. This synthetic pilot has no hosted service or user
administration UI.

