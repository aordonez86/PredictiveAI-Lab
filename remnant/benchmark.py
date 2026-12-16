import argparse, hashlib, json, random, subprocess
from pathlib import Path
STRATEGIES=("input","height","area","span","local")
def generate(seed,cases=30):
    rng=random.Random(seed);result=[]
    for _ in range(cases):
        width,pieces=rng.randint(10,18),[]
        for _ in range(rng.randint(6,14)):
            h,w=rng.randint(2,6),rng.randint(2,7);mask=[]
            for _ in range(h):
                cells=["#" if rng.random()>.23 else "." for _ in range(w)];cells[rng.randrange(w)]="#";mask.append("".join(cells))
            pieces.append((rng.randrange(2),mask))
        result.append((width,pieces))
    return result
def serialize(instance):
    width,pieces=instance;rows=[f"{width} {len(pieces)}"]
    for reversible,mask in pieces:rows.extend([f"{len(mask)} {reversible}",*mask])
    return "\n".join(rows)+"\n"
def run(executable,instance,strategy):
    proc=subprocess.run([executable,strategy],input=serialize(instance),text=True,capture_output=True,check=True)
    meta=dict(item.split("=") for item in proc.stderr.strip().split())
    return {key:int(value) for key,value in meta.items()}|{"grid":proc.stdout.splitlines()}
def verify(instance,result):
    width,pieces=instance;grid=result["grid"];assert grid and all(len(row)==width for row in grid)
    labels="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789";assert set("".join(grid))<=set(labels[:len(pieces)])|{"."}
    for label,(reversible,mask) in zip(labels,pieces):
        points=[(x,y) for y,row in enumerate(grid) for x,cell in enumerate(row) if cell==label]
        assert len(points)==sum(row.count("#") for row in mask)
        left,right=min(x for x,_ in points),max(x for x,_ in points);top,bottom=min(y for _,y in points),max(y for _,y in points)
        recovered=["".join("#" if grid[y][x]==label else "." for x in range(left,right+1)) for y in range(top,bottom+1)]
        def trim(shape):
            used=[column for column in range(len(shape[0])) if any(row[column]=="#" for row in shape)]
            return [row[min(used):max(used)+1] for row in shape]
        allowed=[trim(mask)]+([trim([row[::-1] for row in mask[::-1]])] if reversible else []);assert recovered in allowed
def main():
    parser=argparse.ArgumentParser();parser.add_argument("--executable",default="./pack");parser.add_argument("--seed",type=int,default=86);args=parser.parse_args()
    cases,rows=generate(args.seed),[]
    for number,instance in enumerate(cases):
        for strategy in STRATEGIES:
            result=run(args.executable,instance,strategy);verify(instance,result)
            rows.append({"case":number,"strategy":strategy,**{k:result[k] for k in ("rows","area","lower_bound")}})
    digest=hashlib.sha256("".join(serialize(x) for x in cases).encode()).hexdigest();summary={}
    for strategy in STRATEGIES:
        values=[x for x in rows if x["strategy"]==strategy]
        summary[strategy]={"mean_rows":round(sum(x["rows"] for x in values)/len(values),3),"mean_gap":round(sum(x["rows"]-x["lower_bound"] for x in values)/len(values),3),"wins":sum(x["rows"]==min(y["rows"] for y in rows if y["case"]==x["case"]) for x in values)}
    output={"schema":1,"seed":args.seed,"cases":len(cases),"fixture_sha256":digest,"summary":summary,"rows":rows};Path("results-v2.json").write_text(json.dumps(output,indent=2)+"\n");print(json.dumps(summary,indent=2))
if __name__=="__main__":main()
