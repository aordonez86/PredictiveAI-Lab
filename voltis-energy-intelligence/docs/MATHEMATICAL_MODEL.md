# Mathematical model

Energy E(t) is hourly appliance energy in kWh. With an interval of one hour, mean power in kW is numerically equal to its hourly energy in kWh. No instantaneous peak can be inferred.

For each day d and hour h, use calendar features, previous day and previous week values, trailing seven-day mean at the same hour, and previous-day average. Ridge minimizes squared error plus L2 coefficient penalty after standardization. HistGradientBoostingRegressor is a nonlinear comparator. Select the lowest calibration MAE, then freeze the model. The empirical interval uses the 90th percentile of absolute calibration residuals, clipped below zero. Time dependence and model selection prevent interpreting it as a formal guarantee.

Let two tasks j have powers 0.6 and 0.4 kW, durations 2 and 3 hours, and integer start hours s(j). Allowed schedules start no earlier than 07:00 and end by midnight. The load L(t) is the sum of task powers in active intervals. Overlap is allowed. For each feasible choice:

    minimize sum(t) tariff(t) * L(t) * 1 hour
    subject to upper_forecast(t) + L(t) <= 2 kW for every hour.

The base load is invariant across schedules, and total task energy is exactly 2.4 kWh. Enumerating every admissible pair gives a global optimum for this discrete model. If no feasible candidate exists, report infeasibility and replay the unchanged reference for comparison. This is not an instruction to operate equipment.

Evaluate cost and hourly cap exceedances using actual held-out base consumption and the previously selected schedule. The uncertainty margin is empirical, not a robust guarantee. Cost excludes fixed charges, taxes, demand charges and adjustments. The tariff is illustrative rather than a Colombian rate.
