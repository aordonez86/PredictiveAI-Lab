import json,random,subprocess
from pathlib import Path
from benchmark import run,serialize,verify

def small_cases(seed=4,cases=12):
    rng=random.Random(seed);result=[]
    for _ in range(cases):
        width=rng.randint(7,10);pieces=[]
        for _ in range(rng.randint(4,6)):
            h,w=rng.randint(2,4),rng.randint(2,min(4,width));mask=[["#"]*w for _ in range(h)]
            if h>2 and w>2 and rng.random()<.65:mask[rng.randrange(1,h-1)][rng.randrange(1,w-1)]="."
            pieces.append((rng.randrange(2),["".join(row) for row in mask]))
        result.append((width,pieces))
    return result

def exact(instance):
    proc=subprocess.run(["./exact"],input=serialize(instance),text=True,capture_output=True,check=True);meta=dict(item.split("=") for item in proc.stderr.strip().split());return {key:int(value) for key,value in meta.items()}|{"grid":proc.stdout.splitlines()}

def main():
    rows=[]
    for case,instance in enumerate(small_cases()):
        certified=exact(instance);verify(instance,certified);heuristic=run("./pack",instance,"local");verify(instance,heuristic)
        assert certified["rows"]<=heuristic["rows"]
        rows.append({"case":case,"exact_rows":certified["rows"],"local_rows":heuristic["rows"],"heuristic_gap":heuristic["rows"]-certified["rows"],"nodes":certified["nodes"]})
    output={"schema":1,"seed":4,"cases":len(rows),"certification":"exact discrete placement for the declared grid model","rows":rows,"summary":{"exact_matches":sum(r["heuristic_gap"]==0 for r in rows),"mean_gap":round(sum(r["heuristic_gap"] for r in rows)/len(rows),3),"max_gap":max(r["heuristic_gap"] for r in rows),"total_nodes":sum(r["nodes"] for r in rows)}}
    Path("exact-results.json").write_text(json.dumps(output,indent=2)+"\n");print(json.dumps(output["summary"],indent=2))
if __name__=="__main__":main()
