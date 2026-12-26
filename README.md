# PredictiveAI-Lab

Applied mathematics, machine learning, optimization and software engineering projects by **Alejandro Ordóñez Ocaña**, mathematician (Universidad El Bosque, Bogotá; graduated August 2026).

The portfolio covers mobility, consumer economics, civil-service analytics, industrial operations, energy, quantitative research and civil defensive sensing. Each project documents its reproduction procedure, data provenance, assumptions, experiments and limitations.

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

## Civil defensive sensing track

Six bounded research projects study anonymous detection, classification, uncertainty-aware fusion and sensor integrity using fully synthetic committed evidence:

| Decision | Project | Evidence |
| --- | --- | --- |
| Compare adaptive detection under non-stationary clutter | [SPECTRA](spectra-radar-benchmark/) | Seeded synthetic range-Doppler scenes |
| Classify radar windows with an explicit unknown state | [AERIS](aeris-radar-classification/) | Seeded synthetic IQ windows; optional KTH validation adapter |
| Audit acoustic detection without overlapping-window leakage | [SONORA](sonora-acoustic-detection/) | Seeded synthetic audio; optional ITU ARIS group-split adapter |
| Stress-test multimodal calibration and human abstention | [CIRRUS](cirrus-uncertainty-lab/) | Seeded synthetic score streams across five domains |
| Combine anonymous event scores with human abstention | [VIGIA Fusion](vigia-sensor-fusion/) | Seeded synthetic multi-sensor events |
| Detect drift and degradation in sensor-health telemetry | [PULSEGUARD](pulseguard-sensor-health/) | Seeded synthetic maintenance streams |

The track is restricted to civil, preventive detection, reliability and human decision support. See the [shared scope and architecture](docs/DEFENSIVE_SENSING_TRACK.md).

The [track integrity gate](defensive-sensing-validation/) checks evidence labels, partition separation and anonymous interfaces across all six modules.

## Defensive cryptography track

Three bounded projects cover cryptographic visibility, evidence integrity and entropy-source health without offensive or key-recovery capabilities:

| Decision | Project | Evidence |
| --- | --- | --- |
| Prioritize a post-quantum migration from a declared inventory | [CIPHERMAP](ciphermap-pqc-inventory/) | Synthetic civil-operator inventory, NIST transition references and seeded effort uncertainty |
| Verify that anonymous event evidence has not changed | [VESTA](vesta-integrity-log/) | Synthetic sensor summaries, Merkle proofs and signed demonstration checkpoints |
| Detect obvious degradation in a binary entropy-source stream | [ENTROPY WATCH](entropy-watch/) | Seeded healthy, biased, stuck and periodic streams |

The track separates standards-based checks from experimental diagnostics and makes no operational certification claim. See the [shared scope and architecture](docs/CRYPTOGRAPHY_TRACK.md).

## Civil resilience and integrity track

Three bounded projects strengthen timing, message and environmental evidence for accountable civil decisions:

| Decision | Project | Evidence |
| --- | --- | --- |
| Detect drift, jumps, replay and reference disagreement in sensor clocks | [NEXUS](nexus-time-integrity/) | Seeded synthetic clocks and three-reference consensus |
| Validate minimized Remote ID-like messages under strict retention | [ORBITA](orbita-remote-id-integrity/) | Seeded synthetic frames, explicit unknown state and one-frame TTL |
| Prioritize active-fire observations for human review | [IGNIS](ignis-fire-risk-monitor/) | Chronological synthetic benchmark and optional local NASA FIRMS adapter |

The projects use synthetic committed benchmarks and produce decision-support evidence only. They do not receive live signals, persist trajectories, confirm incidents or automate emergency response. See the [shared scope and architecture](docs/CIVIL_RESILIENCE_TRACK.md).

## Civil defensive assurance track

Three bounded projects audit whether sensor evidence is fit for accountable civil use before a human decision:

| Decision | Project | Evidence |
| --- | --- | --- |
| Verify spatial and temporal alignment before multi-sensor fusion | [PARALLAX](parallax-sensor-calibration/) | Seeded anonymous calibration-beacon sessions |
| Detect inconsistent or insufficient PNT evidence | [ATLAS](atlas-pnt-integrity/) | Seeded multi-constellation and inertial scenarios, plus a local RINEX metadata boundary |
| Screen vibration changes while accounting for temperature and sensor dropout | [CUSTOS](custos-structural-health/) | Chronological synthetic vibration benchmark, plus a local INVÍAS inventory boundary |

The projects produce calibration, integrity and review evidence. They do not identify people, receive live signals, guide equipment, confirm structural damage or automate protective action. See the [shared assurance contract](docs/DEFENSIVE_ASSURANCE_TRACK.md).

## Civil hazard intelligence track

Three independent projects evaluate the quality and consistency of evidence used in civil hazard review:

| Decision | Project | Evidence |
| --- | --- | --- |
| Screen weather-radar volumes for integrity degradation | [NIMBUS](nimbus-radar-integrity/) | Seeded synthetic dual-variable volumes and six injected degradations, with an IDEAM raw-data boundary |
| Reconcile likely representations of the same seismic event | [SEISMOLOG](seismolog-event-integrity/) | Seeded paired catalogs with missing reports, confusers, duplicates and distribution shift |
| Prioritize registered post-event image cells for human review | [CIVITAS](civitas-damage-review/) | Seeded pre/post grids, controlled masks and a Copernicus EMS adapter boundary |

The projects produce data-quality, linkage and review evidence. Synthetic metrics verify controlled algorithms and do not estimate field performance or confirm incidents. See the [shared evidence contract](docs/CIVIL_HAZARD_INTELLIGENCE_TRACK.md).

## Protective decision systems track

Three independent projects add privacy-bounded visual review, public-warning
message assurance, and critical backup-power screening:

| Decision | Project | Evidence |
| --- | --- | --- |
| Classify one anonymous airborne image candidate with an explicit unknown state | [LUMOS](lumos-open-sky-vision/) | Seeded synthetic capture sessions, bird confusers, generated unknowns and a challenge-data boundary |
| Audit structure, lifecycle, area, bilingual coverage and clarity before alert review | [CAPSAFE](capsafe-alert-integrity/) | Seeded valid and corrupted CAP 1.2 exercise messages |
| Prioritize multichannel battery telemetry for qualified maintenance inspection | [THERMIS](thermis-battery-safety/) | Seeded synthetic thermal and electrical series, plus Sandia and NASA adapter boundaries |

The projects produce bounded review evidence. LUMOS has no tracking or
geolocation, CAPSAFE cannot publish alerts, and THERMIS cannot diagnose or
control equipment. See the [shared evidence and privacy contract](docs/PROTECTIVE_DECISION_SYSTEMS_TRACK.md).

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
| [Scope & Haul](scope-and-haul/) | Remodeling operations | Room-level material schedules, authorized local-price adapters, evidence freshness, team snapshots and logistics optimization | MVP v6.0 |
| [REMNANT](remnant/) | Textile cutting | C++20 strip packing, exact small-instance certificates and frozen heuristic benchmark | Synthetic MVP v3.0 |
| [AQUORA](aquora/) | Water management | Temporal holdout, calibrated anomaly detectors and multi-seed bootstrap evaluation | Synthetic MVP v2.0 |
| [LUMEN](lumen/) | Education access | Min-cost flow, seeded baselines and aggregate allocation-equity audit | Synthetic MVP v1.0 |
| [CUSTODIA](custodia/) | Defensive digital safety | Synthetic Spanish message audit, calibrated classifiers, abstention and local redaction | Research MVP v1.0 |
| [AIREA](airea/) | Air-quality decisions | Official station metadata, synthetic exposure interpolation and uncertainty indicators | Synthetic MVP v1.0 |
| [SPECTRA](spectra-radar-benchmark/) | Civil defensive sensing | Synthetic range-Doppler generation, global threshold, CA-CFAR, OS-CFAR and held-out evaluation | Research MVP v1.0 |
| [VIGIA Fusion](vigia-sensor-fusion/) | Civil defensive sensing | Missingness-aware logistic fusion, calibration, abstention and paired policy evaluation | Research MVP v1.0 |
| [PULSEGUARD](pulseguard-sensor-health/) | Sensor reliability | EWMA, CUSUM, robust change detection and health-sensor ensemble | Research MVP v1.0 |
| [AERIS](aeris-radar-classification/) | Civil defensive sensing | Interpretable radar features, temperature calibration, open-set rejection, seed sensitivity and provenance-checked public-data adapter | Research MVP v1.1 |
| [SONORA](sonora-acoustic-detection/) | Civil defensive sensing | Acoustic features, source-group splitting, leakage audit, persistent-event consolidation and privacy protocol | Research MVP v1.1 |
| [CIRRUS](cirrus-uncertainty-lab/) | Civil defensive sensing | Calibrated fusion, split conformal sets, shift stress tests, AURC and review frontier | Research MVP v1.1 |
| [CIPHERMAP](ciphermap-pqc-inventory/) | Defensive cryptography | Declared cryptographic inventory, post-quantum transition mapping, explainable prioritization and seeded effort uncertainty | Research MVP v1.0 |
| [VESTA](vesta-integrity-log/) | Defensive cryptography | Canonical event hashing, Merkle inclusion and consistency proofs, Ed25519 checkpoints and key rotation | Research MVP v1.0 |
| [ENTROPY WATCH](entropy-watch/) | Defensive cryptography | Streaming repetition and adaptive-proportion tests, bias diagnostics and restart-prefix audit | Research MVP v1.0 |
| [NEXUS](nexus-time-integrity/) | Civil sensor resilience | Three-reference consensus, robust affine clock estimation, drift, jump and replay detection | Research MVP v1.0 |
| [ORBITA](orbita-remote-id-integrity/) | Civil airspace integrity | Minimized message validation, temporal and motion consistency, explicit unknown state and TTL retention | Research MVP v1.0 |
| [IGNIS](ignis-fire-risk-monitor/) | Civil fire-risk screening | Past-only temporal features, chronological validation, logistic prioritization and local NASA FIRMS adapter | Research MVP v1.0 |
| [PARALLAX](parallax-sensor-calibration/) | Civil sensor calibration | Robust planar alignment, bounded clock-bias search, geometry abstention and synthetic drift audit | Research MVP v1.0 |
| [ATLAS](atlas-pnt-integrity/) | Civil PNT integrity | Multi-constellation consensus, independent inertial cross-check, CUSUM and explicit unknown state | Research MVP v1.0 |
| [CUSTOS](custos-structural-health/) | Civil structural-health screening | Modal features, environmental normalization, chronological validation and sensor-health abstention | Research MVP v1.0 |
| [NIMBUS](nimbus-radar-integrity/) | Civil weather-radar integrity | Robust clean-reference features, calibrated threshold, synthetic degradations and per-class recall | Research MVP v1.0 |
| [SEISMOLOG](seismolog-event-integrity/) | Civil seismic-catalog integrity | Probabilistic record linkage, geodesic scoring, ambiguity abstention and revision audit | Research MVP v1.0 |
| [CIVITAS](civitas-damage-review/) | Civil post-disaster review | Robust image registration, change segmentation, uncertainty band and human-review prioritization | Research MVP v1.0 |
| [LUMOS](lumos-open-sky-vision/) | Civil visual airspace review | Interpretable image features, open-set rejection, session-level splits and bird false-alarm audit | Research MVP v1.1 |
| [CAPSAFE](capsafe-alert-integrity/) | Civil public-warning assurance | CAP structure, lifecycle, geometry, provenance, bilingual and clarity checks | Research MVP v1.1 |
| [THERMIS](thermis-battery-safety/) | Civil backup-power safety | Robust multichannel anomaly screening, held-out shift and temperature-only comparison | Research MVP v1.1 |
| [RIVUS](rivus-hydrological-intelligence/) | Civil hydrological review | Historical IDEAM observations, quantile regression, conformalized intervals and chronological evaluation | Research MVP v1.0 |
| [PROVIS](provis-humanitarian-supply/) | Civil humanitarian supply assurance | Synthetic perishable inventory, FEFO, integer policy search and paired Monte Carlo | Research MVP v1.0 |
| [LUCENT](lucent-accessibility/) | Civil emergency information accessibility | TypeScript design-token audit, WCAG contrast, color-use review and palette search | Research MVP v1.0 |
| [EVIDENS](evidens-trusted-intelligence/) | Civil information assurance | Structured citation entailment checks, lexical retrieval, provenance and controlled fixtures | Research MVP v1.0 |
| [RESTORA](restora-digital-resilience/) | Civil digital resilience | SHA-256 manifests, isolated synthetic restoration, redundant-copy audit and measured timings | Research MVP v1.0 |
| [TERRAE](terrae-landslide-intelligence/) | Civil hazard evidence quality | Public NASA and SGC aggregated catalogs, reporting sensitivity, missingness and concentration audit | Research MVP v1.0 |
| [BOMSAFE](bomsafe-supply-chain/) | Civil software supply-chain assurance | CycloneDX semantic profile, graph reachability and controlled inventory defect evaluation | Research MVP v1.0 |
| [MOSAIC](mosaic-imagery-quality/) | Civil satellite observation quality | Synthetic SCL mask dilation, coverage and contamination tradeoffs | Research MVP v1.0 |
| [CALORIS](caloris-climate-resilience/) | Civil climate resilience | NASA POWER snapshots, chronological seasonal quantiles and controlled anomaly evaluation | Research MVP v1.0 |
| [METRON](metron-uncertainty/) | Civil measurement assurance | C++20 Monte Carlo, covariance propagation, exact moments and independent interval coverage | Research MVP v1.0 |
| [PROVENIA](provenia-provenance/) | Civil software provenance assurance | Ed25519 signatures, SHA-256, explicit trust policy and paired synthetic verification | Research MVP v1.0 |
| [PRIVATA](privata-differential-privacy/) | Civil statistical privacy | Synthetic Laplace mechanism, fixed-point privacy-budget accounting and utility evaluation | Research MVP v1.0 |
