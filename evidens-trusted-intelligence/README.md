# EVIDENS — Trusted Intelligence

A bounded evidence-verification layer for civil information review. It accepts structured claims exported by a human or language model, checks supplied citations against a curated evidence register, and exposes lexical retrieval candidates separately. It does not generate emergency advice or automatically certify answers.

## Reproduce

Python 3.12, standard library only. From this directory:

```sh
python -m unittest -v
python evaluate.py
python evidens.py data/example_claims.json
python ../scripts/render_evidence_resilience_dashboards.py evidens-trusted-intelligence
```

Open `index.html` locally. The JSON input contract is illustrated in `data/example_claims.json`. Required fields are `subject`, `field`, `value`, `unit`, `as_of`, and `citations`. Units are explicitly normalized for text, length (m/cm), counts and days. Evidence validity uses closed date intervals. Exact structured matching separates support, contradiction, citation mismatch, missing citation, expired citation and conflicting current evidence. The candidate retrieval uses an offline lexical TF-IDF-style ranker; it does not establish semantic entailment.

## Evaluation

Thirty controlled synthetic subjects each produce eight variants, 240 total. These are construction-based correctness fixtures, not independent real-language samples. The citation-exists baseline accepts any claim whose supplied IDs exist. The structured verifier matches 240/240 expected labels, accepts all 60 supported fixtures, and falsely accepts 0/180 other fixtures, versus 120/180 for citation existence. Three separately curated public metadata examples demonstrate document year and citation mismatches. No language model was executed, no text extractor was trained, and the results do not measure LLM hallucination detection in general. The MVP relies on trusted upstream extraction and source metadata. Future work needs manually labelled natural-language claims, human agreement, source-version control, retrieval recall, and actual NLI/LLM comparison.

## Architecture

```mermaid
flowchart LR
 A[Structured claim JSON] --> B[Validate cited IDs and dates]
 C[Curated source register] --> B
 C --> D[Lexical retrieval candidates]
 B --> E[Normalize comparable facts]
 E --> F[Verdict with human review]
 D --> F
```

## Sources and rights

- [ALCE citation evaluation paper](https://aclanthology.org/2023.emnlp-main.398/), methodological context only.
- [UNGRD community risk education guide](https://repositorio.gestiondelriesgo.gov.co/handle/20.500.11762/157), public bibliographic metadata.
- [NIST SP 800-34 Rev. 1](https://csrc.nist.gov/pubs/sp/800/34/r1/upd1/final), public bibliographic metadata.

The public register contains manually transcribed bibliographic facts, not document excerpts; year-only publication dates use a coarse year boundary for this demo and must not be interpreted as exact publication dates. Source documents retain their rights. Synthetic cases and original implementation follow repository licensing.
