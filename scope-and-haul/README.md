# Scope & Haul

A flooring replacement estimator for small remodelers. The first pilot is an unoccupied property in Ocala, Florida. The estimator separates material, labor, delivery and disposal costs, then shows how overruns affect contribution at the original quote price.

## Run locally

From this directory, run `python3 -m http.server 8000 --bind 127.0.0.1` and visit http://127.0.0.1:8000. There are no runtime package dependencies. Use the print button to print or save the customer estimate as PDF. The print layout excludes internal costs and margins.

Run `node --test estimator.test.mjs` with Node.js 22 or later. The browser uses native ES modules. The pure calculator is shared by the UI and the tests.

## Model and worked example

Purchase area rounds up to the next square foot after applying waste. Round costs by line to integer cents, then compute the selling price as cost divided by one minus the target margin, rounding up to a cent. Contribution is selling price minus modeled job cost. All scenarios use the same selling price.

The example is synthetic. At 500 sq ft and 10% waste, the estimated cost is $3,350.00 and the price at a 25% target contribution margin is $4,466.67. An extra trip and labor overrun add $400.00, leaving $716.67 of contribution.

## Data, limits and pilot

No external dataset or market rates are bundled. Values are entered manually and stay in the current browser page. Supplier packaging, sales taxes, overhead and permit costs are outside the model. Include known job-specific charges in the applicable cost input and confirm pricing and scope before sharing an estimate. The printable output is an estimate.

For a private pilot, record the quoted and invoiced costs by category, the absolute error per category and the final contribution. The published example demonstrates the arithmetic. Field accuracy requires closed jobs. An accepted estimate can later seed the work schedule, delivery dates and change-order tracking.
