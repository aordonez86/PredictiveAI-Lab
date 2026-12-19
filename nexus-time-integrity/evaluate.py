"""Generate the committed NEXUS benchmark and a static, accessible report."""

from __future__ import annotations

import html
import json
from pathlib import Path

from nexus import build_report


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    rows = []
    for item in report["scenario_results"]:
        robust = item["robust"]
        baseline = item["fixed_offset_baseline"]
        delay = robust["detection_delay_samples"]
        rows.append(
            f"| {item['scenario']} | {item['fault_samples']} | "
            f"{percentage(robust['recall'])} | {percentage(baseline['recall'])} | "
            f"{delay if delay is not None else 'N/A'} |"
        )
    return "\n".join([
        "# NEXUS synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. These results do not measure field performance.",
        "",
        f"Seed `{report['seed']}` · {summary['samples']} observations · {summary['scenarios']} scenarios",
        "",
        "| Scenario | Fault observations | Robust recall | Baseline recall | Robust delay |",
        "|---|---:|---:|---:|---:|",
        *rows,
        "",
        "## Aggregate results",
        "",
        f"- Robust recall: {percentage(summary['robust_recall'])}",
        f"- Fixed-offset recall: {percentage(summary['baseline_recall'])}",
        f"- Robust false-positive rate: {percentage(summary['robust_false_positive_rate'])}",
        f"- Fixed-offset false-positive rate: {percentage(summary['baseline_false_positive_rate'])}",
        "",
        "## Interpretation boundary",
        "",
        *[f"- {item}" for item in report["limitations"]],
        "",
    ])


def render_html(report: dict) -> str:
    summary = report["summary"]
    scenario_rows = "".join(
        "<tr>"
        f"<td>{html.escape(item['scenario'])}</td>"
        f"<td>{item['fault_samples']}</td>"
        f"<td>{percentage(item['robust']['recall'])}</td>"
        f"<td>{percentage(item['fixed_offset_baseline']['recall'])}</td>"
        f"<td>{item['robust']['detection_delay_samples'] if item['robust']['detection_delay_samples'] is not None else '—'}</td>"
        "</tr>"
        for item in report["scenario_results"]
    )
    limitation_items = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    robust_width = 100 * summary["robust_recall"]
    baseline_width = 100 * summary["baseline_recall"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>NEXUS · Time Integrity</title>
  <style>
    :root {{ color-scheme: dark; --bg:#080b0d; --panel:#10161a; --line:#2a353b; --ink:#e9f0ed; --muted:#91a09a; --accent:#6ee7b7; --base:#7f8c8d; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    main {{ width:min(1080px,calc(100% - 32px)); margin:0 auto; padding:56px 0 72px; }}
    header {{ border-top:1px solid var(--accent); padding-top:18px; margin-bottom:42px; }}
    h1,h2,p {{ margin-top:0; }} h1 {{ font-size:clamp(2rem,6vw,4.8rem); letter-spacing:-.07em; margin-bottom:8px; }}
    h2 {{ font-size:1rem; letter-spacing:.08em; text-transform:uppercase; margin:36px 0 14px; }}
    .eyebrow,.muted {{ color:var(--muted); }} .eyebrow {{ letter-spacing:.14em; text-transform:uppercase; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); }}
    .metric {{ padding:18px; border-right:1px solid var(--line); }} .metric:last-child {{ border:0; }}
    .metric b {{ display:block; font-size:1.65rem; color:var(--accent); }} .metric span {{ color:var(--muted); font-size:.78rem; }}
    .bars {{ border:1px solid var(--line); padding:20px; }} .bar-row {{ display:grid; grid-template-columns:150px 1fr 64px; gap:12px; align-items:center; margin:12px 0; }}
    .track {{ height:12px; background:#182126; }} .fill {{ height:100%; background:var(--accent); }} .fill.base {{ background:var(--base); }}
    table {{ width:100%; border-collapse:collapse; }} th,td {{ padding:12px 10px; text-align:left; border-bottom:1px solid var(--line); }} th {{ color:var(--muted); font-weight:500; }}
    .notice {{ border-left:2px solid #eab308; padding:12px 16px; color:#e5d99a; background:#15150d; }}
    ul {{ padding-left:20px; }} footer {{ margin-top:48px; padding-top:14px; border-top:1px solid var(--line); color:var(--muted); }}
    @media(max-width:760px) {{ .metrics {{ grid-template-columns:1fr 1fr; }} .metric:nth-child(2) {{ border-right:0; }} .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }} .bar-row {{ grid-template-columns:1fr; }} .table-wrap {{ overflow:auto; }} }}
  </style>
</head>
<body><main>
  <header><div class="eyebrow">Civil sensor resilience · synthetic benchmark</div><h1>NEXUS</h1><p class="muted">Robust clock-integrity monitoring with transparent evidence boundaries.</p></header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> The benchmark does not establish performance on deployed sensors.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{summary['samples']}</b><span>OBSERVATIONS</span></div>
    <div class="metric"><b>{summary['scenarios']}</b><span>SCENARIOS</span></div>
    <div class="metric"><b>{percentage(summary['robust_recall'])}</b><span>ROBUST RECALL</span></div>
    <div class="metric"><b>{percentage(summary['robust_false_positive_rate'])}</b><span>ROBUST FALSE-POSITIVE RATE</span></div>
  </section>
  <h2>Aggregate detection recall</h2>
  <div class="bars" role="img" aria-label="Robust monitor recall {percentage(summary['robust_recall'])}; fixed-offset baseline recall {percentage(summary['baseline_recall'])}">
    <div class="bar-row"><span>Robust monitor</span><div class="track"><div class="fill" style="width:{robust_width:.3f}%"></div></div><b>{percentage(summary['robust_recall'])}</b></div>
    <div class="bar-row"><span>Fixed offset</span><div class="track"><div class="fill base" style="width:{baseline_width:.3f}%"></div></div><b>{percentage(summary['baseline_recall'])}</b></div>
  </div>
  <h2>Scenario audit</h2><div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Fault observations</th><th>Robust recall</th><th>Baseline recall</th><th>Delay</th></tr></thead><tbody>{scenario_rows}</tbody></table></div>
  <h2>Interpretation boundary</h2><ul>{limitation_items}</ul>
  <footer>Version {report['version']} · seed {report['seed']} · generated from committed code</footer>
</main></body></html>"""


def main() -> None:
    report = build_report()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"NEXUS generated {report['summary']['samples']} synthetic observations")


if __name__ == "__main__":
    main()
