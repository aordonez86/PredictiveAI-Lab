# Data provenance

## Integrated dataset

Candanedo, L. (2017). Appliances Energy Prediction [Dataset]. UCI Machine Learning Repository. DOI: https://doi.org/10.24432/C5VC8G. License: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
Source: https://archive.ics.uci.edu/dataset/374/appliances-energy-prediction

The downloaded archive contains 19,735 timestamped 10-minute observations. The Appliances column is energy in Wh over the recorded interval. The ingestion script sums six consecutive readings per hour, removes incomplete days and retains 136 complete days. Timestamps are interpreted exactly as supplied (source-local labels without an asserted UTC offset). No timezone conversion is performed, and the snapshot is not joined to Colombian time. Only derived hourly appliance energy and dates are retained. No weather or household sensor features are exported.

Rebuild the snapshot:

```sh
curl -fL 'https://archive.ics.uci.edu/static/public/374/appliances+energy+prediction.zip' -o /tmp/voltis-uci.zip
python src/ingest.py /tmp/voltis-uci.zip
```

The archive SHA-256 is recorded in data/hourly.json. The snapshot and derived report incorporate adapted CC BY 4.0 data with attribution. The source archive is not bundled.

## Candidate sources for Colombia

- [XM Sinergox](https://sinergox.xm.com.co/): system-level demand and electricity market data. A market price is not a retail tariff.
- [XM overview](https://www.xm.com.co/noticias/4589-recuerda-la-informacion-que-puedes-consultar-en-sinergox): overview of available market indicators and API link.
- [UPME](https://www.upme.gov.co/), [CREG](https://www.creg.gov.co/): planning and regulatory context.
- [UCI ElectricityLoadDiagrams20112014](https://archive.ics.uci.edu/dataset/321/electricityloaddiagrams2011): larger CC BY 4.0 benchmark for future work.

No Colombian data is integrated in this release. API permissions, licensing, billing structure and time resolution need validation before adding any new source.

## Commercial precedents

[ESFORIN](https://www.esforin.com/en/) describes short-term energy flexibility trading for industrial processes and storage. [Next Kraftwerke](https://www.next-kraftwerke.com/vpp/case-studies/virtual-power-plant-flexible-consumer) describes a flexible consumption case study. These offerings motivate the general research direction. The prototype does not replicate their market operations, or establish regulatory or commercial feasibility in Colombia.

The hourly tariff vector, task power/duration and limit are hypothetical assumptions defined in src/model.py.
