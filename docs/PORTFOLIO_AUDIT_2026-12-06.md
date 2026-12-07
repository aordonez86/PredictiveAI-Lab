# Portfolio engineering audit — 2026-12-06

Scope: the 14 indexed applied-intelligence projects, reviewed at commit `bd1fdc8e690795f2c65ea0e7c6d7d936d105c096`. The review reads project READMEs and representative implementation files. It corrects reproducible numerical and input-contract edge cases; it does not certify security, production readiness, source freshness, or all possible inputs. Historical experimental reports are preserved.

## Changes and verification

| Project | Finding and implemented change | Local verification | Next step |
| --- | --- | --- | --- |
| [Tanquea Mejor](../tanquea-mejor/) | Finite operands could produce infinite total cost; reject overflow and add a regression test. | Node TypeScript import: historical example and overflow. | Full Next.js build and refresh authorized station data. |
| [Sentinel Bogotá](../sentinel-bogota/) | Empty indicator CSV silently passed loading; reject an empty dataset and add a test. | Python synthetic empty file. | Validate updated official aggregate publications and keyboard navigation. |
| [Bitácora de Aseo Urbano](../bitacora-aseo-urbano/) | Exact seven-day threshold warrants explicit coverage; add boundary regression. | Eight Node tests passed. | Validate episode data contract in an authorized pilot. |
| [Andén al Paso](../andenalpaso/) | Invalid Monte Carlo sample count and overflowing headway sum; reject both and stabilize weighted mean. | Four Node wait tests passed. | Rebuild offline extract from an authorized current GTFS snapshot. |
| [Cuenta Clara](../cuenta-clara/) | Conflicting full draw numbers sharing the same final digit were treated as equal; compare normalized four-digit values before reducing to final digits. | Synthetic duplicate regression. | Archive official corrections and evaluate an independent future split; no wagering recommendation. |
| [Pactum](../pactum-negotiation-lab/) | Iterator input was consumed before Pareto evaluation; materialize scenarios and reject empty evaluation/invalid training count. | List-versus-iterator parity and invalid-count test. | Repeat training across independent seeds. |
| [Strategic Simulation Lab](../strategic-simulation-lab/) | Empty simulation outcome report raised an incidental failure; reject explicitly. | Empty-outcome regression. | Document assumptions and validate with a civil continuity exercise. |
| [AEGIS](../aegis-civil-intelligence/) | Empty document-pair evaluation or out-of-range threshold had undefined behavior; validate inputs. | Synthetic document-pair regression. | Independent consented document review and label agreement. |
| [FORTIS](../fortis-service-continuity/) | Empty scenarios or zero aggregate demand make the service ratio undefined; reject explicitly. | Empty and zero-demand regressions. | Validate staffing assumptions with aggregate civil-service observations. |
| [VOLTIS](../voltis-energy-intelligence/) | Broadcasting could mask incompatible forecast arrays; reject shape, empty or nonfinite inputs; undefined WAPE is null. | NumPy regression for zero demand, shape mismatch, normal WAPE. | Validate on independent Colombian tariff/load data. |
| [PRISMA](../prisma-industrial-vision/) | Direct logarithm loses precision for very small defect-rate targets; use log1p in zero-failure sample planning. | Standard and extreme target-rate regression. | Authorized prospective, grouped factory validation. |
| [AXIOM](../axiom-quant-risk/) | Squaring a large mean first can overflow despite representable variance; compute scale before squaring. | C++ Monte Carlo test binary compiled and passed. | Expand floating-point stress evaluation and benchmark across platforms. |
| [VECTOR Taller](../vector-taller/) | Malformed TSV fields require type validation, not accidental attribute errors; add regression. | C++ baseline reproduced; five Python API/index tests passed. | Independent relevance labels and review textile guidance with an expert. |
| [CHRONOS](../chronos-production/) | Supplied nominal comparator reproduced; independent new paired stress experiment preserves historical plans. | 24 operations verified per plan; 200 paired scenarios, five unit tests and historical C++ evaluation reproduced. | Exact constraint-programming comparator and genuinely online replay. |

## CHRONOS evidence

The new feasible comparator has nominal cost 173 (makespan 173, weighted tardiness zero). On 200 new paired synthetic draws, mean costs are 785.615 (historical nominal), 700.845 (historical robust) and 626.855 (new comparator); empirical CVaR90 values are 1191.60, 1221.45 and 1417.15 respectively. All replays are feasible. The comparator therefore improves average cost but worsens tail cost. No optimality proof, CP-SAT run or online rescheduling is claimed. See [machine-readable report](../chronos-production/audit-comparator-results.json); the original historical dashboard and results remain reproducible.

## Engineering principles applied

- [Knuth, The Art of Computer Programming](https://cs-faculty.stanford.edu/~knuth/taocp.html): analyze algorithmic behavior and measure against reference cases.
- [Dijkstra, Notes on Structured Programming](https://www.cs.utexas.edu/~EWD/ewd02xx/EWD249.PDF): express correctness conditions explicitly; the schedule verifier and input contracts embody this principle.
- [Linux kernel patch guidance](https://www.kernel.org/doc/html/v7.0/process/submitting-patches.html): keep logical changes reviewable and verify behavior.
- [Fowler, Refactoring](https://www.martinfowler.com/books/refactoring.html): use small behavior-preserving changes, distinguishing bug fixes from refactoring.
- [Norman, Signifiers](https://jnd.org/signifiers-not-affordances/): clarify what interface controls mean. Existing dashboard semantics and visual design were preserved; a full accessibility walkthrough was not performed.
- [Turing, On Computable Numbers](https://theory.stanford.edu/~trevisan/cs172-07/turing36.pdf) and [Shannon, A Mathematical Theory of Communication](https://onlinelibrary.wiley.com/doi/10.1002/j.1538-7305.1948.tb00917.x): distinguish explicit computation and information uncertainty from unsupported claims of intelligence.

## Data, licensing and deployment

The per-project README disclosures remain authoritative. Public historical data, synthetic experiments, source-restricted research data, and actual plant observations are distinct. The review did not refresh live feeds or download restricted datasets. Several code licenses remain pending maintainer selection; no new license has been assigned to existing projects. AXIOM, VECTOR and CHRONOS retain their included license files where present. Retain source attribution and check dataset-specific terms prior to redistribution. No private employer records were added.

Most existing web assets were intentionally preserved. The Andén change applies to the source wait model; the historical offline sample was not regenerated. The new CHRONOS comparator is available through the report and CLI; the deployed demo continues to show the historical experiment. Full app builds, external dataset experiments and browser checks are separate from the local targeted regression checks above. Consult the commit's Actions runs for integration status.
