"""Compare identical scalar kernels using shared Gaussian samples."""
from __future__ import annotations

import argparse
import json
import math
import platform
import random
import statistics
import subprocess
import tempfile
import time
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]


def sample(draws,paired,spot=100.,drift=.05,sigma=.2,years=1.):
    center=(drift-.5*sigma*sigma)*years
    scale=sigma*math.sqrt(years)
    mean=m2=0.
    for n,z in enumerate(draws,1):
        value=spot*math.exp(center+scale*z)
        if paired:value=.5*value+.5*spot*math.exp(center-scale*z)
        delta=value-mean
        mean+=delta/n
        m2+=delta*(value-mean)
    se=math.sqrt(m2/(n-1)/n)
    return {"mean":mean,"se":se,"ci_low":mean-1.95996398454*se,"ci_high":mean+1.95996398454*se,
            "independent_units":n,"paths":n*(2 if paired else 1)}


def timed(draws,paired):
    times=[]
    for _ in range(5):
        start=time.perf_counter()
        r=sample(draws,paired)
        times.append((time.perf_counter()-start)*1000)
    return {**r,"median_ms":statistics.median(times)}


def experiment(binary,sizes):
    rng=random.Random(2026)
    draws=[rng.gauss(0,1) for _ in range(max(sizes))]
    rows=[]
    for n in sizes:
        if n<4 or n%2:raise ValueError("Sizes must be even and at least four")
        vector=draws[:n]
        with tempfile.TemporaryDirectory() as directory:
            source=Path(directory)/"normals.txt"
            source.write_text("\n".join(format(x,'.17g') for x in vector)+"\n")
            cpp=json.loads(subprocess.check_output([str(binary.resolve()),str(source),"100",".2"],text=True))
        py={"ordinary":timed(vector,False),"antithetic":timed(vector[:n//2],True)}
        for method in py:
            for key in ("mean","se","ci_low","ci_high"):
                if not math.isclose(py[method][key],cpp[method][key],rel_tol=1e-11,abs_tol=1e-11):
                    raise AssertionError(f"Mismatch {method}: {key}")
            assert py[method]["paths"]==cpp[method]["paths"]==n
        rows.append({"paths":n,"cpp":cpp,"python":py,
                     "speedup":{k:py[k]["median_ms"]/cpp[k]["median_ms"] for k in py},
                     "variance_reduction":(cpp["ordinary"]["se"]/cpp["antithetic"]["se"])**2})
    coverage={k:0 for k in ("ordinary","antithetic")}
    trials=100
    for seed in range(trials):
        r=json.loads(subprocess.check_output([str(binary.resolve()),"100",".05",".2","1","10000",str(seed)],text=True))
        for k in coverage:
            coverage[k]+=r[k]["ci_low"]<=r["analytic_mean"]<=r[k]["ci_high"]
    return {"coverage_experiment":{"trials":trials,"paths_per_trial":10000,"covered":coverage},
            "synthetic":True,"market":{"spot":100,"drift":.05,"volatility":.2,"years":1},
            "seed":2026,"repetitions":5,"platform":platform.platform(),"python_version":platform.python_version(),
            "compiler":subprocess.check_output(["c++","--version"],text=True).splitlines()[0],
            "method":"Shared Gaussian draws, same scalar Welford kernel; I/O and random generation excluded.",
            "rows":rows}


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--binary",type=Path,default=ROOT/"build/axiom_mc")
    p.add_argument("--sizes",type=int,nargs="+",default=[10000,100000,1000000])
    p.add_argument("--output",type=Path,default=ROOT/"public/report.json")
    args=p.parse_args()
    r=experiment(args.binary,args.sizes)
    args.output.write_text(json.dumps(r,indent=2)+"\n")
    for row in r["rows"]:
        print(row["paths"],row["speedup"],row["variance_reduction"])
