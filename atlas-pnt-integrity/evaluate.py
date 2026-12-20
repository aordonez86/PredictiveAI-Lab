"""Generate deterministic ATLAS reports from the executable benchmark."""

from __future__ import annotations

import html
import json
from pathlib import Path

from atlas import evaluate


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    rows = []
    for item in report["scenario_results"]:
        monitor = item["monitor"]
        baseline = item["single_gps_baseline"]
        delay = monitor["detection_delay_samples"]
        rows.append(
            f"| {item['scenario']} | {item['fault_samples']} | "
            f"{percentage(monitor['accuracy'])} | {percentage(monitor['review_recall'])} | "
            f"{percentage(monitor['unknown_recall'])} | {percentage(baseline['accuracy'])} | "
            f"{delay if delay is not None else 'N/A'} |"
        )
    summary = report["summary"]
    return "\n".join([
        "# ATLAS synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. This benchmark is not a navigation or safety-of-life validation.",
        "",
        f"Seed `{report['seed']}` · {summary['samples']} samples · {summary['scenarios']} scenarios",
        "",
        "| Scenario | Fault samples | Monitor accuracy | Review recall | Unknown recall | GPS baseline accuracy | Monitor delay |",
        "|---|---:|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "## Aggregate results",
        "",
        f"- Integrity monitor accuracy: {percentage(summary['monitor_accuracy'])}",
        f"- Single-GPS baseline accuracy: {percentage(summary['baseline_accuracy'])}",
        f"- Integrity monitor errors: {summary['monitor_errors']}",
        f"- Single-GPS baseline errors: {summary['baseline_errors']}",
        "",
        "Accuracy includes long nominal periods. The scenario table exposes behavior under each injected condition.",
        "",
        "## Interpretation boundary",
        "",
        *[f"- {item}" for item in report["limitations"]],
        "",
    ])


def render_html(report: dict) -> str:
    summary = report["summary"]
    rows = "".join(
        "<tr>"
        f"<td>{html.escape(item['scenario'])}</td>"
        f"<td>{item['fault_samples']}</td>"
        f"<td>{percentage(item['monitor']['accuracy'])}</td>"
        f"<td>{percentage(item['monitor']['review_recall'])}</td>"
        f"<td>{percentage(item['monitor']['unknown_recall'])}</td>"
        f"<td>{percentage(item['single_gps_baseline']['accuracy'])}</td>"
        "</tr>"
        for item in report["scenario_results"]
    )
    limits = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    monitor_width = 100 * summary["monitor_accuracy"]
    baseline_width = 100 * summary["baseline_accuracy"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>ATLAS · PNT Integrity</title>
  <style>
    :root {{ color-scheme:dark; --bg:#070a0c; --panel:#0d1316; --line:#29343a; --ink:#edf3f0; --muted:#91a19b; --accent:#62d9ff; --base:#77858c; --warn:#e4c66a; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    main {{ width:min(1080px,calc(100% - 32px)); margin:auto; padding:56px 0 72px; }}
    header {{ border-top:1px solid var(--accent); padding-top:18px; margin-bottom:40px; }}
    h1 {{ font-size:clamp(2.4rem,7vw,5rem); letter-spacing:-.07em; margin:0 0 8px; }}
    h2 {{ margin:36px 0 14px; font-size:1rem; letter-spacing:.08em; text-transform:uppercase; }}
    p {{ margin-top:0; }} .muted,.eyebrow {{ color:var(--muted); }} .eyebrow {{ text-transform:uppercase; letter-spacing:.14em; }}
    .notice {{ border-left:2px solid var(--warn); background:#15140d; color:#e7dba9; padding:12px 16px; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); }}
    .metric {{ padding:18px; border-right:1px solid var(--line); }} .metric:last-child {{ border:0; }}
    .metric b {{ display:block; color:var(--accent); font-size:1.55rem; }} .metric span {{ color:var(--muted); font-size:.76rem; }}
    .bars {{ border:1px solid var(--line); padding:20px; }} .bar-row {{ display:grid; grid-template-columns:180px 1fr 64px; gap:12px; align-items:center; margin:12px 0; }}
    .track {{ height:12px; background:#182126; }} .fill {{ height:100%; background:var(--accent); }} .fill.base {{ background:var(--base); }}
    table {{ width:100%; border-collapse:collapse; }} th,td {{ padding:11px 9px; border-bottom:1px solid var(--line); text-align:left; }} th {{ color:var(--muted); font-weight:500; }}
    ul {{ padding-left:20px; }} footer {{ margin-top:48px; border-top:1px solid var(--line); padding-top:14px; color:var(--muted); }}
    @media(max-width:760px) {{ .metrics {{ grid-template-columns:1fr 1fr; }} .metric:nth-child(2) {{ border-right:0; }} .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }} .bar-row {{ grid-template-columns:1fr; }} .table-wrap {{ overflow:auto; }} }}
  </style>
</head>
<body><main>
  <header><div class="eyebrow">Civil infrastructure · PNT integrity</div><h1>ATLAS</h1><p class="muted">Multi-constellation consistency and inertial cross-checking with human review.</p></header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> No live receiver is connected. Outputs are integrity decisions, never navigation commands.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{summary['samples']}</b><span>SAMPLES</span></div>
    <div class="metric"><b>{summary['scenarios']}</b><span>SCENARIOS</span></div>
    <div class="metric"><b>{percentage(summary['monitor_accuracy'])}</b><span>MONITOR ACCURACY</span></div>
    <div class="metric"><b>{summary['monitor_errors']}</b><span>MONITOR ERRORS</span></div>
  </section>
  <h2>Three-state decision accuracy</h2>
  <div class="bars" role="img" aria-label="Integrity monitor accuracy {percentage(summary['monitor_accuracy'])}; single GPS baseline accuracy {percentage(summary['baseline_accuracy'])}">
    <div class="bar-row"><span>Integrity monitor</span><div class="track"><div class="fill" style="width:{monitor_width:.3f}%"></div></div><b>{percentage(summary['monitor_accuracy'])}</b></div>
    <div class="bar-row"><span>Single GPS baseline</span><div class="track"><div class="fill base" style="width:{baseline_width:.3f}%"></div></div><b>{percentage(summary['baseline_accuracy'])}</b></div>
  </div>
  <h2>Scenario audit</h2><p class="muted">Aggregate accuracy includes nominal samples. Review and unknown recall expose the injected fault intervals.</p><div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Fault samples</th><th>Monitor accuracy</th><th>Review recall</th><th>Unknown recall</th><th>GPS baseline</th></tr></thead><tbody>{rows}</tbody></table></div>
  <h2>Interpretation boundary</h2><ul>{limits}</ul>
  <footer>Version {report['version']} · seed {report['seed']} · generated from committed code</footer>
</main></body></html>"""


def main() -> None:
    report = evaluate()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"ATLAS generated {report['summary']['samples']} synthetic samples")


if __name__ == "__main__":
    main()
