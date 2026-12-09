"""Weekly price validation, chronological comparison and budget simulation."""
import argparse
import csv
from collections import defaultdict
from datetime import date, timedelta
from html import escape
import json
from math import ceil, isfinite, sin, tau
from pathlib import Path
from random import Random
from statistics import mean

ROOT = Path(__file__).resolve().parent
WEEK = timedelta(days=7)
FIELDS = {'week_end', 'product', 'market', 'unit', 'price', 'source'}

def read_csv(path):
    groups = defaultdict(dict)
    with path.open(encoding='utf-8-sig', newline='') as handle:
        reader = csv.DictReader(handle)
        if set(reader.fieldnames or []) != FIELDS:
            raise ValueError('Unexpected CSV columns')
        for row in reader:
            if None in row or any(not v or not v.strip() for v in row.values()):
                raise ValueError('Missing or unexpected value')
            period = date.fromisoformat(row['week_end'])
            price = float(row['price'])
            if period.weekday() != 4 or row['unit'] != 'COP/kg' or not isfinite(price) or price <= 0:
                raise ValueError('Expected Friday, COP/kg and positive finite price')
            key = (row['product'].strip(), row['market'].strip())
            if period in groups[key]:
                raise ValueError('Duplicate product-market-week')
            groups[key][period] = (price, row['source'])
    if not groups:
        raise ValueError('CSV has no observations')
    return groups

def synthetic():
    rng = Random(20261208)
    groups = {}
    for i, product in enumerate(('Papa', 'Tomate', 'Cebolla', 'Plátano', 'Zanahoria')):
        for j, market in enumerate(('Mercado simulado A', 'Mercado simulado B', 'Mercado simulado C')):
            groups[product, market] = {
                date(2023, 1, 6) + t*WEEK: (
                    round((1100+250*i+80*j)*(1+.22*sin(t*tau/52+i)) + rng.gauss(0,80), 2),
                    'Synthetic generator seed 20261208',
                ) for t in range(156) if (t+i+j)%43 != 0
            }
    return groups

def forecast_at(series, target):
    previous = target-WEEK
    if previous not in series:
        return None
    last = series[previous][0]
    seasonal = target-52*WEEK
    lagged = series.get(seasonal)
    prior_season = series.get(seasonal-WEEK)
    if lagged is None or prior_season is None:
        return None
    return {'persistence': last, 'seasonal_change': max(0., last + lagged[0]-prior_season[0])}

def evaluate(series):
    dates = sorted(series)
    weeks = (dates[-1]-dates[0]).days//7+1
    report = {'observations': len(dates), 'weeks': weeks, 'coverage': len(dates)/weeks,
              'from': str(dates[0]), 'to': str(dates[-1]),
              'observed': [{'week':str(d), 'price':series[d][0], 'source':series[d][1]} for d in dates],
              'evaluation': None, 'next': None}
    rows = [(day,series[day][0],p) for day in dates if (p := forecast_at(series,day)) is not None]
    if len(rows) < 36:
        return report
    n = len(rows)//3
    validation, calibration, test = rows[:-2*n], rows[-2*n:-n], rows[-n:]
    maes = lambda rows,m: mean(abs(actual-p[m]) for _,actual,p in rows)
    method = min(('persistence','seasonal_change'), key=lambda m: maes(validation,m))
    errors = sorted(abs(actual-p[method]) for _,actual,p in calibration)
    rank = ceil(.9*(len(errors)+1))
    radius = errors[rank-1] if rank <= len(errors) else None
    test_errors = [abs(actual-p[method]) for _,actual,p in test]
    report['evaluation'] = {'method':method, 'test_weeks':n,
        'selected_mae':mean(test_errors), 'persistence_mae':maes(test,'persistence'),
        'coverage_90_target':mean(e<=radius for e in test_errors) if radius is not None else None,
        'validation_end':str(validation[-1][0]), 'calibration_end':str(calibration[-1][0]),
        'test_start':str(test[0][0])}
    if (next_values := forecast_at(series, dates[-1]+WEEK)) is not None:
        point=next_values[method]
        report['next']={'week':str(dates[-1]+WEEK), 'point':point,
                        'low':max(0.,point-radius) if radius is not None else None,
                        'high':point+radius if radius is not None else None}
    return report

def run(groups, provenance):
    return {'provenance':provenance, 'unit':'COP/kg', 'series':[
        {'product':product, 'market':market, **evaluate(series)}
        for (product,market),series in sorted(groups.items())]}

def dashboard(reports, kg):
    blocks = []
    for report in reports:
        rows = []
        for s in report['series']:
            e, f = s['evaluation'], s['next']
            nums = [str(s['observations']), f"{s['coverage']:.1%}",
                    f"{e['selected_mae']:,.1f} / {e['persistence_mae']:,.1f}" if e else 'Insuficiente',
                    f"{f['point']:,.0f}" if f else '—',
                    f"{f['low']*kg:,.0f}–{f['high']*kg:,.0f}" if f and f['low'] is not None else '—']
            rows.append('<tr>'+''.join(f'<td>{escape(value)}</td>' for value in [s['product'],s['market'],*nums])+'</tr>')
        blocks.append(f"<h2>{escape(report['provenance'])}</h2><div class='scroll'><table><thead><tr><th>Producto</th><th>Mercado</th><th>Semanas observadas</th><th>Cobertura</th><th>MAE modelo / persistencia</th><th>Próxima semana (COP/kg)</th><th>Presupuesto estimado ({kg:g} kg)</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>")
    return """<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Canasta Mayorista</title><style>:root{color-scheme:dark;background:#111716;color:#e5eee9;font:16px/1.55 ui-monospace,monospace}main{max-width:1100px;margin:5vh auto;padding:0 1rem}h1{font-size:clamp(2rem,6vw,4rem);margin:0}p,th{color:#a9c8ba}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:.55rem;border-bottom:1px solid #41534b}.scroll{overflow:auto}h2{margin-top:2rem;font-size:1.1rem}</style><main><h1>Canasta Mayorista</h1><p>Precios semanales · pesos colombianos por kilogramo</p>""" + ''.join(blocks) + '</main></html>'

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--input',type=Path,default=ROOT/'data/sipsa_sample.csv')
    parser.add_argument('--output',type=Path,default=ROOT)
    parser.add_argument('--kg',type=float,default=10)
    args=parser.parse_args()
    if not isfinite(args.kg) or not 0 < args.kg <= 1000000:
        parser.error('--kg must be positive and at most 1000000')
    reports=[run(read_csv(args.input),'Datos observados · archivo CSV'),run(synthetic(),'Demostración · datos sintéticos')]
    args.output.mkdir(parents=True,exist_ok=True)
    (args.output/'report.json').write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    (args.output/'index.html').write_text(dashboard(reports,args.kg),encoding='utf-8')

if __name__=='__main__':
    main()
