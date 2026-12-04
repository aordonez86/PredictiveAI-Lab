# PRISMA 5 — prospective workshop pilot protocol

Status: protocol and local analysis workflow implemented. No workshop or client has been recruited, no real pilot data collected, and no production model has been approved. The dataset-specific commercial license discrepancy in DATA_SOURCES.md remains unresolved; obtain confirmation or use independently authorized workshop data before commercial evaluation.

## Objective and governance

Assess whether a human-assisted workflow can reduce inspection time without increasing missed defects or unnecessary rejections. Assign a workshop quality owner, independent reference adjudicator, two inspectors, data steward and experiment analyst. Define defect taxonomy, acceptance criteria, allowed fabrics and image conditions with the quality owner before any data collection. Establish written authorization for images and pseudonymous records, retention and deletion rules, and no external uploads. Do not use personal identifiers in filenames, material or group labels. Initial deployment is shadow mode; the existing human quality process remains authoritative.

## Prospective design

- Freeze image acquisition procedure, illumination, focus, distance and material scope. Preserve original images locally, record camera settings and capture ID in a separate protected manifest. Do not infer millimeters without calibrated scale.
- Sample across lots, garments, fabrics and normal/defective cases, excluding samples used for development. Group ID is the physical garment or acquisition lot; specify the unit before collection. Enrich cases if necessary for defect rate precision, but separately estimate representative prevalence.
- Two inspectors label independently without seeing each other's result, model output or previous decision. Record both labels. An independent reference adjudicator establishes reference for every item using the agreed taxonomy and physical inspection where available; unresolved cases are documented outside the analysis until adjudicated. Agreement is not ground truth.
- Use randomized counterbalanced manual-first / assisted-first paired review; precompute order within groups, separate sessions and blind identifiers to reduce recall. Use equivalent inspection tasks and fixed timing boundaries; record elapsed seconds including human review. The assisted session uses an authorized frozen model if available, with review required rather than autonomous acceptance/rejection. Do not alter thresholds after looking at pilot outcomes.
- Collect exclusions and reasons in a separate enrollment log. Report enrolled, excluded, completed pairs and materials. The CSV requires complete adjudicated paired records; never drop difficult cases silently. Assess order-specific differences and distinguish exploratory analysis from a preregistered claim.

## Data contract

Use pilot/inspection_template.csv. The fields are sample_id, group_id, material, order (manual_first or assisted_first), inspector_a, inspector_b, reference, manual, assisted (normal or defect), manual_seconds and assisted_seconds (positive finite values). All group and sample identifiers are pseudonyms; no raw images are needed in the analysis file. For real data keep files outside the public folder and repository. The CLI checks unique sample IDs, exact schema, legal categories and finite elapsed time. Real report generation requires an explicit output path outside public.

## Metrics and decision gates

Report confusion matrices against the adjudicated reference for each workflow, class-conditional missed defect and false rejection rates, agreement and Cohen's kappa between initial inspectors, mean paired time difference and material/order-specific results. Bootstrap entire physical groups 1,000 times, keeping pairs intact, for descriptive 95% intervals of mean time difference and error-rate differences. These intervals are conditional on sampled groups, and may be unreliable with few groups. Report class denominators and undefined rates rather than replacing them with zeros.

Set acceptable missed-defect and false-rejection targets and non-inferiority margins with the quality owner before data collection. A positive timing difference alone is insufficient; use intervals, sample support, adjudication quality, and documented review failures. Stop a pilot if serious quality errors or acquisition failures occur; investigate before any production change. No automated decision release in this prototype.

Illustrative sample planning: if independent defect cases exhibit zero missed defects, the one-sided exact binomial upper bound is 1 - alpha^(1/n). For an upper bound no greater than 5% at 95% confidence, n >= ceil(log(0.05)/log(0.95)) = 59 defect cases. A separate set of 59 independent normal cases with zero false rejections gives the analogous endpoint bound. These are per-endpoint calculations, not simultaneous confidence guarantees or sufficient sample size for a non-inferiority test. Clustering, nonzero failures, target margins and prevalence need a formal design calculation.

Sources: NIST Engineering Statistics Handbook, Gauge R&R https://www.itl.nist.gov/div898/handbook/mpc/section4/mpc4.htm and exact binomial intervals https://www.itl.nist.gov/div898/software/dataplot/refman2/auxillar/exacbici.htm.

## Reproduce the demonstration

```sh
python src/pilot.py
python -m http.server 8000 --bind 127.0.0.1 --directory public
```

Open /pilot.html. The generated 240-item synthetic file contains 60 fictional groups and is explicitly labelled. Its differences reflect assumptions deliberately baked into the generator, not actual model inference or evidence that assisted inspections are faster.

For a real authorized pilot (keep CSV and report outside the Git working tree):

```sh
python src/pilot.py --input /path/to/authorized-pairs.csv --output /path/to/private-report.json
```

Open the local dashboard and choose that JSON file. The browser renders local aggregate data without external uploads. Do not publish a real pilot report without explicit approval from the authorized data owner.

For imported artificial records add `--synthetic-input`; the bundled example is automatically labelled synthetic. An imported report's claimed provenance is not independently verified by the dashboard.
