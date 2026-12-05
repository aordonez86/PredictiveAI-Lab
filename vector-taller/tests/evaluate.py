import csv
import json
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
binary, corpus = sys.argv[1:3]
with (root / "data/queries.tsv").open(encoding="utf-8") as file:
    queries = list(csv.DictReader(file, delimiter="\t"))

def search(query, glossary):
    result = subprocess.check_output([binary, corpus, glossary, query], text=True)
    return [line.split("\t")[0] for line in result.splitlines()]

report = {}
for mode, glossary in [("baseline", "-"), ("expanded", str(root / "data/glossary.tsv"))]:
    report[mode] = {}
    for split in ("dev", "test"):
        rows = [row for row in queries if row["split"] == split]
        ranks = []
        for row in rows:
            hits = search(row["query"], glossary)
            ranks.append(hits.index(row["id"]) + 1 if row["id"] in hits else 0)
        report[mode][split] = {
            "queries": len(rows), "recall_at_3": sum(r > 0 for r in ranks) / len(rows),
            "mrr_at_3": sum(1 / r for r in ranks if r) / len(rows),
            "misses": [row["id"] for row, rank in zip(rows, ranks) if not rank],
        }
assert search("zzzzzz", "-") == []
assert search("puntadas saltadas", "-")[0] == "C03"
assert search("PUNTADAS SALTADAS", "-") == search("puntadas saltadas", "-")
assert search("cremallera atascada", "-")[0] == "C15"
print(json.dumps(report, indent=2))
