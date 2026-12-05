import csv
import json
import time
from vector.engine import Index, ROOT

index = Index.build(ROOT / 'data/cards.tsv')
with (ROOT / 'data/queries.tsv').open(encoding='utf-8') as file:
    queries = list(csv.DictReader(file, delimiter='\t'))
report = {}
for mode in ('exact', 'approx'):
    report[mode] = {}
    for split in ('dev', 'test'):
        ranks, overlaps, counts, elapsed, evidence_ids = [], [], [], [], []
        for row in queries:
            if row['split'] != split:
                continue
            start = time.perf_counter_ns()
            hits, count = index.search(row['query'], mode)
            elapsed.append((time.perf_counter_ns() - start) / 1e6)
            ids = [hit['id'] for hit in hits]
            evidence = index.answer(row['query'], mode)['evidence']
            evidence_ids.append(evidence[0]['id'] if evidence else None)
            exact = {hit['id'] for hit in index.search(row['query'])[0]}
            overlaps.append(len(exact.intersection(ids)) / max(1, len(exact)))
            counts.append(count)
            ranks.append(ids.index(row['id']) + 1 if row['id'] in ids else 0)
        report[mode][split] = {
            'recall_at_3': sum(r > 0 for r in ranks) / len(ranks),
            'mrr_at_3': sum(1/r for r in ranks if r) / len(ranks),
            'exact_overlap': sum(overlaps) / len(overlaps),
            'mean_candidates': sum(counts) / len(counts),
            'mean_ms': sum(elapsed) / len(elapsed),
            'evidence_coverage': sum(x is not None for x in evidence_ids) / len(evidence_ids),
            'correct_evidence': sum(x == row['id'] for x, row in zip(evidence_ids, [r for r in queries if r['split'] == split])) / len(evidence_ids),
        }
print(json.dumps(report, indent=2))
