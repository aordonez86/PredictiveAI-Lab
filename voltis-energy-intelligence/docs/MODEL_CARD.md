# Model card

Intended use: research, education and exploratory energy analytics. Target: hourly appliance energy for one historical building. No personal identifiers are used. Models are trained on 74 dated observations of daily sequences (1,776 hours) and selected on 27 days. Test uses 28 consecutive days. Inputs contain past measured consumption and calendar features only. Metrics report hourly MAE, RMSE, WAPE and empirical interval coverage.

Limitations: small single-building dataset, historical period, source-local timestamps, temporal dependence, no out-of-building validation, no causal savings evidence. Tariffs and jobs are synthetic. The observed cap violations show why a forecast-constrained schedule cannot guarantee physical feasibility. Do not extrapolate the economic results to a Colombian enterprise without local data and independent review.
