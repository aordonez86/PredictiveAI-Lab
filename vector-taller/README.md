# VECTOR Taller

An offline Spanish-language retrieval prototype for garment workshop reference cards. Rust validates the corpus, and C++20 ranks cards using sparse TF-IDF cosine similarity with optional domain glossary expansion.

## Run

Requires Rust 1.74+, a C++20 compiler, and Python 3. No third-party runtime packages.

```sh
cargo test --manifest-path rust/Cargo.toml
cargo run --quiet --manifest-path rust/Cargo.toml -- data/cards.tsv > /tmp/vector-cards.tsv
g++ -std=c++20 -O2 -Wall -Wextra -Werror src/search.cpp -o /tmp/vector-search
/tmp/vector-search /tmp/vector-cards.tsv data/glossary.tsv "máquina omite puntadas"
python3 tests/evaluate.py /tmp/vector-search /tmp/vector-cards.tsv
```

Use `-` instead of the glossary path for the baseline. Output contains up to three card IDs and cosine scores; consult the corresponding text in the corpus. A score is a similarity, not a probability.

## Design

```mermaid
flowchart TD
    A[UTF-8 reference cards] --> B[Rust validation]
    B --> C[Validated TSV]
    C --> D[C++ sparse TF-IDF index]
    E[Spanish query] --> F[Tokenization and optional glossary]
    F --> D
    D --> G[Ranked card IDs]
```

The version 1 interchange format is a header and three nonempty tab-separated fields per row. TSV avoids external JSON parser dependencies for this single-line corpus. Rust rejects malformed UTF-8, duplicate IDs and duplicate normalized bodies before emitting output. It reports errors to stderr. C++ computes smoothed IDF as 1 + log((N+1)/(df+1)), normalizes each weighted vector and ranks by dot product. Glossary terms add 0.8 to the query term frequency. The index is built per invocation.

## Evaluation

40 original synthetic reference cards and 30 manually specified queries with one expected card each. The development split has 20 queries and the test split has 10. The glossary is restricted to development vocabulary. Both splits were authored for this prototype; the test is a fixed illustrative split, not an independently blinded benchmark.

| Method | Dev recall@3 | Dev MRR@3 | Test recall@3 | Test MRR@3 |
|---|---:|---:|---:|---:|
| TF-IDF | 1.00 | 0.9083 | 0.80 | 0.80 |
| TF-IDF + glossary | 1.00 | 1.00 | 0.80 | 0.80 |

Measured with GNU C++ 14.2 on the original corpus. See results.json. Expansion improved development ranking, but neither method improved test retrieval. C01 (unwanted puckering) and C22 (ironing shine) were missed by both. The next experiment should use independently collected paraphrases and workshop-reviewed relevance labels.

## Data and limitations

All data are original synthetic examples distributed under the accompanying MIT license. The cards are illustrative and require workshop review before operational use. No employee or customer data are used. This is lexical information retrieval; no trained embedding model or LLM is included. Spanish normalization supports common precomposed accents, not arbitrary Unicode normalization. No stemming, phrase model, persistent index or production UI. The small dataset cannot establish real-world accuracy or scalability.

See [Spanish learning guide](docs/LEARNING_ES.md).

## Version 5.0 — semantic retrieval laboratory

The original C++ and Rust commands above remain supported. The new local app adds character-trigram and word TF-IDF, a 24-dimensional truncated singular-value decomposition (LSA), exact dense cosine retrieval, and approximate candidate selection using 12 random hyperplanes. Python/NumPy implements the new dense path; the lexical API invokes the original C++ executable. Rust validates the input before building the persistent index.

```sh
python -m pip install -r requirements.txt
python -m vector.build --corpus /tmp/vector-cards.tsv
python -m vector.server --corpus /tmp/vector-cards.tsv --lexical-binary /tmp/vector-search
```

Open http://127.0.0.1:8000. To evaluate and test:

```sh
python -m vector.evaluate
VECTOR_BINARY=/tmp/vector-search python -m unittest discover -s tests -p 'test_v5.py'
```

| Test method | Recall@3 | MRR@3 | Exact top-3 overlap | Mean candidates |
|---|---:|---:|---:|---:|
| C++ lexical + glossary | .80 | .80 | — | 40 |
| Exact LSA | .90 | .90 | 1.00 | 40 |
| Approximate LSA | 1.00 | .9333 | .7667 | 12 |

Approximate retrieval removed some high-ranked exact hits, accidentally improving relevance on this tiny split. It scans every binary signature and reranks only 12 candidates, so it does not establish sublinear search or a production speedup. Original test labels were already visible during version 5 development; these are retrospective comparisons, not independent validation. Raw local timings in results-v5.json are illustrative and hardware-dependent.

The evidence endpoint returns a verbatim source card and identifier when top similarity reaches an experimental .45 threshold; otherwise it abstains. This extractive approach provides grounded evidence without invoking an LLM. The threshold is not calibrated and a wrong card can pass it. The local HTTP service has no authentication, and binds to loopback only; production hosting requires further work.

Persistent NPZ uses no pickle, stores a corpus hash and rejects stale data. Rebuild after changing the corpus. Only load indexes created locally; they are not signed. The dashboard exposes lexical and both LSA modes.

Research references:
- [Scikit-learn LSA documentation](https://scikit-learn.org/stable/modules/generated/sklearn.decomposition.TruncatedSVD.html)
- [Citation evaluation research](https://aclanthology.org/2024.konvens-main.6/)
- [Charikar, random-hyperplane hashing (2002)](https://www.cs.princeton.edu/courses/archive/spring04/cos598B/bib/CharikarEstim.pdf)

### Textile stain guide (5.2)

The web interface includes a separate textile-care catalog of 20 stain categories. Selecting an identified stain and the care/fiber class returns an initial action, precautions and source link. Unknown, silk, dry-clean-only and couture items default to conservative professional referral. Wash-authorized wool has specific guidance. Age and prior heat exposure affect the advice. It is educational guidance, not a validated industrial cleaning procedure; garment care labels and manufacturer instructions take precedence. No chemical mixtures are recommended.

Sources: [ACI stain guide](https://www.cleaninginstitute.org/cleaning-tips/clothes/stain-removal-guide), [DLI stain guidance](https://dlionline.org/stains/), [Woolmark wool care](https://www.woolmark.com/care/removing-stains-from-wool). Catalog entries are original Spanish summaries. The original synthetic retrieval benchmark remains comparable because the catalog is independent.

International research: [IKW, German stain classification](https://www.ikw.org/haushaltspflege/services/haushaltstipps/flecken-entfernen-von-textilien-textilmoebeln-teppichen), [Kao, Japanese first-aid stain guidance](https://www.kao.com/jp/qa/detail/28818/), [GINETEX, Spanish care symbols](https://www.ginetex.es/etiquetado_productos_textiles/simbolos_de_cuidado/), [CCI, textile conservation](https://www.canada.ca/en/conservation-institute/services/care-objects/textiles-costumes/basic-care-textiles.html). Sources differ in intended use: consumer washables, wool care and museum textiles. The catalog uses conservative original summaries, not comparative efficacy trials.

The stain assistant now lists 139 named materials, fibers and textile structures, plus an unknown option. The fabric selector is independent of care-label permission, age and delicate construction. Structure names without confirmed fiber composition default to conservative guidance. A wash-approved label is required before any wet-treatment guidance. The international sources are not evidence that one product is universally more effective than another.
