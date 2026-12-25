"""Accessible static reports from the three protective-quality experiments."""
import argparse
import json
from pathlib import Path
from render_evidence_resilience_dashboards import STYLE, table

ROOT = Path(__file__).resolve().parents[1]


def bomsafe(d):
    return "<p>Controlled synthetic inventory documents. Semantic profile audit, not complete specification validation.</p>"+table("Paired fixture outcomes",["Case","Documents","Flagged"],[(x["case"],x["documents"],x["flagged"]) for x in d["cases"]])


def mosaic(d):
    return "<p>120 synthetic scenes; 3 paired cloud-mask policies. No satellite-image validation.</p>"+table("Coverage and contamination tradeoff",["Scenario","Radius (px)","Retained","Contamination among retained","Clean rejected"],[(x["regime"],x["radius"],f'{x["kept"]/x["pixels"]:.1%}',f'{x["contamination_fraction"]:.2%}' if x["contamination_fraction"] is not None else "Unavailable",x["clean_rejected"]) for x in d["policies"]])


def caloris(d):
    return "<p>Controlled synthetic anomaly evaluation and historical NASA POWER grid samples. Historical flags are descriptive, without ground-truth event labels.</p>"+table("Synthetic holdout performance",["Policy","Recall","False positive rate"],[(k,f'{v["recall"]:.1%}',f'{v["false_positive_rate"]:.1%}') for k,v in d["policies"].items()])+table("Historical grid-point samples, 2023–2025",["Sample","Scored days","Monthly flags","Global flags","Missing"],[(x["city_grid_sample"],x["scored"],x["monthly_flags"],x["global_flags"],x["missing_or_invalid"]) for x in d["historical"]])


PROJECTS = {"bomsafe-supply-chain":("BOMSAFE / INVENTORY AUDIT",bomsafe),"mosaic-imagery-quality":("MOSAIC / OBSERVATION QUALITY",mosaic),"caloris-climate-resilience":("CALORIS / HISTORICAL TEMPERATURE",caloris)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("project", choices=PROJECTS)
    args = parser.parse_args()
    title, render = PROJECTS[args.project]
    folder = ROOT / args.project
    body = render(json.loads((folder/"results.json").read_text()))
    (folder/"index.html").write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{STYLE}</style></head><body><main><h1>{title}</h1>{body}</main></body></html>\n')


if __name__ == "__main__":
    main()
