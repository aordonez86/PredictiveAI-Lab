"""Synthetic multi-business investment portfolio under a common capital budget."""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

from model import PRICE, rounded
from storage import finance, greedy, solar_profile, summarize

ROOT = Path(__file__).resolve().parents[1]
CLIENTS = ("Bakery", "Bookshop", "Design studio")
OPTIONS = ((0.,0), (0.5,0), (1.,0), (2.,0), (1.,1), (2.,1), (2.,2))
BUDGETS = (6_000_000, 9_000_000, 12_000_000)
DAYS = 28


def generate(seed: int, days: int = DAYS):
    """Fictional hourly shop demand, no actual company or facility."""
    rng = np.random.default_rng(seed)
    hours = np.arange(24)
    profiles = (
        0.18 + 0.85*((hours>=5)&(hours<12)) + 0.25*((hours>=12)&(hours<17)),
        0.06 + 0.62*((hours>=10)&(hours<19)),
        0.10 + 0.95*((hours>=8)&(hours<18)),
    )
    weather = rng.uniform(.55,1.,days)
    pv = (solar_profile(1,1).reshape(1,24)*weather[:,None]).ravel()
    demand = {}
    for name, profile in zip(CLIENTS, profiles, strict=True):
        daily = rng.lognormal(0,.15,(days,1))
        demand[name] = np.maximum(0,profile*daily+rng.normal(0,.08,(days,24))).ravel()
    return demand,pv


def options_for(demand,pv):
    prices = np.tile(PRICE,len(demand)//24)
    base = float(demand@prices)
    options = []
    for kwp,capacity in OPTIONS:
        m = summarize(greedy(demand,pv*kwp,capacity),prices)
        savings = base-m["bill_cop"]
        options.append({"kwp":kwp,"capacity_kwh":capacity,"baseline_cop":base,
                        "bill_cop":m["bill_cop"],"grid_kwh":m["grid_kwh"],
                        **finance(savings,len(demand)//24,kwp,capacity)})
    return options


def select(options,budget,equal=False):
    """Exact choice of one configuration per business; unspent capital allowed."""
    if budget < 0 or not np.isfinite(budget) or not options or any(not group for group in options):
        raise ValueError("Expected nonnegative budget and nonempty option groups.")
    best = None
    for idx in itertools.product(*(range(len(group)) for group in options)):
        chosen = [group[i] for group,i in zip(options,idx,strict=True)]
        cost = sum(c["capex_cop"] for c in chosen)
        if cost>budget or (equal and any(c["capex_cop"]>budget/len(options) for c in chosen)):
            continue
        key = (-sum(c["npv_cop"] for c in chosen),cost,idx)
        if best is None or key<best:
            best=key
    if best is None:
        raise ValueError("No affordable configuration.")
    return best[2]


def evaluate(options,indices):
    selected = [group[i] for group,i in zip(options,indices,strict=True)]
    total = {k:sum(c[k] for c in selected) for k in ("capex_cop","npv_cop","bill_cop","baseline_cop","grid_kwh")}
    total["savings_cop"] = total["baseline_cop"]-total["bill_cop"]
    total["clients"] = [{"name":name,**c} for name,c in zip(CLIENTS,selected,strict=True)]
    return total


def experiment():
    train,pv_train=generate(140)
    test,pv_test=generate(221)
    cal=[options_for(train[c],pv_train) for c in CLIENTS]
    hold=[options_for(test[c],pv_test) for c in CLIENTS]
    budgets={}
    for budget in BUDGETS:
        equal=select(cal,budget,equal=True)
        pooled=select(cal,budget)
        budgets[str(budget)]={"equal":evaluate(hold,equal),"pooled":evaluate(hold,pooled),
                              "calibration_npv_equal":sum(g[i]["npv_cop"] for g,i in zip(cal,equal,strict=True)),
                              "calibration_npv_pooled":sum(g[i]["npv_cop"] for g,i in zip(cal,pooled,strict=True))}
    return rounded({"synthetic":True,"calibration_days":DAYS,"test_days":DAYS,"combinations":len(OPTIONS)**len(CLIENTS),
                    "budgets":budgets,"default_budget":9_000_000,"clients":CLIENTS})


if __name__=="__main__":
    report=experiment()
    (ROOT/"public/portfolio.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    for b,v in report["budgets"].items():
        print(b,[(k,round(v[k]["npv_cop"]),round(v[k]["savings_cop"]),round(v[k]["capex_cop"])) for k in ("equal","pooled")])
