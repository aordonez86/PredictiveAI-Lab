# Strategic Simulation Lab

A civil business-continuity tabletop exercise for a fictional Colombian distributor affected by natural rainfall. Designed for Applied Intelligence Lab, with an accessible Spanish offline interface. All company quantities, prices and severity probabilities are synthetic. The model is an educational analysis and decision rehearsal.

## Run

Python 3.12 and Node 22+ (standard libraries only).

```sh
python evaluate.py
python build.py
python -m unittest discover -s tests -v
node tests/parity.js
```

Open index.html in a modern browser. Select severity, restart, record a reason and purchase decision for each day. Download the JSON log and run `python report.py decision-log.json` for independent replay, CSV and Markdown after-action report. See FACILITATOR.md for the workshop and evaluator rubric.

## Model

Daily demand and supply are synthetic independent integer draws conditional on a severity category. Three categories have equal probability in this experiment. A disruption begins on day 3 and lasts 2, 4 or 6 days; regular supply is scaled to 75%, 50% or 25%. The rest of the horizon uses the normal supply distribution. The decision is made with today's demand and regular supply disclosed, never future observations.

Inventory plus incoming replenishment plus regular supply is allocated FIFO to outstanding orders and new demand. New purchases arrive one day later. New orders fulfilled on their arrival day define on-time service. Backlog is carried rather than treated as lost sales. Procurement spend is constrained to COP 10m; stock carrying and backlog penalties are separate modeled expenses. No orders can arrive after the horizon. Recovery is the first of two consecutive post-disruption days meeting the daily 85% service criterion and backlog <=10. Absent recovery is censored.

## Validation protocol

Fixed baseline buys zero. Threshold baseline buys up to 25 units if projected end inventory after backlog is <25. The risk-aware policy selects a projected-inventory threshold and order size from a finite grid using training seed 42 over 1,000 paths: minimize mean modeled cost + 0.25 × average of the worst 10% costs, subject to mean on-time service >=85%. This is scenario-based risk-aware optimization, not a guarantee of worst-case feasibility. The budget is enforced for each path. If no candidate satisfies the service constraint, the result explicitly records no selected policy.

Independent seed 20261130 generates 3,000 test paths. Policies receive identical exogenous paths. Separate severity sensitivity uses 500 paths per category. Paired normal confidence intervals condition on the selected policy and assumed distribution. The calibration Pareto frontier compares procurement expenditure and service; neither variable is a claimed real client utility.

| Policy | On-time service | Mean modeled COP cost | CVaR90 COP cost |
|---|---:|---:|---:|
| Fixed | 62.98% | 15,152,914 | 39,548,153 |
| Threshold | 75.28% | 12,442,523 | 31,685,080 |
| Risk-aware | 85.21% | 10,700,059 | 22,113,223 |

Risk-aware versus fixed difference: -4,452,856 COP (approximate paired 95% interval -4,776,468 to -4,129,244). Recovery was not observed within the horizon in 31.73% of risk-aware paths. All results are synthetic, conditional on the assumed costs and model. No claim of achieved business savings.

## Sources and limitations

- [UNGRD Emergencias V2](https://www.datos.gov.co/Ambiente-y-Desarrollo-Sostenible/Emergencias-UNGRD-V2/2343-nuqp): 6,506 reported 2025 records including 721 flood-labeled records, queried 2026-11-30. Context only, not a calibrated firm-level distribution.
- [IDEAM observations](https://ideam.gov.co/nuestra-entidad/meteorologia/datos/observados) and [RNDC aggregate statistics](https://plc.mintransporte.gov.co/Estad%C3%ADsticas/Carga-Modo-Terrestre/Carga-mensual-RNDC): candidates for later calibration, not used in the numeric engine.
- [FEMA HSEEP](https://training.fema.gov/programs/nsec/hseep/), [UNGRD exercise guides](https://portal.gestiondelriesgo.gov.co/simulacro), [UK Futures Toolkit](https://www.gov.uk/government/publications/futures-toolkit-for-policy-makers-and-analysts/the-futures-toolkit-html): methodological references. No certification is claimed.
- [Decree 2157 of 2017](https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=199583): Colombian context for applicable organizations; this exercise is not a compliance certification.

No external calls, personal data or real infrastructure details are required. No LLM or reinforcement learning is necessary at this stage. Future modeling requires consented and aggregated observations, validated costs and independent evaluation. Source data are not redistributed; software licensing pending maintainer choice.
