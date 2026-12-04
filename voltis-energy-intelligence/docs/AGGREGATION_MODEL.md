# Version 5 — cooperative procurement economics

This offline experiment generates 80 calibration and 120 independently seeded test periods, each with 28 days of fictitious small-business demand using the version 4 generator. It aggregates electricity consumption into period-level kWh for a hypothetical group discount. No physical shared network, market connection or real procurement is modeled.

## Contract assumptions

For a coalition S, let Q(S) be total consumption. The hypothetical supplier applies a discount per kWh to all coalition volume: 0 below 350 kWh; 40 COP at 350; 80 COP at 600; 125 COP at 800. A scenario multiplier (0.5, 1, 1.5) scales discounts. The numbers are invented, not tariff quotations. Gross discount G(S) = Q(S) * rate(Q(S)) * factor. A service fee f in [0,1] is a proportional share of gross discount. Customer coalition value v(S) = (1-f)G(S), v(empty)=0.

All coalition comparisons assume the same hypothetical offer is available to every subset, even if the aggregator would not cover its costs on that subset. This is a conditional cooperative game, not an equilibrium involving the aggregator or a regulatory eligibility test. The grand-coalition aggregator margin equals fG(N) minus a hypothetical 12,000 COP fixed cost and 3,000 COP per client per period, totaling 21,000 COP for three clients. Margin excludes taxes, acquisition and overhead. No revenue is double counted: customer net benefit plus fee equals gross discount. No fixed fees are charged to customers.

For the three candidate fees (10%, 20%, 30%), choose the smallest meeting a 90% empirical break-even fraction on calibration under the base discount. Also compute the smallest continuous fee at that empirical target by sorting cost/G(N) and taking the ceil(0.9 * n)-th order statistic. Both choices are frozen before test evaluation. This is an empirical selection rule, not a confidence guarantee. The sensitivity cases preserve the calibrated choices rather than retuning.

## Cooperative game

The Shapley allocation averages each player's marginal contribution over every permutation. Compare equal, volume-proportional, Shapley and a linear-programming allocation maximizing the minimum proper-coalition slack subject to efficiency. For each proper nonempty coalition S, slack is sum(x_i, i in S) - v(S). A nonnegative minimum slack and exact efficiency identify an allocation in the core. The LP may have multiple optima; a returned allocation is one optimum, and there is no uniqueness claim. All four allocations are reported on the same example test period. Shapley core membership is also evaluated across every independent test period.

## Results

Under base discounts, the calibration-selected discrete fee is 20%. On the 120 reserved periods it yields average customer net benefit COP 86,825.83 and mean operator margin COP 706.46 per period, with 119/120 nonnegative margins. The fifth percentile of margin is COP 181.42. The continuous calibrated threshold is approximately 19.7467%, with a test nonnegative-margin fraction of 90% and lower mean margin of COP 431.58. Under a 50% discount reduction, all candidate fees produce negative mean margins and zero break-even periods. Thus the illustrative economics are sensitive to discount availability.

The sample at 20% commission and base discount produces net customer savings COP 87,266.50, with Shapley allocations approximately 33,253.95, 20,466.01 and 33,546.53. All displayed allocation methods are in the core for this sample. The LP maximizes the minimum coalition slack; it does not minimize inequality or guarantee a fair commercial agreement. Shapley core membership is 100% across the modeled test periods, conditional on the synthetic offer.

The empirical results support a reproducible mathematical demonstration only. Before real commercial evaluation, independent specialist review, authorized local consumption records, actual supplier offers, all relevant regulatory requirements and a fully specified commercial cost model are necessary. There is no claim of legal eligibility, demand or commercial traction.
