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
