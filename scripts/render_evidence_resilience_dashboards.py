"""Render the three civil research reports from deterministic JSON evidence."""
import argparse
import html
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
STYLE='''body{background:#0b1013;color:#e8eef0;font:16px/1.5 ui-monospace,Consolas,monospace;max-width:960px;margin:auto;padding:24px}h1{font-size:1.65rem;color:#8cd7bf;letter-spacing:.04em}h2{font-size:1.1rem}p{max-width:78ch}table{border-collapse:collapse;width:100%;margin:1rem 0}th,td{padding:.6rem;border-bottom:1px solid #61727a;text-align:left}th{color:#9bc6eb}caption{text-align:left;font-weight:bold}a{color:#9bc6eb}.scroll{overflow-x:auto} @media(max-width:600px){body{padding:12px}td,th{padding:.4rem;font-size:.85rem}}'''


def table(title,headers,rows):
    escape=lambda value:html.escape(str(value))
    header=''.join(f'<th scope="col">{escape(c)}</th>' for c in headers)
    body=''.join('<tr>'+''.join(f'<td>{escape(c)}</td>' for c in row)+'</tr>' for row in rows)
    return f'<div class="scroll"><table><caption>{escape(title)}</caption><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>'


def evidens(d):
    cases=table('Controlled fixture labels',['Label','Expected','Matched'],[(k,v,d['per_label_matches'][k]) for k,v in d['label_counts'].items()])
    baseline=table('False accept comparison',['Policy','Accepted','False accepts'],[(k,d['accepted'][k],v) for k,v in d['false_accepts'].items()])
    public=table('Public metadata demonstrations',['Subject','Claim','Verdict'],[(x['claim']['subject'],x['claim']['value'],x['verdict']) for x in d['public_demonstrations']])
    return '<p>Structured citation audit · synthetic fixtures and public bibliographic metadata. No LLM inference or general hallucination benchmark.</p>'+cases+baseline+public


def restora(d):
    rows=[(regime,policy,f'{r["verified_fraction"]:.1%}',r['invalid_written'],r['complete_restores']) for regime,policies in d['regimes'].items() for policy,r in policies.items()]
    return '<p>Disposable synthetic file restore · 20 cases per regime · 24 files per case.</p>'+table('Recovery verification',['Regime','Policy','Verified files','Invalid written','Complete cases'],rows)+'<p>Incomplete cases require human review. Results depend on deliberate fault construction.</p>'


def terrae(d):
    def pct(v):return 'Unavailable' if v is None else f'{v:.2%}'
    rows=[('All sources',d['nasa_all'])]+[(f'Exclude {k}',v) for k,v in d['leave_one_source_out'].items()]
    return '<p>Public aggregated historical evidence · 503 NASA reports, 6,826 SGC inventory records. No coordinates or risk ranking.</p>'+table('NASA source sensitivity',['Subset','Records','Unknown trigger','Tolima among known','HHI'],[(k,v['records'],pct(v['unknown_trigger_fraction']),pct(v['tolima_fraction_of_known']),f'{v["department_hhi"]:.3f}' if v['department_hhi'] is not None else 'Unavailable') for k,v in rows])+table('NASA annual report counts',['Reported year','Count'],d['nasa_year_counts'].items())+table('SGC inventory type counts',['Original category','Count'],d['sgc_type_counts'].items())+'<p>SGC type counts and NASA reports have different definitions. Missing years and source concentration are evidence gaps, not hazard estimates.</p>'

PROJECTS={'evidens-trusted-intelligence':('EVIDENS / CITATION REVIEW',evidens),'restora-digital-resilience':('RESTORA / RECOVERY AUDIT',restora),'terrae-landslide-intelligence':('TERRAE / CATALOG REVIEW',terrae)}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('project',choices=PROJECTS,nargs='?');args=parser.parse_args()
    for name in ([args.project] if args.project else PROJECTS):
        title,render=PROJECTS[name];folder=ROOT/name;d=json.loads((folder/'results.json').read_text());body=render(d)
        (folder/'index.html').write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{STYLE}</style></head><body><main><h1>{title}</h1>{body}</main></body></html>\n')

if __name__=='__main__':main()
