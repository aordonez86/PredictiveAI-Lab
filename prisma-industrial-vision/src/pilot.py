"""Prospective pilot analysis for pseudonymous, paired inspection records."""
from __future__ import annotations

import argparse
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT=Path(__file__).resolve().parents[1]
FIELDS=("sample_id","group_id","material","order","inspector_a","inspector_b","reference",
        "manual","assisted","manual_seconds","assisted_seconds")
DECISIONS={"normal","defect"}


def validate(rows):
    if not rows:
        raise ValueError("No inspection records")
    ids=set()
    for r in rows:
        if set(r)!=set(FIELDS) or any(r[f] is None or not str(r[f]).strip() for f in FIELDS):
            raise ValueError("Missing or unexpected field")
        if r["sample_id"] in ids:
            raise ValueError("Duplicate sample ID")
        ids.add(r["sample_id"])
        if r["order"] not in {"manual_first","assisted_first"}:
            raise ValueError("Invalid review order")
        if any(r[f] not in DECISIONS for f in ("inspector_a","inspector_b","reference","manual","assisted")):
            raise ValueError("Unrecognized or unresolved decision")
        for f in ("manual_seconds","assisted_seconds"):
            try:
                v=float(r[f])
            except (TypeError,ValueError) as exc:
                raise ValueError("Invalid elapsed time") from exc
            if not math.isfinite(v) or v<=0:
                raise ValueError("Invalid elapsed time")
    return rows


def kappa(a,b):
    a,b=np.asarray(a,dtype=bool),np.asarray(b,dtype=bool)
    observed=float(np.mean(a==b))
    expected=float(a.mean()*b.mean()+(1-a.mean())*(1-b.mean()))
    return {"agreement":observed,"kappa":(observed-expected)/(1-expected) if expected<1 else None}


def confusion(reference,prediction):
    reference,prediction=np.asarray(reference,dtype=bool),np.asarray(prediction,dtype=bool)
    tp=int(np.sum(reference&prediction));fn=int(np.sum(reference&~prediction))
    fp=int(np.sum(~reference&prediction));tn=int(np.sum(~reference&~prediction))
    return {"tp":tp,"fn":fn,"fp":fp,"tn":tn,
            "fnr":fn/(tp+fn) if tp+fn else None,"fpr":fp/(tn+fp) if tn+fp else None}


def zero_failure_n(rate,confidence=.95):
    if not 0<rate<1 or not 0<confidence<1:
        raise ValueError("Rate and confidence must be in (0,1)")
    return math.ceil(math.log1p(-confidence)/math.log1p(-rate))


def analyze(rows,synthetic=False):
    rows=validate(rows)
    groups=defaultdict(list)
    for i,r in enumerate(rows):groups[r["group_id"]].append(i)
    def binary(field):return np.array([r[field]=="defect" for r in rows])
    ref=binary("reference")
    manual=binary("manual");assisted=binary("assisted")
    mt=np.array([float(r["manual_seconds"]) for r in rows]);at=np.array([float(r["assisted_seconds"]) for r in rows])
    delta=mt-at
    # Resample entire physical groups, preserving paired observations.
    rng=np.random.default_rng(123);boot=[];fn_diff=[];fp_diff=[]
    units=list(groups.values())
    for _ in range(1000):
        idx=np.concatenate([units[j] for j in rng.integers(0,len(units),len(units))])
        boot.append(float(delta[idx].mean()))
        positive=idx[ref[idx]];negative=idx[~ref[idx]]
        if len(positive):
            fn_diff.append(float(np.mean(~assisted[positive])-np.mean(~manual[positive])))
        if len(negative):
            fp_diff.append(float(np.mean(assisted[negative])-np.mean(manual[negative])))
    order={}
    for label in ("manual_first","assisted_first"):
        idx=np.array([r["order"]==label for r in rows])
        order[label]={"n":int(idx.sum()),"mean_seconds_saved":float(delta[idx].mean()) if idx.any() else None}
    materials={}
    for material in sorted({r["material"] for r in rows}):
        idx=np.array([r["material"]==material for r in rows])
        materials[material]={"n":int(idx.sum()),"manual":confusion(ref[idx],manual[idx]),
                             "assisted":confusion(ref[idx],assisted[idx])}
    return {"synthetic":synthetic,"n":len(rows),"groups":len(groups),"reference_defects":int(ref.sum()),
            "independent_inspectors":kappa(binary("inspector_a"),binary("inspector_b")),
            "disagreements":int(np.sum(binary("inspector_a")!=binary("inspector_b"))),
            "manual":confusion(ref,manual),"assisted":confusion(ref,assisted),
            "timing":{"manual_mean_seconds":float(mt.mean()),"assisted_mean_seconds":float(at.mean()),
                      "paired_mean_seconds_saved":float(delta.mean()),
                      "group_bootstrap_95_interval":[float(q) for q in np.quantile(boot,[.025,.975])] if len(groups)>1 else None},
            "paired_error_differences":{"fnr_assisted_minus_manual_ci95":[float(q) for q in np.quantile(fn_diff,[.025,.975])] if fn_diff and len(groups)>1 else None,
                                        "fpr_assisted_minus_manual_ci95":[float(q) for q in np.quantile(fp_diff,[.025,.975])] if fp_diff and len(groups)>1 else None,
                                        "valid_bootstrap_fnr":len(fn_diff),"valid_bootstrap_fpr":len(fp_diff)},
            "order":order,"materials":materials,"sample_planning":{"zero_misses_for_5pct_upper_bound":zero_failure_n(.05),
                              "zero_false_rejects_for_5pct_upper_bound":zero_failure_n(.05),
                              "confidence":.95,"independent_items_assumption":True}}


def synthetic_rows(seed=42):
    rng=np.random.default_rng(seed);rows=[]
    for group in range(60):
        material=("cotton","denim","satin")[group%3]
        difficulty=rng.uniform(.05,.2)
        for item in range(4):
            truth=bool(rng.random()<.18)
            def label(error):return "defect" if truth != (rng.random()<error) else "normal"
            t=float(rng.lognormal(math.log(24),.25))
            rows.append(dict(sample_id=f"S{group:03d}-{item}",group_id=f"G{group:03d}",material=material,
                             order="manual_first" if rng.random()<.5 else "assisted_first",
                             inspector_a=label(difficulty),inspector_b=label(difficulty),
                             reference="defect" if truth else "normal",manual=label(.10),assisted=label(.08),
                             manual_seconds=f"{t:.2f}",assisted_seconds=f"{max(1,t*.8+rng.normal(0,3)):.2f}"))
    return rows


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path)
    p.add_argument("--output",type=Path)
    p.add_argument("--synthetic-input",action="store_true",help="Label imported artificial records as synthetic")
    args=p.parse_args()
    if args.input:
        if args.output is None:p.error("Specify --output outside the public directory for real pilot records")
        if (ROOT/"public").resolve() in args.output.resolve().parents:p.error("Do not place real pilot reports in public")
        with args.input.open(newline="",encoding="utf-8-sig") as f:rows=list(csv.DictReader(f))
        synthetic=args.synthetic_input or args.input.resolve()==(ROOT/"pilot/synthetic_example.csv").resolve()
    else:
        rows=synthetic_rows();synthetic=True
        with (ROOT/"pilot/synthetic_example.csv").open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=FIELDS);writer.writeheader();writer.writerows(rows)
    report=analyze(rows,synthetic)
    output=args.output or ROOT/"public/pilot.json"
    output.write_text(json.dumps(report,indent=2)+"\n")
    print(json.dumps(report,indent=2))


if __name__=="__main__":main()
