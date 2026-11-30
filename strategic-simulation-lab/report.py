"""Recompute a downloaded decision log and generate a local Markdown/CSV report."""
import argparse,json,csv
from pathlib import Path
from engine import load_config,Day,run,ROOT
from dataclasses import asdict

def replay(log):
    data=json.loads(log.read_text())
    c=load_config()
    expected=json.loads((ROOT/"results.json").read_text())["demo_scenarios"][data["scenario"]]
    if data["events"]!=expected or data["synthetic"] is not True or data["config"]!=json.loads(json.dumps(asdict(c))):
        raise ValueError("Unknown scenario")
    rows=data["records"]
    if len(rows)!=c.horizon:
        raise ValueError("Complete the exercise before generating an after-action report")
    events=[Day(**e) for e in expected]
    result=run(c,events,lambda c,s,e,t:rows[t]["action"])
    for i,(original,computed) in enumerate(zip(rows,result["records"])):
        if any(original[k]!=v for k,v in computed.items()) or not original["reason"].strip():
            raise ValueError(f"Decision log mismatch on day {i+1}")
    return result,rows

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("log",type=Path)
    parser.add_argument("--out",type=Path,default=Path("after-action"))
    args=parser.parse_args()
    result,rows=replay(args.log)
    args.out.mkdir(parents=True,exist_ok=True)
    with (args.out/"decisions.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader()
        for row in rows:
            reason=row["reason"]
            if reason.lstrip().startswith(("=", "+", "-", "@")):
                reason="'"+reason
            w.writerow({**row,"reason":reason})
    recovery=result["recovery_day"] or "Not observed"
    (args.out/"report.md").write_text(f"""# After-action report — synthetic exercise

- On-time service: {result['service']:.1%}
- Total modeled cost: COP {result['cost']:,}
- Incremental purchase spend: COP {result['spent']:,}
- Outstanding demand: {result['end_backlog']}
- Recovery day: {recovery}

## Evaluator observations

Record evidence, assumptions and differences between expected and observed decisions.

| Finding | Corrective action | Owner role | Deadline | Evidence of closure |
|---|---|---|---|---|
| Pending review | | | | |

The metrics refer only to the fictional scenario. Human evaluation and sign-off remain pending.
""")
if __name__=="__main__":main()
