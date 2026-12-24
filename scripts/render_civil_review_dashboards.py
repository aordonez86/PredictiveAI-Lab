"""Render self-contained evidence dashboards from the frozen experiment results."""
import argparse
import html
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
STYLE='''body{background:#0b1013;color:#e8eef0;font:16px/1.5 ui-monospace,Consolas,monospace;max-width:960px;margin:auto;padding:24px}h1{font-size:1.65rem;letter-spacing:.04em;color:#8cd7bf}h2{font-size:1.1rem;margin-top:2rem}p{max-width:78ch}table{width:100%;border-collapse:collapse;margin:1rem 0}th,td{text-align:left;padding:.6rem;border-bottom:1px solid #61727a}th{color:#9bc6eb}caption{text-align:left;font-weight:bold}a{color:#9bc6eb}button,input{font:inherit}svg{width:100%;height:auto} .scroll{overflow-x:auto} @media(max-width:600px){body{padding:12px}th,td{padding:.4rem;font-size:.85rem}}'''


def table(title,headers,rows):
    esc=lambda x:html.escape(str(x))
    head=''.join(f'<th scope="col">{esc(h)}</th>' for h in headers)
    body=''.join('<tr>'+''.join(f'<td>{esc(c)}</td>' for c in row)+'</tr>' for row in rows)
    return f'<div class="scroll"><table><caption>{esc(title)}</caption><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def render_rivus(d):
    rows=[(k,f'{v["mae_m"]:.3f}',f'{v["coverage"]:.1%}',f'{v["mean_width_m"]:.3f}',f'{v["interval_score"]:.3f}') for k,v in d['metrics'].items()]
    sample=d['sample']; low=min(min(x['observed'],x['lower']) for x in sample);high=max(max(x['observed'],x['upper']) for x in sample)
    def point(i,v):return f'{55+i*680/(len(sample)-1):.2f},{205-(v-low)*175/max(high-low,1e-9):.2f}'
    def xy(key):return ' '.join(point(i,x[key]) for i,x in enumerate(sample))
    polygon=xy('lower')+' '+' '.join(point(i,sample[i]['upper']) for i in reversed(range(len(sample))))
    plot=f'''<svg viewBox="0 0 760 255" role="img" aria-label="Last 72 historical test targets, actual level, median prediction and calibrated interval"><title>Historical held-out predictions, metres</title><line x1="55" y1="205" x2="735" y2="205" stroke="#9bc6eb"/><line x1="55" y1="30" x2="55" y2="205" stroke="#9bc6eb"/><text x="2" y="35" fill="#e8eef0" font-size="12">{high:.2f}</text><text x="2" y="205" fill="#e8eef0" font-size="12">{low:.2f}</text><polygon points="{polygon}" fill="#456d65"/><polyline points="{xy('observed')}" fill="none" stroke="#ffffff" stroke-width="2"/><polyline points="{xy('median')}" fill="none" stroke="#e4bc79" stroke-width="2" stroke-dasharray="6 3"/><text x="55" y="229" fill="#e8eef0" font-size="12">{sample[0]['time'][:10]}</text><text x="640" y="229" fill="#e8eef0" font-size="12">{sample[-1]['time'][:10]}</text></svg>'''
    return '<p>Historical IDEAM observations · 6-hour horizon · unvalidated sensor source.</p>'+table('Held-out metrics',['Policy','MAE (m)','Coverage','Width (m)','Interval score'],rows)+f'<h2>Last 72 held-out targets</h2>{plot}<p>Solid white: observed. Dashed amber: median. Shaded region: calibrated interval. Target coverage 90%; temporal dependence may invalidate formal coverage guarantees.</p>'+table('Recent prediction values',['Time','Observed (m)','Median','Lower','Upper'],[(s['time'],*[f'{s[k]:.3f}' for k in ('observed','median','lower','upper')]) for s in sample[-12:]])


def render_provis(d):
    rows=[]
    for regime,policies in d['regimes'].items():
        for name,v in policies.items():
            if not isinstance(v,dict):continue
            rows.append((regime,name,f'{v["fill_rate"]:.1%}',f'{v["mean_expired"]:.2f}',f'{v["mean_cost_index"]:.1f}',f'{v["cvar90_cost"]:.1f}'))
    return '<p>Synthetic generic civil consumables · 300 paired scenarios per regime · illustrative cost index.</p>'+table('Held-out policy comparison',['Regime','Policy','Fill rate','Expired units','Mean cost','CVaR90'],rows)+table('Frozen policies',['Policy','Rotation','Reorder point','Order quantity'],[(k,*v) for k,v in d['policies'].items()])


def render_lucent(d):
    suggestions={v['id']:v['replacement'] for v in d['suggestions']}
    return '<p>Controlled design-token fixtures · checks on declared opaque sRGB colors and semantic cues.</p>'+table('WCAG contrast and color-use checks',['Cue','Contrast','Minimum','Issues','Palette suggestion'],[(r['id'],f'{r["ratio"]:.3f}:1',r['minimum'],', '.join(r['issues']) or 'None in scope',suggestions[r['id']] or '—') for r in d['results']])+'<p>Contrast suggestions do not resolve a color-only semantic issue. Validate actual rendered interfaces with manual and assistive-technology review.</p>'

PROJECTS={'rivus-hydrological-intelligence':('RIVUS / HISTORICAL REVIEW',render_rivus),'provis-humanitarian-supply':('PROVIS / SUPPLY ASSURANCE',render_provis),'lucent-accessibility':('LUCENT / ACCESSIBILITY AUDIT',render_lucent)}

def main():
    parser=argparse.ArgumentParser();parser.add_argument('project',choices=PROJECTS,nargs='?');args=parser.parse_args()
    for key in ([args.project] if args.project else PROJECTS):
        title,render=PROJECTS[key];folder=ROOT/key;data=json.loads((folder/'results.json').read_text());body=render(data)
        (folder/'index.html').write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{STYLE}</style></head><body><main><h1>{title}</h1>{body}<p>Research evidence for qualified civil review.</p></main></body></html>\n')

if __name__=='__main__':main()
