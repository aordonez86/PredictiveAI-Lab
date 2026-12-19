"""Generate the committed IGNIS benchmark and static decision-support report."""

from __future__ import annotations

import html
import json
from pathlib import Path

from ignis import evaluate


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    dataset = report["dataset"]
    model = report["test_metrics"]["temporal_model"]
    baseline = report["test_metrics"]["confidence_proximity_baseline"]
    coefficients = [
        f"| {item['feature']} | {item['standardized_coefficient']:.6f} |"
        for item in report["model"]["coefficients"]
    ]
    return "\n".join([
        "# IGNIS synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. Active-fire observations are screening evidence, not confirmed wildfires.",
        "",
        f"Seed `{report['seed']}` · {dataset['observations']} observations · {dataset['positive_review_labels']} review labels",
        "",
        "## Chronological split",
        "",
        "| Partition | Days | Rows | Use |",
        "|---|---:|---:|---|",
        f"| Train | {dataset['train']['days']} | {dataset['train']['rows']} | Fit scaler and model |",
        f"| Validation | {dataset['validation']['days']} | {dataset['validation']['rows']} | Select threshold |",
        f"| Test | {dataset['test']['days']} | {dataset['test']['rows']} | Final comparison |",
        "",
        "## Held-out test results",
        "",
        "| Method | Precision | Recall | F1 | False-positive rate | Brier score |",
        "|---|---:|---:|---:|---:|---:|",
        f"| Temporal model | {percentage(model['precision'])} | {percentage(model['recall'])} | {percentage(model['f1'])} | {percentage(model['false_positive_rate'])} | {model['brier_score']:.6f} |",
        f"| Confidence + proximity rule | {percentage(baseline['precision'])} | {percentage(baseline['recall'])} | {percentage(baseline['f1'])} | {percentage(baseline['false_positive_rate'])} | {baseline['brier_score']:.6f} |",
        "",
        f"The decision threshold `{report['model']['threshold_selected_on_validation']:.2f}` was selected on validation data before test scoring.",
        "",
        "## Standardized coefficients",
        "",
        "Coefficients describe this synthetic fit. They are associations within the fixture and are not causal effects.",
        "",
        "| Feature | Coefficient |",
        "|---|---:|",
        *coefficients,
        "",
        "## Interpretation boundary",
        "",
        *[f"- {item}" for item in report["limitations"]],
        "",
    ])


def render_html(report: dict) -> str:
    dataset = report["dataset"]
    model = report["test_metrics"]["temporal_model"]
    baseline = report["test_metrics"]["confidence_proximity_baseline"]
    coefficients = "".join(
        f"<tr><td>{html.escape(item['feature'])}</td><td>{item['standardized_coefficient']:.3f}</td></tr>"
        for item in report["model"]["coefficients"]
    )
    limitations = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width,initial-scale=1">
  <title>IGNIS · Fire Review Monitor</title>
  <style>
    :root {{
      color-scheme:dark;
      --bg:#080b0d; --line:#2b353a; --ink:#edf1ee; --muted:#96a39e;
      --accent:#fb923c; --warn:#facc15;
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
    .notice {{ border-left:2px solid var(--warn); padding:12px 16px; color:#e7d99b; background:#15150d; }}
    .metrics {{ display:grid; grid-template-columns:repeat(4,1fr); border:1px solid var(--line); }}
    .metric {{ padding:18px; border-right:1px solid var(--line); }}
    .metric:last-child {{ border:0; }}
    .metric b {{ display:block; color:var(--accent); font-size:1.55rem; }}
    .metric span {{ color:var(--muted); font-size:.76rem; }}
    .comparison {{ display:grid; grid-template-columns:1fr 1fr; border:1px solid var(--line); }}
    .method {{ padding:22px; }}
    .method:first-child {{ border-right:1px solid var(--line); }}
    .method h3 {{ margin:0 0 18px; font-size:.9rem; }}
    .stat {{ display:flex; justify-content:space-between; border-top:1px solid var(--line); padding:8px 0; }}
    .stat span {{ color:var(--muted); }}
    table {{ width:100%; border-collapse:collapse; }}
    th,td {{ padding:12px 10px; text-align:left; border-bottom:1px solid var(--line); }}
    th {{ color:var(--muted); font-weight:500; }}
    ul {{ padding-left:20px; }}
    footer {{ margin-top:48px; border-top:1px solid var(--line); padding-top:14px; color:var(--muted); }}
    @media(max-width:760px) {{
      .metrics {{ grid-template-columns:1fr 1fr; }}
      .metric:nth-child(2) {{ border-right:0; }}
      .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }}
      .comparison {{ grid-template-columns:1fr; }}
      .method:first-child {{ border-right:0; border-bottom:1px solid var(--line); }}
    }}
  </style>
</head>
<body>
<main>
  <header>
    <div class="eyebrow">Civil resilience · active-fire screening</div>
    <h1>IGNIS</h1>
    <p class="muted">Temporal prioritization with provenance, chronological validation and human review.</p>
  </header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> These observations and sites are fictional. A thermal anomaly does not by itself confirm a wildfire.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{dataset['observations']}</b><span>OBSERVATIONS</span></div>
    <div class="metric"><b>{dataset['positive_review_labels']}</b><span>REVIEW LABELS</span></div>
    <div class="metric"><b>{percentage(model['f1'])}</b><span>HELD-OUT F1</span></div>
    <div class="metric"><b>{model['fp']}</b><span>FALSE POSITIVES</span></div>
  </section>
  <h2>Held-out comparison</h2>
  <div class="comparison">
    <section class="method"><h3>TEMPORAL MODEL</h3><div class="stat"><span>Precision</span><b>{percentage(model['precision'])}</b></div><div class="stat"><span>Recall</span><b>{percentage(model['recall'])}</b></div><div class="stat"><span>False positives</span><b>{model['fp']}</b></div><div class="stat"><span>Brier score</span><b>{model['brier_score']:.3f}</b></div></section>
    <section class="method"><h3>CONFIDENCE + PROXIMITY</h3><div class="stat"><span>Precision</span><b>{percentage(baseline['precision'])}</b></div><div class="stat"><span>Recall</span><b>{percentage(baseline['recall'])}</b></div><div class="stat"><span>False positives</span><b>{baseline['fp']}</b></div><div class="stat"><span>Brier score</span><b>{baseline['brier_score']:.3f}</b></div></section>
  </div>
  <h2>Chronological protocol</h2>
  <table><thead><tr><th>Partition</th><th>Days</th><th>Rows</th><th>Purpose</th></tr></thead><tbody>
    <tr><td>Train</td><td>{dataset['train']['days']}</td><td>{dataset['train']['rows']}</td><td>Fit</td></tr>
    <tr><td>Validation</td><td>{dataset['validation']['days']}</td><td>{dataset['validation']['rows']}</td><td>Threshold</td></tr>
    <tr><td>Test</td><td>{dataset['test']['days']}</td><td>{dataset['test']['rows']}</td><td>Final comparison</td></tr>
  </tbody></table>
  <h2>Model audit</h2>
  <p class="muted">Standardized coefficients describe this synthetic fixture. They are not causal effects.</p>
  <table><thead><tr><th>Feature</th><th>Coefficient</th></tr></thead><tbody>{coefficients}</tbody></table>
  <h2>Interpretation boundary</h2>
  <ul>{limitations}</ul>
  <footer>Version {report['version']} · seed {report['seed']} · threshold {report['model']['threshold_selected_on_validation']:.2f} selected before test scoring</footer>
</main>
</body>
</html>"""


def main() -> None:
    report = evaluate()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"IGNIS generated {report['dataset']['observations']} synthetic observations")


if __name__ == "__main__":
    main()
