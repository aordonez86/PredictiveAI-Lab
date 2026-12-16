import html,json,subprocess
from pathlib import Path
from benchmark import STRATEGIES
results=json.loads(Path("results-v2.json").read_text());sample=Path("sample.txt").read_text();panels=[]
for strategy in STRATEGIES:
    grid=subprocess.check_output(["./pack",strategy],input=sample,text=True,stderr=subprocess.DEVNULL);panels.append(f"<section><h2>{html.escape(strategy)}</h2><pre>{html.escape(grid)}</pre></section>")
rows="".join(f'<tr><td>{name}</td><td>{data["mean_rows"]:.3f}</td><td>{data["mean_gap"]:.3f}</td><td>{data["wins"]}/30</td></tr>' for name,data in results["summary"].items())
Path("marker.html").write_text(f'''<!doctype html><meta charset="utf-8"><title>REMNANT 2.0</title><style>body{{background:#0b1012;color:#e2eae7;font:16px monospace;margin:4%}}table{{border-collapse:collapse}}td,th{{padding:.6rem;border-bottom:1px solid #344}}main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(17rem,1fr));gap:1rem}}section{{border-top:1px solid #566;padding:.4rem}}pre{{color:#8ce2c7}}</style><h1>REMNANT / Discrete marker benchmark</h1><p>30 original synthetic cases · seed 86 · lower bound equals ceil(occupied area / width)</p><table><tr><th>Policy</th><th>Mean rows</th><th>Mean gap</th><th>Best ties</th></tr>{rows}</table><main>{''.join(panels)}</main><p>Sample views use the six-piece fixture. Benchmark claims come from results-v2.json.</p>''')
