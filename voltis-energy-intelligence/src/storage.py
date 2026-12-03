"""Virtual solar-storage accounting on historical hourly appliance consumption."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
from scipy.optimize import linprog
from scipy.sparse import diags, hstack, eye

from model import PRICE, load_data, rounded

ROOT = Path(__file__).resolve().parents[1]
EFFICIENCY = 0.95
POWER = 1.0
PV_SIZES = (0.5, 1.0, 2.0)
BATTERY_SIZES = (0, 1, 2, 4)
HORIZON = 10
DISCOUNT = 0.10
PV_CAPEX_PER_KWP = 3_000_000
BATTERY_CAPEX_PER_KWH = 1_800_000
ANNUAL_OM_FRACTION = 0.01


def solar_profile(days: int, kwp: float) -> np.ndarray:
    """Illustrative clear/cloudy repeating profile; no irradiance observations."""
    hours = np.arange(24)
    shape = np.maximum(0, np.sin(np.pi*(hours-6)/12))
    shape[(hours <= 6) | (hours >= 18)] = 0
    shape *= 4.0/shape.sum()  # hypothetical 4 kWh/kWp clear day
    factors = np.resize([1.0, 0.75, 0.55, 0.9, 0.65, 1.0, 0.8], days)
    return (kwp*factors[:, None]*shape).ravel()


def validate(load, pv, size, power, eta):
    load, pv = np.asarray(load, dtype=float), np.asarray(pv, dtype=float)
    if load.ndim != 1 or load.shape != pv.shape or not len(load):
        raise ValueError("Expected matching hourly vectors.")
    if not np.isfinite(load).all() or not np.isfinite(pv).all() or (load < 0).any() or (pv < 0).any():
        raise ValueError("Energy must be finite and nonnegative.")
    if not all(np.isfinite([size,power,eta])) or size < 0 or power < 0 or not 0 < eta <= 1:
        raise ValueError("Invalid battery parameters.")
    return load, pv


def greedy(load, pv, size, power=POWER, eta=EFFICIENCY):
    """Causal self-consumption policy, charging only surplus solar."""
    load, pv = validate(load,pv,size,power,eta)
    charge, discharge, soc = np.zeros(len(load)),np.zeros(len(load)),np.zeros(len(load))
    state = 0.0
    for i, (demand,generation) in enumerate(zip(load,pv,strict=True)):
        surplus, deficit = max(0,generation-demand),max(0,demand-generation)
        charge[i] = min(surplus,power,max(0,(size-state)/eta))
        discharge[i] = min(deficit,power,state*eta)
        state += eta*charge[i]-discharge[i]/eta
        soc[i] = state
    return account(load,pv,charge,discharge,soc)


def oracle(load, pv, price, size, power=POWER, eta=EFFICIENCY):
    """Perfect-foresight LP lower bound on bill, never used as a live schedule."""
    load,pv = validate(load,pv,size,power,eta)
    price = np.asarray(price,dtype=float)
    if price.shape != load.shape or not np.isfinite(price).all() or (price<0).any():
        raise ValueError("Invalid price vector.")
    n = len(load)
    surplus, deficit = np.maximum(pv-load,0), np.maximum(load-pv,0)
    identity = eye(n,format="csr")
    transition = diags([np.ones(n),-np.ones(n-1)],[0,-1],format="csr")
    constraints = hstack([-eta*identity,identity/eta,transition],format="csr")
    bounds = [(0,float(v)) for v in np.minimum(surplus,power)]
    bounds += [(0,float(v)) for v in np.minimum(deficit,power)]
    bounds += [(0,size)]*(n-1)+[(0,0)]
    result = linprog(np.r_[np.zeros(n),-price,np.zeros(n)],A_eq=constraints,
                     b_eq=np.zeros(n),bounds=bounds,method="highs")
    if not result.success:
        raise RuntimeError(result.message)
    charge,discharge,soc = np.split(result.x,3)
    return account(load,pv,charge,discharge,soc)


def account(load,pv,charge,discharge,soc):
    direct = np.minimum(load,pv)
    return {"charge":charge,"discharge":discharge,"soc":soc,
            "direct":direct,"grid":np.maximum(load-direct-discharge,0),
            "curtailment":np.maximum(pv-direct-charge,0)}


def summarize(flow, price):
    return {"bill_cop":float(flow["grid"]@price),
            **{k+"_kwh":float(flow[k].sum()) for k in ("grid","direct","charge","discharge","curtailment")},
            "final_soc_kwh":float(flow["soc"][-1])}


def finance(savings_28d, days, kwp, capacity, annual_factor=1.0):
    capex = kwp*PV_CAPEX_PER_KWP+capacity*BATTERY_CAPEX_PER_KWH
    annual_gross = savings_28d*365/days*annual_factor
    annual_net = annual_gross-capex*ANNUAL_OM_FRACTION
    npv = -capex+sum(annual_net/(1+DISCOUNT)**t for t in range(1,HORIZON+1))
    return {"capex_cop":capex,"annualized_gross_cop":annual_gross,
            "annualized_net_cop":annual_net,"npv_cop":npv,
            "simple_payback_years":capex/annual_net if annual_net>0 else None}


def experiment():
    _,dates,y = load_data()
    start = int(len(y)*.8)
    load = y[start:].ravel()
    days = len(y)-start
    price = np.tile(PRICE,days)
    baseline = float(load@price)
    configs = []
    example_day = int(np.argmax(np.maximum(solar_profile(days,1.0)-load,0).reshape(days,24).sum(axis=1)))
    for kwp in PV_SIZES:
        pv = solar_profile(days,kwp)
        solar_bill = summarize(greedy(load,pv,0),price)["bill_cop"]
        for capacity in BATTERY_SIZES:
            causal = greedy(load,pv,capacity)
            ideal = oracle(load,pv,price,capacity)
            c, o = summarize(causal,price),summarize(ideal,price)
            configs.append({"kwp":kwp,"capacity_kwh":capacity,"pv_kwh":float(pv.sum()),
                            "causal":c,"oracle":o,
                            "finance":finance(baseline-c["bill_cop"],days,kwp,capacity),
                            "battery_incremental_finance":finance(solar_bill-c["bill_cop"],days,0,capacity),
                            "npv_sensitivity":{str(f):finance(baseline-c["bill_cop"],days,kwp,capacity,f)["npv_cop"] for f in (.5,1.,1.5)},
                            "equivalent_charge_cycles":EFFICIENCY*c["charge_kwh"]/capacity if capacity else 0,
                            "daily":[{"date":str(date),"load":load[i*24:(i+1)*24].tolist(),
                                      "pv":pv[i*24:(i+1)*24].tolist(),
                                      **{k:causal[k][i*24:(i+1)*24].tolist() for k in ("grid","soc","charge","discharge")}}
                                     for i,date in enumerate(dates[start:]) if i==example_day]})
    return rounded({"source":"UCI historical household appliance load; synthetic solar and tariffs",
                    "days":days,"baseline_cop":baseline,"baseline_kwh":float(load.sum()),
                    "efficiency":EFFICIENCY,"power_kw":POWER,"discount":DISCOUNT,"horizon_years":HORIZON,
                    "pv_capex_per_kwp":PV_CAPEX_PER_KWP,"battery_capex_per_kwh":BATTERY_CAPEX_PER_KWH,
                    "annual_om_fraction":ANNUAL_OM_FRACTION,"configs":configs})


if __name__ == "__main__":
    report = experiment()
    (ROOT/"public/storage.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    print(json.dumps([{k:v for k,v in c.items() if k!="daily"} for c in report["configs"]],indent=2))
