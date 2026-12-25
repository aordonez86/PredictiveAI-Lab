"""Isolated synthetic-file restoration and independent integrity verification."""
from dataclasses import dataclass
from pathlib import Path
from hashlib import sha256
from random import Random
from tempfile import TemporaryDirectory
from time import perf_counter
from statistics import median
import json
import re

ROOT=Path(__file__).resolve().parent

@dataclass(frozen=True)
class Entry:
    filename: str
    size: int
    digest: str


def manifest(payloads):
    return tuple(Entry(name,len(content),sha256(content).hexdigest()) for name,content in sorted(payloads.items()))


def valid_name(name):
    return bool(re.fullmatch(r'file-[0-9]{3}\.bin',name))


def checked_content(entry,folder):
    if not valid_name(entry.filename):raise ValueError('Unexpected synthetic filename')
    path=folder/entry.filename
    if path.is_symlink() or not path.is_file():return None
    content=path.read_bytes()
    if len(content)!=entry.size or sha256(content).hexdigest()!=entry.digest:return None
    return content


def restore(entries,primary,secondary,destination,policy):
    """Destination must be a new directory inside the caller's test sandbox."""
    if policy not in ('presence_only','verified_primary','verified_redundant'):
        raise ValueError('Unknown restore policy')
    if any(not valid_name(entry.filename) for entry in entries) or len({e.filename for e in entries})!=len(entries):
        raise ValueError('Invalid manifest')
    destination.mkdir(exist_ok=False)
    for entry in entries:
        if policy=='presence_only':
            path=primary/entry.filename
            content=path.read_bytes() if path.is_file() and not path.is_symlink() else None
        else:
            content=checked_content(entry,primary)
            if content is None and policy=='verified_redundant':content=checked_content(entry,secondary)
        if content is not None:(destination/entry.filename).write_bytes(content)
    good=sum(checked_content(e,destination) is not None for e in entries)
    present=sum((destination/e.filename).is_file() for e in entries)
    return {'verified':good,'present':present,'invalid_written':present-good,'missing':len(entries)-present,'complete':good==len(entries)}


def build_case(root,seed,regime,count=24):
    rng=Random(seed)
    contents={f'file-{i:03d}.bin':rng.randbytes(rng.randint(128,4096)) for i in range(count)}
    entries=manifest(contents); primary=root/'primary'; secondary=root/'secondary';primary.mkdir();secondary.mkdir()
    failures={'intact':(0,0),'missing':(6,0),'corrupt':(0,6),'mixed':(4,4),'both_degraded':(4,4)}
    missing,corrupt=failures[regime];keys=list(contents);rng.shuffle(keys)
    for name,value in contents.items():
        if name not in keys[:missing]:
            # Accidental byte corruption, same length.
            altered=bytes([value[0]^1])+value[1:] if name in keys[missing:missing+corrupt] else value
            (primary/name).write_bytes(altered)
        if regime!='both_degraded' or name not in keys[:2]:
            (secondary/name).write_bytes(value)
    return entries,primary,secondary


def evaluate():
    regimes=('intact','missing','corrupt','mixed','both_degraded')
    policies=('presence_only','verified_primary','verified_redundant')
    results={};times={p:[] for p in policies}
    for j,regime in enumerate(regimes):
        totals={p:{'files_expected':0,'verified':0,'invalid_written':0,'complete_restores':0} for p in policies}
        for index in range(20):
            with TemporaryDirectory(prefix='restora-synthetic-') as tmp:
                root=Path(tmp);entries,primary,secondary=build_case(root,251200+j*100+index,regime)
                for p in policies:
                    start=perf_counter();r=restore(entries,primary,secondary,root/p,p);times[p].append((perf_counter()-start)*1000)
                    s=totals[p];s['files_expected']+=len(entries);s['verified']+=r['verified'];s['invalid_written']+=r['invalid_written'];s['complete_restores']+=r['complete']
        for s in totals.values():s['verified_fraction']=s['verified']/s['files_expected']
        results[regime]=totals
    report={'evidence':'synthetic accidental file loss or corruption in disposable temporary directories','cases':100,'files_per_case':24,'regimes':results}
    timing={'measurement':'local wall-clock elapsed milliseconds per restore, includes verification and file writes; not reproducible exact','samples_per_policy':100,'median_ms':{p:median(v) for p,v in times.items()}}
    return report,timing

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('--timings');args=parser.parse_args()
    report,timing=evaluate();(ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    if args.timings:Path(args.timings).write_text(json.dumps(timing,indent=2)+'\n')
    print(json.dumps(timing,indent=2))
