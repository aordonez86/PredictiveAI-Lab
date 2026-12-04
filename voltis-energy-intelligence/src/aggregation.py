"""Hypothetical group purchasing and cooperative benefit allocation."""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from model import rounded
from portfolio import CLIENTS, generate

ROOT = Path(__file__).resolve().parents[1]
N = len(CLIENTS)
ALL = (1 << N)-1
FEES = (0.10,0.20,0.30)
FACTORS = (0.5,1.0,1.5)
FIXED_COST = 12_000
PER_CLIENT_COST = 3_000
PERIOD_COST = FIXED_COST+N*PER_CLIENT_COST
TIERS = ((0,0),(350,40),(600,80),(800,125))


def members(mask,n=N):
    return [i for i in range(n) if mask & (1 << i)]


def game(volumes,fee,factor=1.0):
    """Net customer savings for each coalition, including opt-out at zero."""
    volumes = np.asarray(volumes,dtype=float)
    n = len(volumes)
    if volumes.ndim != 1 or n == 0 or not np.isfinite(volumes).all() or (volumes<0).any():
        raise ValueError("Expected finite nonnegative volumes.")
    if not (0<=fee<=1 and np.isfinite(factor) and factor>=0):
        raise ValueError("Invalid commission or discount factor.")
    gross,net = {},{}
    for mask in range(1<<n):
        volume = sum(volumes[i] for i in members(mask,n))
        rate = max(rate for threshold,rate in TIERS if volume>=threshold)
        gross[mask] = float(volume*rate*factor)
        net[mask] = gross[mask]*(1-fee)
    return gross,net


def shapley(values,n):
    """Exact expected marginal contribution over all join orders."""
    result = np.zeros(n)
    for order in itertools.permutations(range(n)):
        mask = 0
        for i in order:
            enlarged = mask | (1<<i)
            result[i] += values[enlarged]-values[mask]
            mask = enlarged
    return result/math.factorial(n)


def audit(values,allocation,n):
    grand = (1<<n)-1
    slacks = {mask:float(sum(allocation[i] for i in members(mask,n))-values[mask])
              for mask in range(1,grand)}
    minimum = min(slacks.values(), default=0.)
    efficient = abs(sum(allocation)-values[grand])<=1e-6
    return {"minimum_slack_cop":minimum,"efficient":bool(efficient),
            "in_core":bool(efficient and minimum>=-1e-6)}


def max_min_core(values,n):
    """Maximize the smallest proper-coalition surplus at fixed total value."""
    grand=(1<<n)-1
    if n==1:
        return np.array([values[grand]])
    matrix, rhs = [],[]
    for mask in range(1,grand):
        matrix.append([-float(i in members(mask,n)) for i in range(n)]+[1.])
        rhs.append(-values[mask])
    result=linprog([0.]*n+[-1.],A_ub=matrix,b_ub=rhs,
                   A_eq=[[1.]*n+[0.]],b_eq=[values[grand]],
                   bounds=[(None,None)]*(n+1),method="highs")
    if not result.success:
        raise RuntimeError(result.message)
    return result.x[:n]


def volume_period(seed):
    demand,_=generate(seed)
    return np.array([demand[c].sum() for c in CLIENTS])


def assess_period(volume,fee,factor):
    gross,net=game(volume,fee,factor)
    allocation=shapley(net,N)
    revenue=gross[ALL]*fee
    return {"gross_cop":gross[ALL],"client_net_cop":net[ALL],
            "revenue_cop":revenue,"profit_cop":revenue-PERIOD_COST,
            "core":audit(net,allocation,N)["in_core"]}


def evaluate(periods,fee,factor):
    rows=[assess_period(v,fee,factor) for v in periods]
    profits=np.array([r["profit_cop"] for r in rows])
    return {"mean_gross_cop":float(np.mean([r["gross_cop"] for r in rows])),
            "mean_client_net_cop":float(np.mean([r["client_net_cop"] for r in rows])),
            "mean_revenue_cop":float(np.mean([r["revenue_cop"] for r in rows])),
            "mean_profit_cop":float(profits.mean()),
            "profitable_fraction":float(np.mean(profits>=0)),
            "profit_p05_cop":float(np.quantile(profits,.05)),
            "shapley_core_fraction":float(np.mean([r["core"] for r in rows]))}


def minimum_fee(periods,target=.9):
    """Exact empirical fee threshold for a target break-even fraction."""
    if not periods or not 0<target<=1:
        raise ValueError("Invalid calibration sample or target.")
    required=[]
    for volume in periods:
        gross,_=game(volume,0)
        required.append(PERIOD_COST/gross[ALL] if gross[ALL]>0 else math.inf)
    threshold=sorted(required)[math.ceil(target*len(required))-1]
    return threshold if threshold<=1 else None


def experiment():
    calibration=[volume_period(s) for s in range(1000,1080)]
    test=[volume_period(s) for s in range(2000,2120)]
    training={str(f):evaluate(calibration,f,1.) for f in FEES}
    viable=[f for f in FEES if training[str(f)]["profitable_fraction"]>=.9]
    selected=min(viable) if viable else None
    exact_fee=minimum_fee(calibration)
    volume=test[0]
    scenarios={}
    for factor in FACTORS:
        cases={}
        for fee in FEES:
            gross,net=game(volume,fee,factor)
            allocations={"equal":np.full(N,net[ALL]/N),
                         "volume":volume/volume.sum()*net[ALL],
                         "shapley":shapley(net,N),
                         "max_min":max_min_core(net,N)}
            cases[str(fee)]={"evaluation":evaluate(test,fee,factor),
                             "example":{"gross_cop":gross[ALL],"client_net_cop":net[ALL],
                                        "revenue_cop":gross[ALL]*fee,"profit_cop":gross[ALL]*fee-PERIOD_COST,
                                        "breakeven_fee":PERIOD_COST/gross[ALL] if gross[ALL]>0 else None,
                                        "coalitions":[{"members":[CLIENTS[i] for i in members(m)],
                                                       "value_cop":net[m]} for m in range(1,ALL+1)],
                                        "allocations":{k:{"values":v.tolist(),**audit(net,v,N)} for k,v in allocations.items()}}}
        scenarios[str(factor)]=cases
    return rounded({"synthetic":True,"clients":CLIENTS,"volumes_kwh":volume.tolist(),"period_days":28,
                    "calibration_periods":len(calibration),"test_periods":len(test),
                    "fees":FEES,"factors":FACTORS,"selected_fee":selected,"calibration":training,
                    "exact_fee":exact_fee,
                    "exact_fee_evaluation":evaluate(test,exact_fee,1.) if exact_fee is not None else None,
                    "cost_cop":PERIOD_COST,"tiers":TIERS,"scenarios":scenarios})


if __name__=="__main__":
    report=experiment()
    (ROOT/"public/aggregation.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    print("Selected fee:",report["selected_fee"])
    for factor,cases in report["scenarios"].items():
        print(factor,[(f,c["evaluation"]) for f,c in cases.items()])
