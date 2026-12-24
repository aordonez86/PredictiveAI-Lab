"""Retrospective river-level forecast evaluation using only past observations."""
from __future__ import annotations
import csv
import hashlib
import json
import math
from datetime import datetime, timedelta
from pathlib import Path
from statistics import mean, median

ROOT = Path(__file__).resolve().parent
HORIZON = 6


def load_data():
    path = ROOT / 'data/ideam-hourly.csv'
    meta = json.loads((ROOT / 'data/provenance.json').read_text())
    if hashlib.sha256(path.read_bytes()).hexdigest() != meta['snapshot_sha256']:
        raise ValueError('Snapshot checksum mismatch')
    with path.open() as file:
        rows = [(datetime.fromisoformat(r['hour_local']), float(r['level_m'])) for r in csv.DictReader(file)]
    if len({t for t, _ in rows}) != len(rows) or any(not math.isfinite(v) for _, v in rows):
        raise ValueError('Invalid snapshot')
    return dict(rows)


def examples(values, horizon=HORIZON):
    """Use 12 contiguous past hours and an observed target, never fill missing hours."""
    result = []
    for t in sorted(values):
        lag = [values.get(t - timedelta(hours=i)) for i in range(12)]
        target_time = t + timedelta(hours=horizon)
        if any(v is None for v in lag) or target_time not in values:
            continue
        current = lag[0]
        result.append((t, target_time, (1., lag[0]-lag[3], lag[0]-lag[6], lag[0]-median(lag)), values[target_time]-current, current))
    return result


def split(rows):
    """Fixed calendar cutoffs; no training or calibration label crosses its boundary."""
    a, b = datetime(2025, 10, 15), datetime(2025, 11, 15)
    train = [r for r in rows if r[1] < a]
    cal = [r for r in rows if r[0] >= a and r[1] < b]
    test = [r for r in rows if r[0] >= b]
    if min(map(len, (train,cal,test))) < 30:
        raise ValueError('Insufficient chronological evidence')
    return train, cal, test


def quantile_fit(rows, q):
    """Deterministic batch subgradient descent on linear pinball loss."""
    beta = [0.] * 4
    scale = [1.] + [max(.05, math.sqrt(mean(r[2][j]**2 for r in rows))) for j in range(1,4)]
    data = [(tuple(x/s for x,s in zip(r[2],scale)),r[3]) for r in rows]
    for step in range(700):
        grad = [0.] * 4
        for x,y in data:
            residual = y-sum(a*b for a,b in zip(x,beta))
            g = -q if residual > 0 else (1-q if residual < 0 else 0.)
            for j in range(4):
                grad[j] += g*x[j]
        rate = .08 / math.sqrt(step+1)
        beta = [b-rate*g/len(data) for b,g in zip(beta,grad)]
    return tuple(b/s for b,s in zip(beta,scale))


def predict(row, models):
    return sorted(row[4]+sum(a*b for a,b in zip(row[2],beta)) for beta in models)


def conformal_radius(scores, alpha=.1):
    rank = math.ceil((len(scores)+1)*(1-alpha))
    if rank > len(scores):
        raise ValueError('Too few calibration examples')
    return max(0., sorted(scores)[rank-1])


def metrics(rows, intervals):
    targets = [r[3]+r[4] for r in rows]
    return {'mae_m':mean(abs(y-mid) for y,(_,mid,_) in zip(targets,intervals)),
            'coverage':mean(lo <= y <= hi for y,(lo,_,hi) in zip(targets,intervals)),
            'mean_width_m':mean(hi-lo for lo,_,hi in intervals),
            'interval_score':mean(hi-lo+20*max(lo-y,0)+20*max(y-hi,0) for y,(lo,_,hi) in zip(targets,intervals))}


def evaluate(values):
    train,cal,test = split(examples(values))
    models = [quantile_fit(train,q) for q in (.05,.5,.95)]
    def observed(r): return r[3]+r[4]
    def raw(r): return predict(r,models)
    radius = conformal_radius([max(lo-observed(r),observed(r)-hi) for r in cal for lo,_,hi in [raw(r)]])
    persistence_radius = conformal_radius([abs(r[3]) for r in cal])
    policies = {'persistence':[(r[4]-persistence_radius,r[4],r[4]+persistence_radius) for r in test],
                'quantile': [raw(r) for r in test],
                'calibrated_quantile':[(lo-radius,mid,hi+radius) for lo,mid,hi in map(raw,test)]}
    expected = int((max(values)-min(values)).total_seconds()/3600)+1
    return {'evidence':'historical public IDEAM sensor observations, unvalidated','horizon_hours':HORIZON,'observed_hours':len(values),'missing_hours':expected-len(values),'counts':{'train':len(train),'calibration':len(cal),'test':len(test)},'test_period':[test[0][0].isoformat(),test[-1][1].isoformat()],'nominal_coverage':.9,'calibration_radius_m':radius,'metrics':{k:metrics(test,v) for k,v in policies.items()},'sample':[{'time':r[1].isoformat(),'observed':observed(r),'lower':lo,'median':mid,'upper':hi} for r,(lo,mid,hi) in zip(test[-72:],policies['calibrated_quantile'][-72:])]}


if __name__ == '__main__':
    report = evaluate(load_data())
    (ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k!='sample'},indent=2))
