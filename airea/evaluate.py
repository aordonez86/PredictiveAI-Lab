import json
from pathlib import Path
from statistics import mean
from airea import stations,synthetic_measurements,estimate,routes,exposure

def main():
    rows=stations();measurements=synthetic_measurements(rows);errors=[]
    for measurement in measurements:
        station=next(x for x in rows if x["code"]==measurement["code"]);prediction=estimate((station["latitude"],station["longitude"]),measurement["hour"],rows,measurements,measurement["code"]);errors.append(abs(prediction["pm25"]-measurement["pm25"]))
    route_rows=[]
    for hour in (7,12,18):
        for name,points in routes().items():route_rows.append({"start_hour":hour,"route":name,**{k:round(v,3) for k,v in exposure(points,hour,rows,measurements).items()}})
    output={"schema":1,"station_coordinates":"official metadata","concentrations":"synthetic","seed":86,"hours":24,"stations":len(rows),"leave_one_station_out_mae":round(mean(errors),3),"routes":route_rows};Path("results.json").write_text(json.dumps(output,indent=2)+"\n")
    best=min(route_rows,key=lambda x:x["exposure"]);lines=["Start | Route | Exposure | Mean spread | Max station distance km","---:|---|---:|---:|---:"]+[f'{r["start_hour"]}:00 | {r["route"]} | {r["exposure"]:.3f} | {r["mean_spread"]:.3f} | {r["max_nearest_km"]:.3f}' for r in route_rows];Path("results.md").write_text("\n".join(lines)+"\n")
    def project(point):return f'{(point[1]+74.14)*2200:.1f},{(4.80-point[0])*1800:.1f}'
    paths="".join(f'<polyline aria-label="Synthetic {name} route" points="{" ".join(project(p) for p in points)}"/>' for name,points in routes().items());dots="".join(f'<circle cx="{project((s["latitude"],s["longitude"])).split(",")[0]}" cy="{project((s["latitude"],s["longitude"])).split(",")[1]}" r="3"><title>{s["name"]}</title></circle>' for s in rows)
    Path("index.html").write_text(f'''<!doctype html><meta charset="utf-8"><title>AIREA</title><style>body{{background:#0b1012;color:#dce8e4;font:16px monospace;margin:5%;max-width:76rem}}svg{{width:100%;max-width:38rem;border:1px solid #344}}polyline{{fill:none;stroke:#8de4ca;stroke-width:2}}circle{{fill:#ffcf70}}pre{{overflow:auto}}</style><h1>AIREA / Synthetic exposure comparison</h1><p>Official station coordinates · synthetic PM2.5 concentrations · synthetic routes</p><svg viewBox="0 0 260 210" role="img" aria-label="Five monitoring stations and three synthetic routes">{paths}{dots}</svg><pre>{chr(10).join(lines)}</pre><p>Lowest simulated exposure is {best["route"]} at {best["start_hour"]}:00. This is a software demonstration and not health or travel advice.</p>''');print("\n".join(lines));print("Leave-one-station-out MAE",output["leave_one_station_out_mae"])
if __name__=="__main__":main()
