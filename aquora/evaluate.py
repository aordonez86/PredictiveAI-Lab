import json,random
from pathlib import Path
from statistics import mean
from aquora import evaluate,CALIBRATION,END
SEEDS=tuple(range(100,120));BOOTSTRAP_SEED=905
def interval(values):
    rng=random.Random(BOOTSTRAP_SEED);means=[mean(rng.choices(values,k=len(values))) for _ in range(2000)];means.sort();return [round(mean(values),4),round(means[50],4),round(means[1949],4)]
def main():
    evaluations=[evaluate(seed) for seed in SEEDS];summary=[]
    for method in [row["method"] for row in evaluations[0][0]]:
        selected=[next(row for row in rows if row["method"]==method) for rows,_,_ in evaluations]
        summary.append({"method":method,**{metric:interval([row[metric] for row in selected]) for metric in ("precision","recall","event_recall","delay")},"false_hours":interval([row["false_hours"] for row in selected])})
    quality={metric:interval([q[metric] for _,q,_ in evaluations]) for metric in ("mae","coverage")};output={"schema":2,"generation_seeds":list(SEEDS),"bootstrap_seed":BOOTSTRAP_SEED,"scenarios":len(SEEDS),"summary":summary,"forecast":quality};Path("results-v2.json").write_text(json.dumps(output,indent=2)+"\n")
    lines=["Method | Precision | Recall | Event recall | False hours | Delay h","---|---:|---:|---:|---:|---:"]
    for row in summary:
        show=lambda name:f'{row[name][0]:.3f} [{row[name][1]:.3f}, {row[name][2]:.3f}]';lines.append(f'{row["method"]} | {show("precision")} | {show("recall")} | {show("event_recall")} | {show("false_hours")} | {show("delay")}')
    Path("results.md").write_text("\n".join(lines)+"\n\nMean and 95% bootstrap interval across 20 held-out synthetic scenarios.\n")
    _,_,example=evaluations[0];points=" ".join(f"{i},{90-example['flow'][t]:.2f}" for i,t in enumerate(range(CALIBRATION,END)));typical=" ".join(f"{i},{90-example['profile'][t%24]:.2f}" for i,t in enumerate(range(CALIBRATION,END)))
    Path("flow.html").write_text(f'''<!doctype html><meta charset="utf-8"><title>AQUORA 2.0</title><style>body{{background:#0c1113;color:#dce6e3;font:16px monospace;margin:4%}}svg{{width:100%;border-bottom:1px solid #52615d}}</style><h1>AQUORA / Synthetic holdout</h1><p>Example seed 100 · green observed · gold expected profile · litres per hour</p><svg viewBox="0 0 672 90" role="img" aria-label="Observed synthetic water use and expected hourly profile"><polyline fill="none" stroke="#83dfce" points="{points}"/><polyline fill="none" stroke="#ffcd72" stroke-width=".6" points="{typical}"/></svg><pre>{chr(10).join(lines)}</pre><p>Intervals summarize 20 scenarios. Open results.md for an accessible table.</p>''')
    print("\n".join(lines));print("Forecast",quality)
if __name__=="__main__":main()
