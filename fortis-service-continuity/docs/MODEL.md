# Model specification

For service i and day t, arrivals A(i,t) and attended base staff S(i,t) are sampled from a synthetic common-shock process. Each allocated reserve position x(i) supplies p(i) additional daily service slots. The three productivity assumptions are 7, 6 and 8 requests per position per day. Base staff counts are 5, 5 and 4. Base daily demand is 39, 40 and 34 requests. All values are illustrative.

The integer decision x has nonnegative entries summing to six. A staffing allocation stays fixed for all ten days. For each service,

    completed(i,t) = min(backlog(i,t-1) + arrivals(i,t),
                         productivity(i) * (staff(i,t) + x(i)))
    backlog(i,t) = backlog(i,t-1) + arrivals(i,t) - completed(i,t)

All queues start empty. The loss is the sum of end-of-day backlogs across services and days, measured in pending-request-days. It does not equal individual elapsed waiting time. Completion is total completed requests divided by total arrivals, pooled across scenarios.

The common shock is a decaying synthetic severity coefficient plus Gaussian noise. Daily arrivals are rounded and clipped at zero. Conditional staff absences use independent Bernoulli draws, with an absence probability derived from the common shock. The shifted regime changes only the mixture of severity categories.

CVaR90 is calculated as the mean of the worst 10% of empirical losses, including fractional boundary mass when necessary. The calibration minimizers use deterministic tie-breaking. The paired bootstrap resamples scenario-level loss differences and uses approximately the 2.5th and 97.5th percentiles. These intervals do not account for uncertainty in the generative assumptions or policy selection.

A robust real-world validation would require independently collected, consented and aggregated administrative workload data, explicit capacity constraints, external evaluation and domain expert review. This experiment uses no real operational data and supports education rather than emergency decision-making.
