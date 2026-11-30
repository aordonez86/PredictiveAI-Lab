"""Synthetic civil distribution continuity exercise, integer COP and units."""
from dataclasses import dataclass, asdict
from pathlib import Path
from random import Random
import json

ROOT=Path(__file__).resolve().parent

@dataclass(frozen=True)
class Config:
    horizon: int
    initial_inventory: int
    budget: int
    unit_extra_cost: int
    holding_cost: int
    backlog_cost: int
    minimum_service: float
    tail_weight: float
    actions: tuple
    lead_time_days: int
    recovery_backlog_limit: int

    def __post_init__(self):
        integers=(self.horizon,self.initial_inventory,self.budget,self.unit_extra_cost,
                  self.holding_cost,self.backlog_cost,self.lead_time_days,self.recovery_backlog_limit)
        if any(type(v) is not int or v<0 for v in integers) or self.horizon<6 or self.unit_extra_cost<1:
            raise ValueError("Invalid quantities")
        if self.lead_time_days!=1 or not 0<=self.minimum_service<=1 or self.tail_weight<0:
            raise ValueError("Unsupported model parameters")
        if tuple(sorted(set(self.actions)))!=tuple(self.actions) or not self.actions or self.actions[0]!=0 or any(type(a) is not int or a<0 for a in self.actions):
            raise ValueError("Invalid action grid")


def load_config():
    data=json.loads((ROOT/"config.json").read_text())
    data["actions"]=tuple(data["actions"])
    return Config(**data)

@dataclass(frozen=True)
class Day:
    demand: int
    supply: int
    disrupted: bool

@dataclass(frozen=True)
class State:
    inventory: int
    backlog: int=0
    incoming: int=0
    spent: int=0
    cost: int=0

def choices(c,s,last=False):
    return tuple(a for a in c.actions if a*c.unit_extra_cost<=c.budget-s.spent and (not last or a==0))

def step(c,s,event,action,last=False):
    if any(type(v) is not int or v<0 for v in (event.demand,event.supply,s.inventory,s.backlog,s.incoming,s.spent,s.cost)):
        raise ValueError("Invalid state or event")
    if s.spent>c.budget or type(action) is not int or action not in choices(c,s,last):
        raise ValueError("Action violates menu or budget")
    available=s.inventory+s.incoming+event.supply
    served=min(available,s.backlog+event.demand)
    on_time=max(0,served-s.backlog)
    inventory=available-served
    backlog=s.backlog+event.demand-served
    purchase=action*c.unit_extra_cost
    cost=purchase+c.holding_cost*inventory+c.backlog_cost*backlog
    next_state=State(inventory,backlog,action,s.spent+purchase,s.cost+cost)
    return next_state,{"served":served,"on_time":on_time,"demand":event.demand,
                       "supply":event.supply,"action":action,"disrupted":event.disrupted,
                       **asdict(next_state)}

def generate(c,seed,n,severity=None):
    rng=Random(seed)
    paths=[]
    for _ in range(n):
        level=severity if severity is not None else rng.choice(("mild","moderate","severe"))
        duration={"mild":2,"moderate":4,"severe":6}[level]
        fraction={"mild":.75,"moderate":.50,"severe":.25}[level]
        days=[]
        for t in range(c.horizon):
            disrupted=2<=t<2+duration
            supply=round(rng.randint(105,125)*(fraction if disrupted else 1))
            days.append(Day(rng.randint(85,115),supply,disrupted))
        paths.append((level,days))
    return paths

def run(c,days,policy):
    if len(days)!=c.horizon:
        raise ValueError("Unexpected horizon")
    s=State(c.initial_inventory)
    records=[]
    for t,event in enumerate(days):
        action=policy(c,s,event,t)
        s,row=step(c,s,event,action,t==c.horizon-1)
        records.append({"day":t+1,**row})
    demand=sum(r["demand"] for r in records)
    regular=[r for r in records if r["disrupted"]]
    last_disruption=max((r["day"] for r in regular),default=0)
    recovery=None
    streak=0
    for row in records:
        good=(row["day"]>last_disruption and row["backlog"]<=c.recovery_backlog_limit and
              (row["demand"]==0 or row["on_time"]/row["demand"]>=c.minimum_service))
        streak=streak+1 if good else 0
        if streak==2:
            recovery=row["day"]-1
            break
    return {"cost":s.cost,"spent":s.spent,"service":sum(r["on_time"] for r in records)/demand if demand else 1,
            "backlog_days":sum(r["backlog"] for r in records),"end_backlog":s.backlog,
            "recovery_day":recovery,"records":records}

def fixed(c,s,e,t):
    return 0

def threshold(target,amount):
    def policy(c,s,e,t):
        projected=s.inventory+s.incoming+e.supply-s.backlog-e.demand
        request=amount if projected<target else 0
        return max(a for a in choices(c,s,t==c.horizon-1) if a<=request)
    return policy
