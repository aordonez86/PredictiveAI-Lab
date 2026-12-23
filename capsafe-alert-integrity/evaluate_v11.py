"""Schema-verified and lifecycle mutation study; no alert publication."""
import argparse
import json
from datetime import datetime,timedelta,timezone
from pathlib import Path
from random import Random
from lxml import etree
from capsafe import build_alert, validate_batch
from conformance import audit, schema_from_file, tag

ROOT=Path(__file__).resolve().parent


def fixture(index,kind='Alert',reference=''):
    sent=datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(minutes=index)
    root=etree.fromstring(build_alert(f'EX-{index}',sent,kind,reference).encode())
    for info in root.findall(tag('info')):
        expires=info.find(tag('expires'))
        info.remove(expires)
        info.insert(list(info).index(info.find(tag('headline'))),expires)
    return root


def serialize(root):return etree.tostring(root,encoding='unicode')


def case(index,family):
    root=fixture(index)
    if family=='clean':return [serialize(root)],[]
    if family=='enum':root.find(tag('status')).text='Invalid';expected=['schema']
    elif family=='order':node=root.find(tag('sender'));root.remove(node);root.append(node);expected=['schema']
    elif family=='extra':etree.SubElement(root,tag('extra')).text='exercise';expected=['schema']
    elif family=='duplicate_element':root.insert(1,etree.Element(tag('identifier')));expected=['schema']
    elif family=='scope_metadata':root.find(tag('scope')).text='Restricted';expected=['scope_metadata']
    elif family=='missing_severity':info=root.find(tag('info'));info.remove(info.find(tag('severity')));expected=['schema']
    elif family=='clean_chain' or family=='bad_reference' or family=='cancelled_reference':
        update=fixture(index+10,'Update',f'EX-{index}')
        if family=='bad_reference':update.find(tag('references')).text=update.findtext(tag('references')).replace('alerts@example.gov','other@example.gov')
        if family=='cancelled_reference':
            cancel=fixture(index+20,'Cancel',f'EX-{index+10}')
            later=fixture(index+30,'Update',f'EX-{index+10}')
            later.find(tag('references')).text=later.findtext(tag('references')).replace((datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(minutes=index+20)).isoformat(),(datetime(2026,1,1,tzinfo=timezone.utc)+timedelta(minutes=index+10)).isoformat())
            return [serialize(x) for x in (root,update,cancel,later)],['lifecycle']
        return [serialize(root),serialize(update)],([] if family=='clean_chain' else ['lifecycle'])
    else:raise ValueError(family)
    return [serialize(root)],expected


def main(path):
    schema=schema_from_file(path)
    # Frozen families include errors the original hand-written checker did not model.
    families=('clean','clean_chain','enum','order','extra','duplicate_element','scope_metadata','missing_severity','bad_reference','cancelled_reference')
    rng=Random(9223);rows=[]
    for family in families:
        for i in range(20):
            messages,expected=case(rng.randrange(100,10000),family)
            predicted=audit(messages,schema)
            legacy=validate_batch(messages,{'alerts@example.gov'},{'en-US','es-CO'},.25)
            rows.append((family,expected,predicted,legacy))
    per_family={family:{'cases':sum(row[0]==family for row in rows),'exact':sum(row[0]==family and row[1]==row[2] for row in rows),'legacy_flagged':sum(row[0]==family and bool(row[3]) for row in rows)} for family in families}
    result={'version':'1.1.0','evidence':'synthetic exercise mutations, official unmodified XSD','cases':len(rows),'exact_match':sum(e==p for _,e,p,_ in rows)/len(rows),'clean_false_rejection':sum(not e and bool(p) for _,e,p,_ in rows)/sum(not e for _,e,_,_ in rows),'families':per_family,'scope':'Schema validation and exercise lifecycle only; v1.0 local language and geometry policy remains separately available.'}
    (ROOT/'results-v11.json').write_text(json.dumps(result,indent=2)+'\n')
    table=''.join(f'<tr><th>{k}</th><td>{v["exact"]}/{v["cases"]}</td><td>{v["legacy_flagged"]}</td></tr>' for k,v in per_family.items())
    (ROOT/'conformance.html').write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>CAPSAFE conformance</title><style>body{{background:#0b1013;color:#e8eef0;font:16px monospace;max-width:850px;margin:2rem auto;padding:1rem}}table{{border-collapse:collapse;width:100%}}th,td{{padding:10px;border-bottom:1px solid #47565c;text-align:left}}h1{{color:#9bc6eb}}</style><h1>CAPSAFE / CONFORMANCE</h1><p>Official XSD and synthetic exercise mutation audit; no public alert transmission.</p><table><tr><th>Family</th><th>Exact issue match</th><th>Legacy flags</th></tr>{table}</table></html>\n')
    return result

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--schema',required=True);args=ap.parse_args();main(args.schema)
