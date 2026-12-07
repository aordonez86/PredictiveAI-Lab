"""Training grid and held-out Monte Carlo benchmark."""
import json
from math import ceil
from statistics import mean, stdev
from dataclasses import asdict
from engine import ROOT,load_config,generate,run,fixed,threshold

def summarize(rows):
    if not rows:
        raise ValueError("No simulation outcomes")
    costs=sorted(x["cost"] for x in rows)
    tail=costs[-max(1,ceil(len(costs)*.1)):]
    return {"mean_cost":mean(costs),"p90_cost":costs[ceil(.9*len(costs))-1],"cvar90_cost":mean(tail),
            "mean_service":mean(x["service"] for x in rows),"mean_spent":mean(x["spent"] for x in rows),
            "mean_backlog_days":mean(x["backlog_days"] for x in rows),
            "recovery_censored_rate":mean(x["recovery_day"] is None for x in rows)}

def evaluate(c,paths,policy):
    return [run(c,days,policy) for _,days in paths]

def main():
    c=load_config()
    train=generate(c,42,1000)
    options=[]
    candidates=[]
    for target in (0,25,50,75,100):
        for amount in c.actions[1:]:
            m=summarize(evaluate(c,train,threshold(target,amount)))
            candidates.append({"target":target,"amount":amount,"mean_spent":m["mean_spent"],"mean_service":m["mean_service"]})
            if m["mean_service"]>=c.minimum_service:
                options.append((m["mean_cost"]+c.tail_weight*m["cvar90_cost"],target,amount))
    frontier=[a for a in candidates if not any(
        b["mean_spent"]<=a["mean_spent"] and b["mean_service"]>=a["mean_service"] and
        (b["mean_spent"]<a["mean_spent"] or b["mean_service"]>a["mean_service"]) for b in candidates)]
    chosen=min(options) if options else None
    policies={"fixed":fixed,"threshold":threshold(25,25)}
    if chosen:
        policies["robust"]=threshold(chosen[1],chosen[2])
    test=generate(c,20261130,3000)
    outcomes={k:evaluate(c,test,p) for k,p in policies.items()}
    results={k:summarize(v) for k,v in outcomes.items()}
    sensitivity={}
    for level in ("mild","moderate","severe"):
        subset=generate(c,20261131,500,level)
        sensitivity[level]={k:summarize(evaluate(c,subset,p)) for k,p in policies.items()}
    paired={}
    for k,rows in outcomes.items():
        if k=="fixed":continue
        diff=[a["cost"]-b["cost"] for a,b in zip(rows,outcomes["fixed"])]
        margin=1.96*stdev(diff)/len(diff)**.5
        paired[k]={"mean_cost_difference":mean(diff),"ci95":[mean(diff)-margin,mean(diff)+margin]}
    scenarios={level:[asdict(d) for d in generate(c,103,1,level)[0][1]] for level in ("mild","moderate","severe")}
    payload={"config":asdict(c),"synthetic":True,"calibration_seed":42,"test_seed":20261130,
             "calibration_n":1000,"test_n":3000,"selected":None if chosen is None else {"target":chosen[1],"amount":chosen[2]},
             "calibration_pareto":frontier,"metrics":results,"sensitivity":sensitivity,"paired":paired,"demo_scenarios":scenarios}
    (ROOT/"results.json").write_text(json.dumps(payload,indent=2)+"\n")
    print(json.dumps({k:payload[k] for k in ("selected","metrics","paired")},indent=2))
if __name__=="__main__":
    main()
