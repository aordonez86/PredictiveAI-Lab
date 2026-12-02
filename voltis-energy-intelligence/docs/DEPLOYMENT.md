# Deployment

The public directory can be served with any static HTTP server. The model is an offline batch job using Python 3.12 and the pinned dependency versions. Run the test suite before regenerating the report. The report includes no runtime credentials or external API requests. The dashboard requires HTTP rather than opening the HTML file directly because it fetches the adjacent JSON report.

GitHub Actions checks the test suite and regenerates the report. Cross-platform numerical results may differ in the last decimal; validate reported metrics with tolerance. No public hosting or real device integration is configured.
