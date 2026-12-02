# Architecture

- src/ingest.py: deterministic conversion from the licensed source archive to hourly snapshot.
- src/model.py: validated data loader, temporal feature construction, forecasting, exact schedule enumeration and held-out evaluation.
- data/hourly.json: attributed derived snapshot.
- public/report.json: generated evaluation and per-day profiles.
- public/index.html: dependency-free Spanish dashboard with day selection and accessible hourly table.
- tests/test_model.py: data, leakage, energy conservation, optimality and replay constraints.

Modules execute locally without keys or external calls. A future provider may normalize measurements and billing assumptions into the same hourly contract after validation. No connection to meters or equipment.
