# Version 3 — virtual solar and storage

## Experiment

Use the same 28 held-out days of real UCI appliance consumption, without adding the hypothetical flexible tasks from versions 1–2. Compare a no-solar/no-battery baseline, three PV capacities (0.5, 1, 2 kWp), four battery sizes (0, 1, 2, 4 kWh), and two dispatch policies. Generation is entirely synthetic: a daylight half-sine profile normalized to 4 kWh/kWp on a clear day, multiplied by repeating illustrative cloud factors. There is no local irradiance or weather validation.

PV serves the contemporaneous load before charging from surplus. Excess is curtailed; there is no grid charging, export or export revenue. Direct PV plus discharge plus grid energy equals demand. Direct PV plus charge plus curtailment equals generation.

The hourly state is SOC(t) = SOC(t-1) + 0.95 charge(t) - discharge(t)/0.95. State stays between zero and nameplate capacity. Both battery flows are capped at 1 kW over one hour. Because surplus and deficit are disjoint, charge and discharge cannot occur together. Initial state is zero. Causal control charges available surplus and discharges against immediate deficit. It has no future observations. The clairvoyant LP minimizes the total import bill using all observed demand and synthetic PV in the horizon; terminal SOC is zero, and this result is a theoretical lower bound only. Neither policy assigns value to remaining charge at the end.

Equivalent charge cycles are cumulative internal input energy divided by capacity. This is a throughput indicator; no degradation or battery aging model is fitted.

## Financial sensitivity

Assume PV investment of COP 3,000,000/kWp and battery investment of COP 1,800,000/kWh, annual operating cost of 1% of initial investment, ten years, 10% annual discount rate, zero residual value. These are fabricated scenario parameters, not market quotations. Annual gross savings = period savings × 365/28 × sensitivity factor (0.5, 1, 1.5). Annual net deducts operating cost. NPV uses constant annual net cash flows; simple payback is capital divided by positive annual net cash flow. No taxes, inflation, degradation, replacement, financing or capacity charges. Battery incremental NPV compares against the same PV-only configuration, using battery-only capex and O&M.

A single 28-day replay cannot validate annual cash flows. Results must not be extrapolated to a real investment without local consumption, irradiance, tariff and offers. The simulated hourly model provides no electrical installation design or live control.

## Measured simulation output

Without PV, measured appliance load totals 384.37 kWh and costs COP 314,917.90 under the hypothetical tariff. The 1 kWp PV-only configuration costs COP 247,011.82; adding 1 kWh storage lowers it to COP 243,573.03. The incremental battery NPV is negative under the assumed costs. All studied battery sizes have negative incremental NPV compared with the matching PV-only scenario. Increasing battery size can lower the simulated bill while worsening NPV.

The lowest causal bill among the studied configurations is COP 165,128.30 (2 kWp PV, 4 kWh storage). The largest total NPV is COP 2,254,859.78 (1 kWp PV, no storage), conditional on the annualization assumptions. No universal sizing recommendation is inferred.
