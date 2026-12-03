# Version 2: empirical scheduling risk

The experimental demand and cost model remains the same as version 1. At the day-ahead decision point, add each of the 27 calibration-day signed residual vectors to the selected forecast and clip negative demands to zero. Entire daily vectors preserve the observed within-day dependence of errors. All scenarios have equal mass. No residual from the test interval enters the selection.

For a candidate schedule and a scenario, define the composite loss as the simulated electricity bill plus a nonnegative analytical penalty (COP per kWh) times the sum of positive hourly excess above the hypothetical 2 kW cap. With one-hour intervals, this excess is measured in kWh. Evaluate all 240 integer schedule pairs and minimize empirical CVaR90; break ties by mean composite loss then start times. The penalty is illustrative and is not an actual charge or a hard constraint.

Compare fixed reference, point-forecast cap, upper-interval cap, and CVaR for penalties 0, 1000, 3000 and 6000 COP/kWh. Every policy is assessed against the same 28 held-out observed days. If a hard-cap policy has no feasible candidate, its reference fallback is counted explicitly.

CVaR90 takes the mean of the upper 10% of empirical composite costs including fractional mass on the boundary. With only 27 scenarios in calibration, the tail contains approximately three observations. Tail estimates are unstable and the historical scenarios are not independent draws or guarantees. No tariff uncertainty or future market prices are modeled.

At the illustrative default penalty of 3000, the point and CVaR policies both incur COP 358037.90 in energy cost and 4.49 kWh cumulative excess, compared with COP 388837.90 and 9.85 kWh for the reference. Both exceed the limit on seven days. Their empirical test CVaR90 is COP 23416.67/day. Across the four tested penalties, the CVaR policy provides no measured advantage over the point policy. This negative result is retained. The upper-interval policy is slightly more costly with the same cumulative excess. Do not interpret these results as operational readiness or actual savings.

The experiment is a research sandbox using public historical household appliance measurements and hypothetical loads and tariffs. It has no device-control functionality.
