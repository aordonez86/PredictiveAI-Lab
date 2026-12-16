import json,random
from pathlib import Path
from statistics import mean
from model import generate,greedy,fairness_policy,metrics,validate

SEEDS=range(200,220)
def main():
    records=[];example=None
    for seed in SEEDS:
        students,capacities=generate(seed);fifo=greedy(students,capacities,sorted(range(len(students)),key=lambda i:students[i].submitted));rng=random.Random(9000+seed);order=list(range(len(students)));rng.shuffle(order);lottery=greedy(students,capacities,order);optimized,score,bonus,report=fairness_policy(students,capacities)
        for assignments in (fifo,lottery,optimized):validate(students,capacities,assignments)
        for policy,assignments in (("FIFO",fifo),("Lottery",lottery),("LUMEN",optimized)):
            records.append({"seed":seed,"policy":policy,**metrics(students,assignments)})
        if seed==200:example=(students,optimized,bonus)
    summary=[]
    for policy in ("FIFO","Lottery","LUMEN"):
        rows=[r for r in records if r["policy"]==policy];summary.append({"policy":policy,**{metric:round(mean(r[metric] for r in rows),4) for metric in ("coverage","mean_urgency","mean_rank","group_gap")}})
    Path("results.json").write_text(json.dumps({"schema":1,"seeds":list(SEEDS),"summary":summary,"runs":records},indent=2)+"\n")
    lines=["Policy | Coverage | Mean urgency | Mean preference rank | Group gap","---|---:|---:|---:|---:"]+[f'{r["policy"]} | {r["coverage"]:.3f} | {r["mean_urgency"]:.3f} | {r["mean_rank"]:.3f} | {r["group_gap"]:.3f}' for r in summary];Path("results.md").write_text("\n".join(lines)+"\n")
    students,assignments,bonus=example;decisions=[]
    for index,session,rank,_ in sorted(assignments)[:12]:
        student=students[index];decisions.append({"student":student.code,"session":session+1,"reason":f"eligible preference {rank+1}; urgency {student.urgency}"})
    Path("decisions-example.json").write_text(json.dumps({"synthetic":True,"selected_equity_bonus":bonus,"sample":decisions},indent=2)+"\n")
    Path("index.html").write_text(f'''<!doctype html><meta charset="utf-8"><title>LUMEN</title><style>body{{background:#0b0f12;color:#e4ebe9;font:16px monospace;margin:5%;max-width:76rem}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;padding:.7rem;border-bottom:1px solid #344}}strong{{color:#87e5ca}}</style><h1>LUMEN / Synthetic allocation audit</h1><p>100 synthetic applicants · 20 sessions · 20 evaluation seeds</p><table><tr><th>Policy</th><th>Coverage</th><th>Urgency</th><th>Preference rank</th><th>Group gap</th></tr>{''.join(f'<tr><td>{r["policy"]}</td><td>{r["coverage"]:.3f}</td><td>{r["mean_urgency"]:.3f}</td><td>{r["mean_rank"]:.3f}</td><td>{r["group_gap"]:.3f}</td></tr>' for r in summary)}</table><p><strong>Lower rank and group gap are preferable.</strong> Results are synthetic and do not establish effects in a school.</p>''')
    print("\n".join(lines))
if __name__=="__main__":main()
