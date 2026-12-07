"""Reconstruct the supplied nominal comparator and stress-test three fixed plans."""
import json
from dataclasses import asdict
from pathlib import Path
import numpy as np
from chronos.experiment import load_inputs, draws, risk
from chronos.scheduler import Event, schedule, verify, metrics

ROOT = Path(__file__).resolve().parents[1]
COMPARATOR = [1,5,4,3,2,0,2,4,3,5,0,0,4,1,5,3,2,1,0,4,1,2,3,5]
SOURCE_COMMIT = "bd1fdc8e690795f2c65ea0e7c6d7d936d105c096"

def run():
    scenario, routes = load_inputs()
    original = json.loads((ROOT / "results-v5.json").read_text())
    nominal = {(r["job"],r["step"]):r["minutes"] for r in original["nominal_durations"]}
    comparator = schedule(scenario,routes,nominal,COMPARATOR)
    if comparator is None:
        raise ValueError("Comparator is not feasible")
    plans = {label:[Event(**e) for e in p["events"]] for label,p in original["selected"].items()}
    plans["nominal_comparator"] = comparator
    scenarios = list(draws(scenario,nominal,range(2000,2200)))
    report = {}
    for label, plan in plans.items():
        verify(scenario,routes,nominal,plan)
        m=metrics(scenario,plan)
        report[label] = {"nominal":m,"nominal_cost":sum(scenario["objective"][k]*m[k] for k in scenario["objective"]),
                         "stress":risk(scenario,plan,scenarios,routes,include_costs=True),
                         "events":[asdict(e) for e in plan]}
    assert report["nominal_comparator"]["nominal_cost"]==173
    assert report["nominal_comparator"]["nominal"]["weighted_tardiness"]==0
    comparisons={}
    for label in ("deterministic","robust"):
        diff=np.array(report[label]["stress"]["costs"])-np.array(report["nominal_comparator"]["stress"]["costs"])
        boot=np.random.default_rng(20261206).choice(diff,size=(2000,len(diff)),replace=True).mean(axis=1)
        comparisons[label]={"mean_cost_reduction":float(diff.mean()),
            "bootstrap_95_interval":np.quantile(boot,[.025,.975]).tolist(),
            "comparator_wins":int((diff>0).sum())}
    return {"source_commit":SOURCE_COMMIT,"synthetic":True,"scenario_seeds":[2000,2199],
            "comparator_chromosome":COMPARATOR,"policies":report,"paired_comparison":comparisons}

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
