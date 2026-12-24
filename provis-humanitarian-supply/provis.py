"""Offline, aggregate synthetic perishable-stock policy experiment."""
from dataclasses import dataclass
from itertools import product
from pathlib import Path
from random import Random
from statistics import mean
import json

ROOT=Path(__file__).resolve().parent
DAYS=60

@dataclass(frozen=True)
class Lot:
    expires: int
    received: int
    quantity: int


def scenario(seed, surge=False, slow=False):
    rng=Random(seed)
    demand=tuple(max(0,round(rng.gauss((3 if slow and 10<=day<40 else 10)+(9 if surge and 18<=day<35 else 0),3))) for day in range(DAYS))
    lead=tuple(rng.randint(2,5 if surge else 3) for _ in demand)
    life=tuple(rng.randint(4,14) if slow else rng.randint(8,22) for _ in demand)
    return demand,lead,life


def simulate(case, policy, reorder, quantity):
    demand,lead,life=case
    stock=[Lot(5,-1,20),Lot(15,-3,30)]
    arrivals=[]
    received=50; ordered=0; served=0; expired=0; backlog_cost=0; holding=0
    for day,wanted in enumerate(demand):
        # Lots expire before service on the stated day.
        expired+=sum(l.quantity for l in stock if l.expires<=day)
        stock=[l for l in stock if l.expires>day]
        today=[lot for arrival,lot in arrivals if arrival==day]
        received+=sum(l.quantity for l in today)
        stock.extend(today)
        arrivals=[(arrival,lot) for arrival,lot in arrivals if arrival>day]
        remaining=wanted
        stock.sort(key=(lambda l:(l.expires,l.received)) if policy=='FEFO' else (lambda l:(l.received,l.expires)))
        after=[]
        for lot in stock:
            used=min(lot.quantity,remaining)
            remaining-=used;served+=used
            if lot.quantity>used:after.append(Lot(lot.expires,lot.received,lot.quantity-used))
        stock=after
        backlog_cost+=remaining
        on_hand=sum(l.quantity for l in stock)
        holding+=on_hand
        position=on_hand+sum(l.quantity for _,l in arrivals)
        if position<=reorder and day+lead[day]<len(demand):
            date=day+lead[day]
            arrivals.append((date,Lot(date+life[day],date,quantity)))
            ordered+=quantity
    ending=sum(l.quantity for l in stock)
    assert received==served+expired+ending
    assert received==50+ordered
    cost=5*backlog_cost+2*expired+.05*holding+ordered
    return {'demand':sum(demand),'served':served,'expired':expired,'unmet':backlog_cost,'ordered':ordered,'ending':ending,'holding_unit_days':holding,'cost_index':cost}


def summarize(outcomes):
    return {'fill_rate':sum(r['served'] for r in outcomes)/sum(r['demand'] for r in outcomes),
            'mean_expired':mean(r['expired'] for r in outcomes),'mean_unmet':mean(r['unmet'] for r in outcomes),'mean_ordered':mean(r['ordered'] for r in outcomes),'mean_cost_index':mean(r['cost_index'] for r in outcomes),'cvar90_cost':mean(sorted(r['cost_index'] for r in outcomes)[-max(1,len(outcomes)//10):])}


def evaluate():
    calibration=[scenario(10000+i,i%3==0,i%3==1) for i in range(180)]
    candidates=list(product((20,30,40,50),(20,30,40,50)))
    scores=[(mean(simulate(c,'FEFO',r,q)['cost_index'] for c in calibration),r,q) for r,q in candidates]
    _,best_r,best_q=min(scores)
    policies={'fifo_fixed':('FIFO',30,40),'fefo_fixed':('FEFO',30,40),'fefo_tuned':('FEFO',best_r,best_q)}
    regimes={}
    for index,(label,surge,slow) in enumerate([('standard',False,False),('surge',True,False),('slow_demand',False,True)]):
        cases=[scenario(20000+i+index*1000,surge,slow) for i in range(300)]
        outcomes={k:[simulate(c,*v) for c in cases] for k,v in policies.items()}
        regimes[label]={k:summarize(v) for k,v in outcomes.items()}
        rng=Random(40001+index);diff=[a['cost_index']-b['cost_index'] for a,b in zip(outcomes['fefo_tuned'],outcomes['fifo_fixed'])]
        boots=sorted(mean(rng.choices(diff,k=len(diff))) for _ in range(500))
        regimes[label]['paired_tuned_minus_fifo_cost_ci95']=[boots[12],boots[487]]
    return {'evidence':'synthetic aggregate civilian consumable inventory','horizon_days':DAYS,'calibration_scenarios':180,'test_scenarios_per_regime':300,'policies':{k:list(v) for k,v in policies.items()},'cost_weights':{'unmet':5,'expired':2,'holding_unit_day':.05,'ordered':1},'regimes':regimes}

if __name__=='__main__':
    report=evaluate();(ROOT/'results.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
