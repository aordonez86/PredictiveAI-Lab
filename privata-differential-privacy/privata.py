"""Synthetic-only privacy-budget and utility experiment."""
import json
import math
import random
import statistics
from pathlib import Path


class Budget:
    """Fixed-point epsilon accounting, in millionths."""
    def __init__(self, limit):
        if type(limit) is not int or limit <= 0:
            raise ValueError("Positive integer budget required")
        self.limit=limit
        self.spent=0

    def reserve(self, cost):
        if type(cost) is not int or cost <= 0:
            raise ValueError("Positive integer cost required")
        if self.spent+cost>self.limit:
            raise ValueError("Privacy budget exhausted")
        self.spent+=cost
        return cost/1_000_000


def laplace(rng, epsilon):
    if not math.isfinite(epsilon) or epsilon<=0:
        raise ValueError("Positive finite epsilon required")
    # Strictly interior uniform draws for this finite-precision simulation.
    u=(rng.getrandbits(52)+.5)/2**52-.5
    return -math.copysign(1,u)*math.log1p(-2*abs(u))/epsilon


def release_synthetic_count(count, cost, budget, rng):
    if type(count) is not int or count<0:
        raise ValueError("Nonnegative synthetic count required")
    epsilon=budget.reserve(cost)
    return count+laplace(rng,epsilon)


def evaluate():
    rng=random.Random(26003)
    scenarios=[]
    for cost in (100000,250000,500000,1000000,2000000):
        epsilon=cost/1_000_000
        errors=[]
        for i in range(20000):
            count=(i%100)+1
            errors.append(release_synthetic_count(count,cost,Budget(cost),rng)-count)
        scenarios.append({"epsilon":epsilon,"trials":len(errors),
           "mae":round(statistics.mean(map(abs,errors)),6),"expected_mae":1/epsilon,
           "empirical_sd":round(statistics.stdev(errors),6),
           "expected_sd":round(math.sqrt(2)/epsilon,6)})
    budget=Budget(1000000)
    permitted=blocked=0
    for _ in range(6):
        try:
            release_synthetic_count(50,250000,budget,rng)
            permitted+=1
        except ValueError:
            blocked+=1
    return {"evidence":"synthetic counts only; finite precision seeded simulation, no production guarantee",
            "scenarios":scenarios,"composition":{"limit":budget.limit,"spent":budget.spent,
            "permitted":permitted,"blocked":blocked}}


if __name__=="__main__":
    Path("results.json").write_text(json.dumps(evaluate(),indent=2)+"\n")
