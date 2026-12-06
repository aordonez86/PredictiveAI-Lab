"""Reproducible constrained planning, paired stress testing and Pareto selection."""
import argparse
import json
import random
import subprocess
from dataclasses import asdict
from pathlib import Path
import numpy as np
from chronos.model import train,predict
from chronos.scheduler import schedule,replay,metrics,verify

ROOT=Path(__file__).resolve().parents[1]

def load_inputs():
    scenario=json.loads((ROOT/'data/scenario.json').read_text())
    rows=(ROOT/'data/workshop.txt').read_text().splitlines()[1:]
    routes=[list(map(int,row.split()))[::2] for row in rows]
    if len(scenario['jobs'])!=len(routes) or [j['id'] for j in scenario['jobs']]!=list(range(len(routes))):
        raise ValueError('Scenario job IDs must match workshop routes')
    if any(j['release']<0 or j['due']<j['release'] or j['priority']<1 or
           j['quantity']<1 or j['complexity']<1 for j in scenario['jobs']):
        raise ValueError('Invalid job fields')
    workers=scenario['workers']
    if len({w['id'] for w in workers})!=len(workers) or any(
        not w['shifts'] or not w['skills'] or
        any(a<0 or b<=a for a,b in w['shifts']) or
        w['shifts']!=sorted(w['shifts']) or
        any(a[1]>b[0] for a,b in zip(w['shifts'],w['shifts'][1:]))
        for w in workers):
        raise ValueError('Invalid worker calendars')
    if not set(range(4)).issubset({m for w in workers for m in w['skills']}):
        raise ValueError('Missing machine qualification')
    if not 0<=scenario['downtime_probability']<=1 or not 0<=scenario['duration_noise_sd']<=1:
        raise ValueError('Invalid uncertainty parameters')
    costs=scenario['objective']
    if set(costs)!={'makespan','weighted_tardiness'} or any(v<0 for v in costs.values()) or not any(costs.values()):
        raise ValueError('Invalid cost weights')
    return scenario,routes

def draws(scenario,nominal,seeds):
    for seed in seeds:
        rng=np.random.default_rng(seed)
        sigma=scenario['duration_noise_sd']
        durations={k:max(1,round(v*float(rng.lognormal(-sigma*sigma/2,sigma)))) for k,v in nominal.items()}
        downtime={}
        for machine in range(4):
            if rng.random()<scenario['downtime_probability']:
                start=int(rng.integers(25,110)); downtime[machine]=[(start,start+int(rng.integers(8,31)))]
        yield durations,downtime

def risk(scenario,plan,scenarios,routes,include_costs=False):
    costs=[]; late=[]; spans=[]; infeasible=0
    for durations,downtime in scenarios:
        result=replay(scenario,plan,durations,downtime)
        if result is None:
            infeasible+=1
            # Explicit finite penalty for a failed run, separate from actual completion.
            costs.append(10000); continue
        verify(scenario,routes,durations,result,downtime)
        m=metrics(scenario,result)
        costs.append(sum(scenario['objective'][key]*m[key] for key in scenario['objective']))
        late.append(m['on_time']); spans.append(m['makespan'])
    worst=sorted(costs,reverse=True)[:max(1,int(np.ceil(.1*len(costs))))]
    report={'mean_cost':float(np.mean(costs)),'cvar90':float(np.mean(worst)),
            'mean_makespan_feasible':float(np.mean(spans)) if spans else None,
            'mean_on_time_feasible':float(np.mean(late)) if late else None,
            'failed_runs':infeasible,'runs':len(costs)}
    if include_costs: report['costs']=costs
    return report

def frontier(candidates):
    keys=('makespan','weighted_tardiness','cvar90')
    def dominates(a,b):
        return all(a[k]<=b[k] for k in keys) and any(a[k]<b[k] for k in keys)
    return [c for c in candidates if not any(dominates(other,c) for other in candidates)]

def experiment(binary):
    scenario,routes=load_inputs()
    weights,ml=train(); nominal=predict(scenario['jobs'],routes,weights)
    # C++ seed from the original unconstrained job shop, preserving the integration.
    raw=json.loads(subprocess.check_output([binary,str(ROOT/'data/workshop.txt'),'genetic','42','100'],text=True))
    cpp=[e['job'] for e in raw['events']]
    genes=[j for j,r in enumerate(routes) for _ in r]
    due=sorted(range(len(routes)),key=lambda j:scenario['jobs'][j]['due'])
    due=[j for j in due for _ in routes[j]]
    pool=[genes,cpp,due]
    rng=random.Random(2026)
    for _ in range(60):
        child=pool[rng.randrange(len(pool))].copy()
        for _ in range(5):
            a,b=rng.sample(range(len(child)),2); child[a],child[b]=child[b],child[a]
        pool.append(child)
    fit=list(draws(scenario,nominal,range(100,120)))
    holdout=list(draws(scenario,nominal,range(1000,1100)))
    candidates=[]; plans={}
    for i,chromosome in enumerate(pool):
        plan=schedule(scenario,routes,nominal,chromosome)
        if plan is None: continue
        verify(scenario,routes,nominal,plan)
        m=metrics(scenario,plan); r=risk(scenario,plan,fit,routes)
        candidates.append({'id':i,**m,'cvar90':r['cvar90']})
        plans[i]=plan
    if not candidates:
        raise ValueError('No feasible plan in the candidate pool')
    deterministic=min(candidates,key=lambda c:sum(scenario['objective'][key]*c[key] for key in scenario['objective']))
    robust=min(candidates,key=lambda c:c['cvar90'])
    selected={}
    for label,c in [('deterministic',deterministic),('robust',robust)]:
        plan=plans[c['id']]
        selected[label]={'training':c,'holdout':risk(scenario,plan,holdout,routes,include_costs=True),
                         'events':[asdict(e) for e in plan]}
    differences=np.array(selected['deterministic']['holdout']['costs'])-np.array(selected['robust']['holdout']['costs'])
    bootstrap=np.random.default_rng(73).choice(differences,size=(2000,len(differences)),replace=True).mean(axis=1)
    paired={'mean_cost_reduction':float(differences.mean()),'bootstrap_95_interval':[float(x) for x in np.quantile(bootstrap,[.025,.975])],'robust_wins':int((differences>0).sum())}
    return {'paired_comparison':paired,'scenario':scenario,'duration_model':ml,'nominal_durations':[
        {'job':j,'step':s,'minutes':d} for (j,s),d in nominal.items()],
        'candidates':len(candidates),'pareto':frontier(candidates),'selected':selected}

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('binary');args=parser.parse_args()
    print(json.dumps(experiment(args.binary),indent=2))
