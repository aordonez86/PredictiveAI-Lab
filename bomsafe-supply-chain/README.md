# BOMSAFE — Software Supply Chain Integrity

An offline semantic audit for software component inventories used by civil organizations. It audits a declared, flat CycloneDX 1.7 JSON profile for missing metadata, reference integrity, duplicate declarations and dependency reachability. It never installs packages, connects to services or inspects private repositories.

## Reproduce

Python 3.12, standard library only. From this directory:

```sh
python -m unittest -v
python bomsafe.py
python ../scripts/render_protective_quality.py bomsafe-supply-chain
python bomsafe.py path/to/bom.json
```

Open `index.html` in a browser for the experimental report. The optional local file stays local. The CLI accepts an inventory up to 5 MB.

## Model and evaluation

The root and declared components form a directed graph, with edges from each component to its dependencies. A graph walk finds reachable components in O(V+E) time, excluding input parsing and sorting. Cycles are allowed and traversal terminates. The stricter local profile requires a dependency row even for a leaf, valid references, explicit version and license declarations. These are audit policies, not universal CycloneDX requirements.

Fifty seeded, clean synthetic documents and six paired single-defect families (50 each) evaluate flagging. The header-only comparison checks format/version exclusively. No field-performance inference follows from these deliberately constructed defects.

## Sources and limitations

- [CycloneDX JSON 1.7 reference](https://cyclonedx.org/docs/1.7/json/)
- [CycloneDX SBOM guidance](https://cyclonedx.org/capabilities/sbom/)

This is a partial semantic profile, not full official JSON Schema validation, license compatibility advice, software authenticity verification, vulnerability discovery or an SBOM generator. Nested inventories and services are outside the profile. License identifiers and expressions are checked for declaration presence, not SPDX syntax. Dependency claims are not independently verified. Full schema validation and public open-source inventory benchmarking are next research steps. Generated documents contain fictional packages and no third-party package code. Repository license applies to project code.
