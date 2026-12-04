# Colombia tariff validation

Retrieved December 3, 2026. EPM open-data dataset sfcd-b3ey is licensed CC BY-SA 4.0 (portal metadata licenseId CC_40_BY_SA). Source: https://www.datos.gov.co/widgets/sfcd-b3ey. The snapshot selects Monomia, No Residencial, Industrial y Comercial, Nivel I; retains month and three asset ownership prices, sorted, and rejects duplicates and invalid prices. 60 observations from December 2016 through December 2021; February 2018 is missing. Adapted historical snapshot and historical portion of report are CC BY-SA 4.0, attribution EPM, https://creativecommons.org/licenses/by-sa/4.0/. No interpolation.

Reference point: EPM regulated market November 2026, Antioquia, monomial, industrial/commercial level I, page 1: 1,275.36 (EPM assets), 1,237.24 (shared), 1,199.13 (customer), COP/kWh. Official PDF URL in src/colombia.py. This is a published tariff reference for that month, not a universal or current customer price. The years between the historical data and the reference are not treated as observations.

The three businesses and their demand, solar and equipment assumptions are synthetic. Simulated energy-only expenditure uses flat published unit tariff; no other billing components are calculated. Solar size is 1 kWp and storage 1 kWh; reuse version 3 causal policy. At constant tariff the same task energy has identical expense regardless of hour (2.4 kWh costs 3,060.864 COP for EPM asset reference). Earlier hypothetical time-of-use simulations cannot be inferred from this tariff. No actual savings, customer contract, legal market eligibility or investment claim is established.

XM dataset 3e2f-btzc metadata describes hourly monthly weighted G/C components for non-regulated contracts; it does not represent complete retail bills. API request returned 403 and license field was blank, so it is not integrated. No restrictions bypassed.

Rebuild locally with python src/colombia.py; optional --refresh-history retrieves the openly licensed snapshot. Check new data and licensing before publishing a refresh.
