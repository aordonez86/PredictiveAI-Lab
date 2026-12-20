"""Generate deterministic PARALLAX reports from the executable benchmark."""

from __future__ import annotations

import html
import json
from pathlib import Path

from parallax import evaluate


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    rows = [
        (
            f"| {item['scenario']} | {item['expected']} | "
            f"{percentage(item['robust_accuracy'])} | "
            f"{percentage(item['baseline_accuracy'])} | "
            f"{item['median_robust_rmse_m']:.3f} |"
        )
        for item in report["scenario_results"]
    ]
    return "\n".join([
        "# PARALLAX synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. These results do not measure deployed-sensor performance.",
        "",
        f"Seed `{report['seed']}` · {report['trials']} independent sessions",
        "",
        "| Scenario | Expected decision | Robust accuracy | Zero-lag accuracy | Robust median RMSE (m) |",
        "|---|---|---:|---:|---:|",
        *rows,
        "",
        "## Aggregate comparison",
        "",
        f"- Robust decision accuracy: {percentage(summary['robust']['accuracy'])}",
        f"- Zero-lag decision accuracy: {percentage(summary['zero_lag_baseline']['accuracy'])}",
        f"- Robust review precision: {percentage(summary['robust']['review_precision'])}",
        f"- Robust review recall: {percentage(summary['robust']['review_recall'])}",
        f"- Robust unknown recall: {percentage(summary['robust']['unknown_recall'])}",
        "",
        "## Median parameter error on identifiable sessions",
        "",
        "| Parameter | Robust estimator | Zero-lag baseline |",
        "|---|---:|---:|",
        f"| Rotation | {summary['robust_median_rotation_error_deg']:.3f}° | {summary['baseline_median_rotation_error_deg']:.3f}° |",
        f"| Translation | {summary['robust_median_translation_error_m']:.3f} m | {summary['baseline_median_translation_error_m']:.3f} m |",
        f"| Time bias | {summary['robust_median_time_error_ms']:.1f} ms | {summary['baseline_median_time_error_ms']:.1f} ms |",
        "",
        "## Interpretation boundary",
        "",
        *[f"- {item}" for item in report["limitations"]],
        "",
    ])


def render_html(report: dict) -> str:
    summary = report["summary"]
    robust = summary["robust"]
    baseline = summary["zero_lag_baseline"]
    rows = "".join(
        "<tr>"
        f"<td>{html.escape(item['scenario'])}</td>"
        f"<td>{html.escape(item['expected'])}</td>"
        f"<td>{percentage(item['robust_accuracy'])}</td>"
        f"<td>{percentage(item['baseline_accuracy'])}</td>"
        f"<td>{item['median_robust_rmse_m']:.3f}</td>"
        "</tr>"
        for item in report["scenario_results"]
    )
    limits = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>PARALLAX · Calibration Assurance</title>
  <style>
    :root {{ color-scheme:dark; --bg:#070a0c; --panel:#0d1316; --line:#29343a; --ink:#edf3f0; --muted:#91a19b; --accent:#71e7bd; --warn:#e4c66a; }}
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
    .compare {{ display:grid; grid-template-columns:1fr 1fr; border:1px solid var(--line); }}
    .model {{ padding:20px; }} .model:first-child {{ border-right:1px solid var(--line); }}
    .stat {{ display:flex; justify-content:space-between; gap:16px; padding:9px 0; border-bottom:1px solid var(--line); }}
    .stat span {{ color:var(--muted); }} table {{ width:100%; border-collapse:collapse; }} th,td {{ padding:11px 9px; border-bottom:1px solid var(--line); text-align:left; }} th {{ color:var(--muted); font-weight:500; }}
    ul {{ padding-left:20px; }} footer {{ margin-top:48px; border-top:1px solid var(--line); padding-top:14px; color:var(--muted); }}
    @media(max-width:760px) {{ .metrics {{ grid-template-columns:1fr 1fr; }} .metric:nth-child(2) {{ border-right:0; }} .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }} .compare {{ grid-template-columns:1fr; }} .model:first-child {{ border-right:0; border-bottom:1px solid var(--line); }} .table-wrap {{ overflow:auto; }} }}
  </style>
</head>
<body><main>
  <header><div class="eyebrow">Civil sensor assurance · calibration audit</div><h1>PARALLAX</h1><p class="muted">Spatial and temporal alignment checks with explicit abstention.</p></header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> Anonymous calibration beacons and injected faults only. No people or live signals are processed.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{report['trials']}</b><span>SESSIONS</span></div>
    <div class="metric"><b>{len(report['scenario_results'])}</b><span>SCENARIOS</span></div>
    <div class="metric"><b>{percentage(robust['accuracy'])}</b><span>ROBUST ACCURACY</span></div>
    <div class="metric"><b>{percentage(robust['unknown_recall'])}</b><span>UNKNOWN RECALL</span></div>
  </section>
  <h2>Estimator audit</h2>
  <div class="compare">
    <section class="model"><h3>ROBUST + TIME SEARCH</h3><div class="stat"><span>Decision accuracy</span><b>{percentage(robust['accuracy'])}</b></div><div class="stat"><span>Review precision</span><b>{percentage(robust['review_precision'])}</b></div><div class="stat"><span>Review recall</span><b>{percentage(robust['review_recall'])}</b></div><div class="stat"><span>Median time error</span><b>{summary['robust_median_time_error_ms']:.1f} ms</b></div></section>
    <section class="model"><h3>ZERO-LAG BASELINE</h3><div class="stat"><span>Decision accuracy</span><b>{percentage(baseline['accuracy'])}</b></div><div class="stat"><span>Review precision</span><b>{percentage(baseline['review_precision'])}</b></div><div class="stat"><span>Review recall</span><b>{percentage(baseline['review_recall'])}</b></div><div class="stat"><span>Median time error</span><b>{summary['baseline_median_time_error_ms']:.1f} ms</b></div></section>
  </div>
  <h2>Scenario audit</h2><div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Expected</th><th>Robust</th><th>Baseline</th><th>RMSE (m)</th></tr></thead><tbody>{rows}</tbody></table></div>
  <h2>Interpretation boundary</h2><ul>{limits}</ul>
  <footer>Version {report['version']} · seed {report['seed']} · generated from committed code</footer>
</main></body></html>"""


def main() -> None:
    report = evaluate()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"PARALLAX generated {report['trials']} synthetic sessions")


if __name__ == "__main__":
    main()
