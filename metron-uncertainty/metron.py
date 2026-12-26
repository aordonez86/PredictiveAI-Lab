"""Compare covariance propagation with independent Monte Carlo coverage."""
import csv
import json
import math
import statistics
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COV = 2 * 1.5 * .7
MODELS = {
    "linear_transfer": (11, math.sqrt(4 + .04*2.25 + .4*COV), 11,
                        math.sqrt(4 + .04*2.25 + .4*COV)),
    "correlated_product": (50, math.sqrt(25*4 + 100*2.25 + 100*COV),
                           50+COV, math.sqrt(25*4+100*2.25+100*COV+4*2.25+COV**2)),
    "quadratic_near_zero": (0, 0, 1, math.sqrt(2)),
}


def sample(binary, seed, count):
    output = subprocess.check_output([str(binary), str(seed), str(count)], text=True)
    rows = [tuple(map(float, r)) for r in csv.reader(output.splitlines())]
    if len(rows) != count or any(len(row) != len(MODELS) for row in rows):
        raise ValueError("Unexpected sample output")
    return list(zip(*rows))


def coverage(values, interval):
    lo, hi = interval
    return sum(lo <= v <= hi for v in values)/len(values)


def summarize(reference, holdout, parameters):
    nominal, linear_sd, exact_mean, exact_sd = parameters
    lo, hi = statistics.quantiles(reference, n=40, method="inclusive")[0::38]
    linear_interval = (nominal-1.95996398454*linear_sd, nominal+1.95996398454*linear_sd)
    return {
        "exact_mean": round(exact_mean,6), "exact_sd": round(exact_sd,6),
        "mc_mean": round(statistics.mean(reference),6),
        "mc_sd": round(statistics.stdev(reference),6),
        "linear_sd": round(linear_sd,6),
        "mc_interval": [round(lo,6),round(hi,6)],
        "linear_interval": [round(v,6) for v in linear_interval],
        "mc_coverage": round(coverage(holdout,(lo,hi)),6),
        "linear_coverage": round(coverage(holdout,linear_interval),6),
    }


def evaluate():
    with tempfile.TemporaryDirectory() as tmp:
        binary = Path(tmp)/"sampler"
        subprocess.run(["g++","-std=c++20","-O2","-Wall","-Wextra","-Werror",
                        str(ROOT/"sampler.cpp"),"-o",str(binary)], check=True)
        reference = sample(binary, 26001, 60000)
        holdout = sample(binary, 26002, 60000)
    return {"evidence":"synthetic Gaussian measurement models", "reference_draws":60000,
            "holdout_draws":60000,"models":{name:summarize(a,b,params)
            for (name,params),a,b in zip(MODELS.items(),reference,holdout)}}


if __name__ == "__main__":
    (ROOT/"results.json").write_text(json.dumps(evaluate(), indent=2)+"\n")
