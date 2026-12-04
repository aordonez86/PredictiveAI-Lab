"""Synthetic batch-level p-chart experiment with exact binomial limits."""
import json
from pathlib import Path
import numpy as np
from scipy.stats import binom

ROOT=Path(__file__).resolve().parents[1]


def limit(batch_size,p0,alpha):
    if batch_size<1 or not 0<p0<1 or not 0<alpha<1:
        raise ValueError("Invalid chart parameters")
    # Smallest count whose upper-tail probability is at most alpha.
    return next(k for k in range(batch_size+2) if binom.sf(k-1,batch_size,p0)<=alpha)


def experiment():
    n,p0,alpha=100,.02,.01
    threshold=limit(n,p0,alpha)
    rng=np.random.default_rng(654)
    cases=[]
    for p in (p0,.04,.06,.10):
        samples=rng.binomial(n,p,10000)
        cases.append({"defect_rate":p,"simulated_alarm_rate":float(np.mean(samples>=threshold)),
                      "exact_alarm_rate":float(binom.sf(threshold-1,n,p))})
    return {"synthetic":True,"batch_size":n,"in_control_rate":p0,"alpha":alpha,
            "alarm_count":threshold,"cases":cases,"batches_per_case":10000}


if __name__=="__main__":
    (ROOT/"public/spc.json").write_text(json.dumps(experiment(),indent=2)+"\n")
