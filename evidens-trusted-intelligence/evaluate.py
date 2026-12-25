"""Controlled citation audit. Labels are explicit fixture construction, not LLM judgments."""
from collections import Counter
from dataclasses import replace
from random import Random
from evidens import Evidence,Claim,verify,retrieve,ROOT,audit_file,load_public
import json


def fixtures():
    rng=Random(2512)
    for index in range(30):
        subject=f'Synthetic bulletin {index:03d}'
        n=rng.randint(5,75)
        a=Evidence(f'a{index}',subject,'reference length',str(n),'m','2025-01-01',None,'synthetic')
        other=Evidence(f'b{index}',subject,'revision number','2','count','2025-01-01',None,'synthetic')
        stale=replace(a,id=f'old{index}',valid_from='2024-01-01',valid_until='2024-12-31')
        conflict=replace(a,id=f'c{index}',value=str(n+5))
        claim=Claim(subject,a.field,str(n),'m','2026-12-25',(a.id,))
        records=[a,other,stale]
        yield 'supported',claim,records
        yield 'supported',replace(claim,value=str(n*100),unit='cm'),records
        yield 'contradicted',replace(claim,value=str(n+1)),records
        yield 'citation_mismatch',replace(claim,citations=(other.id,)),records
        yield 'missing_citation',replace(claim,citations=()),records
        yield 'missing_citation',replace(claim,citations=('unknown',)),records
        yield 'stale_citation',replace(claim,citations=(stale.id,)),records
        yield 'conflicting_evidence',claim,records+[conflict]


def evaluate():
    rows=list(fixtures());labels=Counter();matches=Counter();false_accept={'citation_exists':0,'structured':0};accepted={'citation_exists':0,'structured':0}
    for expected,claim,evidence in rows:
        pred=verify(claim,evidence);labels[expected]+=1;matches[expected]+=pred==expected
        baseline=bool(claim.citations) and all(c in {e.id for e in evidence} for c in claim.citations)
        for key,accept in [('citation_exists',baseline),('structured',pred=='supported')]:
            accepted[key]+=accept;false_accept[key]+=accept and expected!='supported'
    return {'evidence':'240 synthetic structured citation fixtures; separate three public metadata demonstrations','cases':len(rows),'exact_matches':sum(matches.values()),'label_counts':dict(labels),'per_label_matches':dict(matches),'false_accepts':false_accept,'accepted':accepted,'unsupported_cases':len(rows)-labels['supported'],'public_demonstrations':audit_file(ROOT/'data/example_claims.json',load_public())}

if __name__=='__main__':
    report=evaluate();(ROOT/'results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='public_demonstrations'},indent=2))
