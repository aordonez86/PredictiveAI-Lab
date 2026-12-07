"""Fit a tabular Q-learning seller and evaluate on disjoint synthetic episodes."""
import json
from pathlib import Path
from random import Random
from statistics import mean, stdev
from negotiation import COSTS, ROUNDS, generate, feasible, accepts, utilities, play, fixed, concession, frontier, nash_offer

ROOT=Path(__file__).resolve().parent


def train(episodes=60000, seed=42):
    if type(episodes) is not int or episodes<1:
        raise ValueError("Positive integer episode count required")
    rng=Random(seed)
    q={(c,t):{a:0.0 for a in feasible(c)} for c in COSTS for t in range(ROUNDS)}
    for i,s in enumerate(generate(seed+1,episodes)):
        epsilon=max(.05,.5*(1-i/episodes))
        for t in range(ROUNDS):
            values=q[s.cost,t]
            a=rng.choice(list(values)) if rng.random()<epsilon else max(values,key=values.get)
            accepted=a is not None and accepts(s,a,t)
            terminal=a is None or accepted or t==ROUNDS-1
            reward=utilities(s,a)[0] if accepted else 0
            target=reward if terminal else reward+max(q[s.cost,t+1].values())
            values[a]+=.03*(target-values[a])
            if terminal:
                break
    return {str(c):[max(q[c,t],key=q[c,t].get) for t in range(ROUNDS)] for c in COSTS}


def evaluate(policy, scenarios):
    scenarios=list(scenarios)
    if not scenarios:
        raise ValueError("Evaluation requires scenarios")
    results=[play(s,policy) for s in scenarios]
    efficient=[(r[0],r[1]) in frontier(s) for r,s in zip(results,scenarios)]
    return {"seller_mean":mean(r[0] for r in results),"buyer_mean":mean(r[1] for r in results),
            "agreement_rate":mean(r[2] for r in results),
            "joint_surplus":mean(r[0]+r[1] for r in results),
            "pareto_rate":mean(efficient),"mean_rounds":mean(r[3] for r in results)},results


def run():
    table=train()
    test=generate(20261129,5000)
    policies={"fixed":fixed,"concession":concession,"q_learning":lambda c,t:table[str(c)][t]}
    metrics={}
    samples={}
    for name,policy in policies.items():
        metrics[name],samples[name]=evaluate(policy,test)
    for name in ("fixed","concession"):
        diff=[a[0]-b[0] for a,b in zip(samples["q_learning"],samples[name])]
        margin=1.96*stdev(diff)/len(diff)**.5
        metrics["q_learning_minus_"+name]={"seller_difference":mean(diff),
            "approx_95_ci":[mean(diff)-margin,mean(diff)+margin]}
    oracle=[utilities(s,a) if (a:=nash_offer(s)) is not None else (0,0) for s in test]
    metrics["nash_full_information"]={"seller_mean":mean(x[0] for x in oracle),
        "buyer_mean":mean(x[1] for x in oracle),"joint_surplus":mean(sum(x) for x in oracle)}
    return {"policy":table,"metrics":metrics,"training_episodes":60000,"test_episodes":5000,
            "training_seed":42,"test_seed":20261129}


if __name__=="__main__":
    result=run()
    (ROOT/"results.json").write_text(json.dumps(result,indent=2)+"\n")
    print(json.dumps(result["metrics"],indent=2))
