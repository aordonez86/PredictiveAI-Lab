# Version 4 — business investment portfolio

Three fictitious small businesses have independent synthetic demand profiles, a shared synthetic weather factor, and daily random variations. The generator uses separate seeds (140 and 221) for 28 calibration and 28 test days. The hourly tariff and financial assumptions are inherited from the storage model. No individual or real business data is used.

For each business, seven solar/storage options are evaluated, including no investment. The options are (PV kWp, battery kWh): (0,0), (0.5,0), (1,0), (2,0), (1,1), (2,1), (2,2). Each uses the causal local storage policy and separate energy accounting. There is no sharing of electricity.

For client i and option j, let x(i,j) be binary, C(i,j) initial capital and V(i,j) calibrated NPV. Solve

    maximize sum(i,j) V(i,j)*x(i,j)
    subject to sum(j) x(i,j) = 1 for each i
               sum(i,j) C(i,j)*x(i,j) <= budget.

The equal-budget comparator adds an individual ceiling equal to total budget divided by three. Both strategies can leave capital unused. Enumerating 7^3 = 343 combinations proves the optimum of the finite calibration model, with ties resolved by lower capital then option indices. Freeze the selected configurations before evaluation on seed 221. The test results are not used to select investments.

At 9 million COP, both policies spend the entire budget. Equal allocation has an extrapolated test NPV of COP 5,673,636 and a simulated 28-day saving of COP 190,098. Pooled allocation has a test NPV of COP 6,209,248 and saving of COP 196,785. These numbers represent an illustrative experiment, not performance estimates for businesses. A larger portfolio would need integer programming or dynamic programming instead of exhaustive enumeration.

The optimization assumes capital can be pooled, but no contractual arrangement, fair sharing, financing, electricity settlement, real tariffs or live control is implemented. The NPV aggregates individual hypothetical cash flows and the annualization is not externally validated. See STORAGE_MODEL.md for financial limitations.
