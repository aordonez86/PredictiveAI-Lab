"""Static evidence reports; shared accessible portfolio styling."""
import argparse
import json
from pathlib import Path
from render_evidence_resilience_dashboards import STYLE, table

ROOT=Path(__file__).resolve().parents[1]

def metron(d):
    return "<p>Synthetic measurement models, independent holdout. No instrument certification.</p>"+table(
        "Propagation comparison",["Model","Exact SD","Linear SD","MC SD","Linear coverage","MC coverage"],
        [(k,v["exact_sd"],v["linear_sd"],v["mc_sd"],f'{v["linear_coverage"]:.2%}',f'{v["mc_coverage"]:.2%}') for k,v in d["models"].items()])

def provenia(d):
    return "<p>Synthetic artifacts and ephemeral keys. Restricted provenance profile.</p>"+table(
        "Verification outcomes",["Case","Documents","Digest-only accepted","Full accepted","Verdicts"],
        [(v["case"],v["cases"],v["digest_only_accepted"],v["decisions"].get("accepted",0),str(v["decisions"])) for v in d["outcomes"]])

def privata(d):
    return "<p>Synthetic counts; educational finite-precision simulation. No production privacy guarantee.</p>"+table(
        "Noise utility",["Epsilon","Trials","Measured MAE","Expected MAE","Measured SD","Expected SD"],
        [(v["epsilon"],v["trials"],v["mae"],v["expected_mae"],v["empirical_sd"],v["expected_sd"]) for v in d["scenarios"]])+table(
        "Budget demonstration",["Metric","Value"],d["composition"].items())

PROJECTS={"metron-uncertainty":("METRON / UNCERTAINTY",metron),
          "provenia-provenance":("PROVENIA / ARTIFACT ASSURANCE",provenia),
          "privata-differential-privacy":("PRIVATA / PRIVACY UTILITY",privata)}

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("project",choices=PROJECTS)
    name=parser.parse_args().project
    folder=ROOT/name
    title,render=PROJECTS[name]
    body=render(json.loads((folder/"results.json").read_text()))
    (folder/"index.html").write_text(f'<!doctype html>\n<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title}</title><style>{STYLE}</style></head><body><main><h1>{title}</h1>{body}</main></body></html>\n')
