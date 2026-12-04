"""Historical EPM tariff benchmark and hypothetical consumption replay."""
from __future__ import annotations

import argparse
import datetime as dt
import json
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np

from model import PRICE, BASELINE, job_load, optimize, rounded
from portfolio import CLIENTS, generate
from storage import greedy

ROOT=Path(__file__).resolve().parents[1]
SOURCE="https://www.datos.gov.co/resource/sfcd-b3ey.json"
FILTER="tipodetarifa='No Residencial' AND tipodedato='Industrial y Comercial' AND tipodeinformacion='Monomia' AND nivel='I'"
MONTHS="enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
# Published November 2026, EPM Antioquia, level I, industrial/commercial monomial.
CURRENT={"epm":1275.36,"shared":1237.24,"customer":1199.13}
REFERENCE="https://www.epm.com.co/content/dam/epm/clientes-y-usuarios/energia/tarifas-energia/Tarifas%202026/11.PublicacionTarifasNoviembre182026_ANT_OM.pdf"


def normalize(rows):
    seen={}
    for r in rows:
        if (r["tipodetarifa"],r["tipodedato"],r["tipodeinformacion"],r["nivel"]) != ("No Residencial","Industrial y Comercial","Monomia","I"):
            raise ValueError("Unexpected tariff category")
        date=dt.date(int(r["year"]),MONTHS.index(r["mes"].strip().lower())+1,1)
        rate={k:float(r[field]) for k,field in (("epm","propiedadepm"),("shared","compartido"),("customer","propiedaddelcliente"))}
        if date in seen or any(not np.isfinite(v) or v<=0 for v in rate.values()):
            raise ValueError("Duplicate month or invalid tariff")
        seen[date]=rate
    if not seen:
        raise ValueError("No tariff records")
    return [{"month":d.isoformat()[:7],**seen[d]} for d in sorted(seen)]


def fetch():
    url=SOURCE+"?"+urllib.parse.urlencode({"$where":FILTER,"$limit":1000})
    with urllib.request.urlopen(url,timeout=30) as response:
        rows=json.load(response)
    return normalize(rows)


def missing_months(rows):
    observed={r["month"] for r in rows}
    first,last=rows[0]["month"],rows[-1]["month"]
    a,b=map(int,first.split("-"))
    end_y,end_m=map(int,last.split("-"))
    return [f"{i//12:04d}-{i%12+1:02d}" for i in range(a*12+b-1,end_y*12+end_m) if f"{i//12:04d}-{i%12+1:02d}" not in observed]


def replay():
    history=json.loads((ROOT/"data/epm_industrial_history.json").read_text())
    demand,pv=generate(221)
    results={}
    for asset,rate in CURRENT.items():
        clients=[]
        for name in CLIENTS:
            load=demand[name]
            base=float(load.sum()*rate)
            solar=greedy(load,pv,0)
            storage=greedy(load,pv,1)
            clients.append({"name":name,"kwh":float(load.sum()),"reference_cop":base,
                            "solar_cop":float(solar["grid"].sum()*rate),
                            "storage_cop":float(storage["grid"].sum()*rate)})
        results[asset]=clients
    # An exact counterfactual: same 2.4 kWh at a flat rate, regardless of schedule.
    flat=np.full(24,CURRENT["epm"])
    base=job_load(BASELINE)
    alternative=job_load(optimize(np.zeros(24),flat))
    return rounded({"source":SOURCE,"reference_pdf":REFERENCE,"reference_month":"2026-11",
                    "history":history,"missing_months":missing_months(history),"current":CURRENT,
                    "synthetic":True,"days":28,"clients":results,
                    "flat_shift":{"reference_cop":float(flat@base),"optimized_cop":float(flat@alternative),
                                  "savings_cop":float(flat@(base-alternative))},
                    "illustrative_hourly_shift":{"reference_cop":float(PRICE@base),
                                                "optimized_cop":float(PRICE@job_load(optimize(np.zeros(24))))}})


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--refresh-history",action="store_true")
    args=p.parse_args()
    if args.refresh_history:
        (ROOT/"data/epm_industrial_history.json").write_text(json.dumps(fetch(),indent=2)+"\n")
    report=replay()
    (ROOT/"public/colombia.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    print("Historical months",len(report["history"]),"missing",report["missing_months"],"flat shift",report["flat_shift"])
