"""Aggregate-only catalog provenance and coverage-sensitivity analysis."""
from collections import Counter,defaultdict
from datetime import datetime,timezone
from hashlib import sha256
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen
from math import log
import json

ROOT=Path(__file__).resolve().parent
NASA='https://gis.earthdata.nasa.gov/portal/rest/services/Landslides/COOLR_Reports_Points/FeatureServer/0/query'
SGC='https://services1.arcgis.com/Og2nrTKe5bptW02d/arcgis/rest/services/Inventario_de_movimientos_en_masa/FeatureServer/0/query'
NASA_FILTER="country_code='CO' OR country_name='Colombia'"
NASA_QUERY={'where':NASA_FILTER,'outFields':'event_date,admin_division_name,landslide_trigger,event_import_source,landslide_category','returnGeometry':'false','f':'json','resultRecordCount':2000,'orderByFields':'event_date ASC'}
SGC_QUERY={'where':'1=1','groupByFieldsForStatistics':'TIPO','outStatistics':json.dumps([{'statisticType':'count','onStatisticField':'FID','outStatisticFieldName':'n'}]),'returnGeometry':'false','f':'json'}


def key(value):return str(value).strip() if value is not None and str(value).strip() else 'unknown'


def normalize_trigger(value):
    value=key(value).casefold().replace(' ','_')
    if value in ('unknown','none','not_reported','n/a'):return 'unknown'
    if value in ('rain','downpour','continuous_rain','heavy_rainfall'):return 'rain-related reported trigger'
    return 'other reported trigger'


def aggregate(nasa,sgc,nasa_total,sgc_total):
    for payload in (nasa,sgc):
        if payload.get('error') or payload.get('exceededTransferLimit'):raise ValueError('Incomplete source response')
    records=nasa['features'];types=sgc['features']
    if len(records)!=nasa_total:raise ValueError('NASA count mismatch')
    by_source=defaultdict(lambda:{'years':Counter(),'departments':Counter(),'triggers':Counter(),'categories':Counter()})
    for feature in records:
        if 'geometry' in feature:raise ValueError('Unexpected geometry')
        row=feature['attributes'];source=key(row['event_import_source']);d=by_source[source]
        timestamp=row['event_date'];year=str(datetime.fromtimestamp(timestamp/1000,timezone.utc).year) if timestamp is not None else 'unknown'
        d['years'][year]+=1;d['departments'][key(row['admin_division_name'])]+=1;d['triggers'][normalize_trigger(row['landslide_trigger'])]+=1;d['categories'][key(row['landslide_category'])]+=1
    sgc_types={key(f['attributes']['TIPO']):f['attributes']['n'] for f in types}
    if sum(sgc_types.values())!=sgc_total:raise ValueError('SGC count mismatch')
    return {'nasa_total':nasa_total,'sgc_total':sgc_total,'nasa_by_import_source':{k:{field:dict(sorted(v.items())) for field,v in d.items()} for k,d in sorted(by_source.items())},'sgc_types':dict(sorted(sgc_types.items()))}


def load_snapshot():
    p=ROOT/'data/aggregates.json';meta=json.loads((ROOT/'data/provenance.json').read_text())
    if sha256(p.read_bytes()).hexdigest()!=meta['snapshot_sha256']:raise ValueError('Snapshot checksum mismatch')
    d=json.loads(p.read_text());validate(d);return d


def validate(d):
    total=0
    for source,groups in d['nasa_by_import_source'].items():
        if any(not isinstance(v,int) or v<0 for group in groups.values() for v in group.values()):raise ValueError('Invalid counts')
        counts={sum(v.values()) for v in groups.values()}
        if len(counts)!=1:raise ValueError('Inconsistent NASA margins')
        total+=counts.pop()
    if total!=d['nasa_total'] or sum(d['sgc_types'].values())!=d['sgc_total']:raise ValueError('Inconsistent totals')


def combined(sources):
    result={k:Counter() for k in ('years','departments','triggers','categories')}
    for d in sources.values():
        for field,counts in d.items():result[field].update(counts)
    return result


def stats(groups):
    n=sum(groups['years'].values());regions=groups['departments'];known=n-regions.get('unknown',0)
    if not n:return {'records':0,'unknown_trigger_fraction':None,'tolima_fraction_of_known':None,'department_hhi':None}
    return {'records':n,'unknown_trigger_fraction':groups['triggers'].get('unknown',0)/n,'tolima_fraction_of_known':regions.get('Tolima',0)/known if known else None,'department_hhi':sum((count/known)**2 for key,count in regions.items() if key!='unknown') if known else None}


def evaluate(d):
    validate(d);sources=d['nasa_by_import_source'];all_groups=combined(sources)
    sensitivity={name:stats(combined({k:v for k,v in sources.items() if k!=name})) for name in sources}
    within={name:stats(combined({name:v})) for name,v in sources.items()}
    return {'evidence':'public aggregate historical catalog records, not verified distinct events or population incidence','nasa_all':stats(all_groups),'nasa_by_source':within,'leave_one_source_out':sensitivity,'nasa_year_counts':dict(sorted(all_groups['years'].items())),'nasa_department_counts':dict(sorted(all_groups['departments'].items())),'nasa_category_counts':dict(sorted(all_groups['categories'].items())),'sgc_total':d['sgc_total'],'sgc_type_counts':d['sgc_types'],'comparison_boundary':'SGC layer has no occurrence-date or administrative-division field. Catalog and inventory counts cannot estimate equal coverage, overlap, risk or reporting completeness.'}


def request(url,params):
    with urlopen(url+'?'+urlencode(params),timeout=40) as response:return json.load(response)


def refresh(output):
    nasa=request(NASA,NASA_QUERY);sgc=request(SGC,SGC_QUERY)
    n=request(NASA,{'where':NASA_FILTER,'returnCountOnly':'true','f':'json'})['count']
    s=request(SGC,{'where':'1=1','returnCountOnly':'true','f':'json'})['count']
    d=aggregate(nasa,sgc,n,s)
    with Path(output).open('x') as file:json.dump(d,file,indent=2,ensure_ascii=False);file.write('\n')

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--refresh-to');args=parser.parse_args()
    if args.refresh_to:refresh(args.refresh_to)
    else:
        result=evaluate(load_snapshot());(ROOT/'results.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n');print(json.dumps(result,indent=2,ensure_ascii=False))
