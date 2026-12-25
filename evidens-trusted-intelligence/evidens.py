"""Audit structured factual claims and their citations; never generate safety advice."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
import json
import re
from collections import Counter
from math import log

ROOT = Path(__file__).resolve().parent

@dataclass(frozen=True)
class Evidence:
    id: str
    subject: str
    field: str
    value: str
    unit: str
    valid_from: str
    valid_until: str | None
    source: str

@dataclass(frozen=True)
class Claim:
    subject: str
    field: str
    value: str
    unit: str
    as_of: str
    citations: tuple[str, ...]


def normalize(value, unit):
    """Explicit, dimension-preserving equivalence only."""
    if unit == 'text':
        return ('text', ' '.join(value.casefold().split()))
    conversion = {'m':('length',Decimal('1')), 'cm':('length',Decimal('.01')),
                  'count':('count',Decimal('1')), 'days':('duration',Decimal('1'))}
    if unit not in conversion:
        raise ValueError('Unsupported unit')
    dimension,scale=conversion[unit]
    try:
        number=Decimal(value)
        if not number.is_finite():raise ValueError('Non-finite number')
        return dimension,number*scale
    except InvalidOperation as exc:
        raise ValueError('Invalid number') from exc


def valid_at(item, as_of):
    start=date.fromisoformat(item.valid_from)
    end=date.fromisoformat(item.valid_until) if item.valid_until else None
    if end and end<start:raise ValueError('Invalid evidence dates')
    return start<=as_of and (end is None or as_of<=end)


def verify(claim, evidence):
    """Fail closed on missing or incompatible citations and conflicting current facts."""
    by_id={row.id:row for row in evidence}
    if len(by_id)!=len(evidence):raise ValueError('Duplicate evidence identifier')
    as_of=date.fromisoformat(claim.as_of)
    expected=normalize(claim.value,claim.unit)
    related=[row for row in evidence if (row.subject,row.field)==(claim.subject,claim.field)]
    cited=[by_id.get(key) for key in claim.citations]
    if not cited or any(row is None for row in cited):return 'missing_citation'
    if any(row not in related for row in cited):return 'citation_mismatch'
    if any(not valid_at(row,as_of) for row in cited):return 'stale_citation'
    current=[row for row in related if valid_at(row,as_of)]
    values={normalize(row.value,row.unit) for row in current}
    if len(values)>1:return 'conflicting_evidence'
    if not values:return 'insufficient_evidence'
    if expected not in values:return 'contradicted'
    return 'supported'


def retrieve(query, evidence, limit=3):
    """Small lexical TF-IDF candidate ranker; never treats similarity as entailment."""
    tokenize=lambda s:re.findall(r'\w+',s.casefold())
    docs=[Counter(tokenize(f'{e.subject} {e.field} {e.value} {e.unit}')) for e in evidence]
    q=Counter(tokenize(query));freq=Counter(t for d in docs for t in d)
    def score(doc):return sum(min(count,doc[t])*log(1+(len(docs)+1)/(freq[t]+1)) for t,count in q.items() if t in doc)
    return [e.id for e,d in sorted(zip(evidence,docs),key=lambda pair:(-score(pair[1]),pair[0].id))[:limit] if score(d)>0]


def load_public():
    return [Evidence(**r) for r in json.loads((ROOT/'data/public_metadata.json').read_text())]


def audit_file(path,evidence):
    data=json.loads(Path(path).read_text())
    if not isinstance(data,list):raise ValueError('Expected list of claims')
    results=[]
    for row in data:
        claim=Claim(**{**row,'citations':tuple(row['citations'])})
        results.append({'claim':row,'verdict':verify(claim,evidence),'candidate_citations':retrieve(f'{claim.subject} {claim.field}',evidence)})
    return results

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('claims');args=parser.parse_args()
    print(json.dumps(audit_file(args.claims,load_public()),indent=2,ensure_ascii=False))
