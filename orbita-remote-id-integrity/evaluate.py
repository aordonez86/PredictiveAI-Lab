"""Generate the committed ORBITA benchmark and static privacy audit."""

from __future__ import annotations

import html
import json
from pathlib import Path

from orbita import evaluate_dataset, generate_dataset


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    rows = []
    for item in report["scenario_results"]:
        rows.append(
            f"| {item['scenario']} | {item['frames']} | {item['fault_frames']} | "
            f"{item['review_frames']} | {item['unknown_frames']} | "
            f"{percentage(item['integrity_metrics']['recall'])} |"
        )
    return "\n".join([
        "# ORBITA synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. This minimized research envelope is not a regulatory conformance test.",
        "",
        f"{summary['frames']} frames · {summary['sessions']} ephemeral sessions",
        "",
        "| Scenario | Frames | Injected faults | Review | Unknown | Integrity recall |",
        "|---|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "## Aggregate results",
        "",
        f"- Integrity monitor recall: {percentage(summary['monitor']['recall'])}",
        f"- Schema-only baseline recall: {percentage(summary['schema_baseline']['recall'])}",
        f"- Integrity monitor false-positive rate: {percentage(summary['monitor']['false_positive_rate'])}",
        f"- Low-signal unknown-state rate: {percentage(summary['low_signal_unknown_rate'])}",
        f"- Retained sessions after final frame: {summary['retained_sessions_at_end']}",
        "",
        "## Privacy contract",
        "",
        f"- Retention: {report['privacy_contract']['retention']}",
        f"- In-memory TTL: {report['privacy_contract']['ttl_seconds']:.0f} seconds",
        f"- Persistent trajectory: {str(report['privacy_contract']['persistent_trajectory']).lower()}",
        f"- Control-station location collected: {str(report['privacy_contract']['control_station_location_collected']).lower()}",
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
        f"<td>{html.escape(item['scenario'])}</td><td>{item['frames']}</td>"
        f"<td>{item['fault_frames']}</td><td>{item['review_frames']}</td>"
        f"<td>{item['unknown_frames']}</td><td>{percentage(item['integrity_metrics']['recall'])}</td>"
        "</tr>"
        for item in report["scenario_results"]
    )
    limitations = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    monitor_width = 100 * summary["monitor"]["recall"]
    baseline_width = 100 * summary["schema_baseline"]["recall"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>ORBITA · Message Integrity</title>
  <style>
    :root {{
      color-scheme: dark;
      --bg:#080b0d; --line:#29343a; --ink:#edf2ef; --muted:#92a19b;
      --accent:#67e8f9; --warn:#facc15; --base:#77838a;
    }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:var(--bg); color:var(--ink); font:15px/1.55 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace; }}
    main {{ width:min(1100px,calc(100% - 32px)); margin:auto; padding:56px 0 72px; }}
    header {{ border-top:1px solid var(--accent); padding-top:18px; margin-bottom:42px; }}
    h1 {{ font-size:clamp(2rem,6vw,4.8rem); letter-spacing:-.07em; margin:0 0 8px; }}
    h2 {{ font-size:1rem; letter-spacing:.08em; text-transform:uppercase; margin:36px 0 14px; }}
    p {{ margin-top:0; }}
    .eyebrow {{ letter-spacing:.14em; text-transform:uppercase; }}
    .eyebrow,.muted {{ color:var(--muted); }}
    .notice {{ border-left:2px solid var(--warn); padding:12px 16px; color:#e8dda0; background:#15150d; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); }}
    .metric {{ padding:18px; border-right:1px solid var(--line); }}
    .metric:last-child {{ border:0; }}
    .metric b {{ display:block; color:var(--accent); font-size:1.55rem; }}
    .metric span {{ color:var(--muted); font-size:.76rem; }}
    .bars,.contract {{ border:1px solid var(--line); padding:20px; }}
    .bar {{ display:grid; grid-template-columns:150px 1fr 64px; gap:12px; align-items:center; margin:12px 0; }}
    .track {{ height:12px; background:#182126; }}
    .fill {{ height:100%; background:var(--accent); }}
    .fill.base {{ background:var(--base); }}
    .contract {{ display:grid; grid-template-columns:repeat(2,1fr); gap:16px; }}
    .contract div {{ border-left:1px solid var(--line); padding-left:12px; }}
    .contract b {{ display:block; color:var(--accent); }}
    table {{ width:100%; border-collapse:collapse; }}
    th,td {{ padding:12px 10px; text-align:left; border-bottom:1px solid var(--line); }}
    th {{ color:var(--muted); font-weight:500; }}
    ul {{ padding-left:20px; }}
    footer {{ margin-top:48px; border-top:1px solid var(--line); padding-top:14px; color:var(--muted); }}
    @media(max-width:760px) {{
      .metrics,.contract {{ grid-template-columns:1fr 1fr; }}
      .metric:nth-child(2) {{ border-right:0; }}
      .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }}
      .bar {{ grid-template-columns:1fr; }}
      .table-wrap {{ overflow:auto; }}
    }}
  </style>
</head>
<body>
<main>
  <header>
    <div class="eyebrow">Civil airspace awareness · privacy bounded</div>
    <h1>ORBITA</h1>
    <p class="muted">Integrity decisions for minimized, synthetic Remote ID-like messages.</p>
  </header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> No radio receiver, live aircraft data, operator location or persistent trajectory is used.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{summary['frames']}</b><span>FRAMES</span></div>
    <div class="metric"><b>{summary['sessions']}</b><span>EPHEMERAL SESSIONS</span></div>
    <div class="metric"><b>{percentage(summary['monitor']['recall'])}</b><span>INTEGRITY RECALL</span></div>
    <div class="metric"><b>{percentage(summary['low_signal_unknown_rate'])}</b><span>LOW-SIGNAL UNKNOWN</span></div>
  </section>
  <h2>Detection comparison</h2>
  <div class="bars" role="img" aria-label="Integrity and schema-baseline recall comparison">
    <div class="bar"><span>Integrity checks</span><div class="track"><div class="fill" style="width:{monitor_width:.3f}%"></div></div><b>{percentage(summary['monitor']['recall'])}</b></div>
    <div class="bar"><span>Schema only</span><div class="track"><div class="fill base" style="width:{baseline_width:.3f}%"></div></div><b>{percentage(summary['schema_baseline']['recall'])}</b></div>
  </div>
  <h2>Privacy contract</h2>
  <div class="contract">
    <div><b>{report['privacy_contract']['ttl_seconds']:.0f} s</b><span>IN-MEMORY TTL</span></div>
    <div><b>{summary['retained_sessions_at_end']}</b><span>SESSIONS RETAINED AT END</span></div>
    <div><b>NO</b><span>PERSISTENT TRAJECTORY</span></div>
    <div><b>NO</b><span>CONTROL-STATION LOCATION</span></div>
  </div>
  <h2>Scenario audit</h2>
  <div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Frames</th><th>Faults</th><th>Review</th><th>Unknown</th><th>Recall</th></tr></thead><tbody>{rows}</tbody></table></div>
  <h2>Interpretation boundary</h2>
  <ul>{limitations}</ul>
  <footer>Version {report['version']} · deterministic synthetic fixture · generated from committed code</footer>
</main>
</body>
</html>"""


def main() -> None:
    report = evaluate_dataset(generate_dataset())
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"ORBITA generated {report['summary']['frames']} synthetic frames")


if __name__ == "__main__":
    main()
