"""Generate deterministic CUSTOS reports from the executable benchmark."""

from __future__ import annotations

import html
import json
from pathlib import Path

from custos import evaluate


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100 * value:.1f}%"


def render_markdown(report: dict) -> str:
    dataset = report["dataset"]
    environmental = report["test_metrics"]["environmental_model"]
    baseline = report["test_metrics"]["raw_frequency_baseline"]
    rows = [
        (
            f"| {item['asset_id']} | {item['archetype']} | {item['test_windows']} | "
            f"{item['expected_review_windows']} | {item['expected_unknown_windows']} | "
            f"{percentage(item['environmental_model']['accuracy'])} | "
            f"{percentage(item['raw_baseline']['accuracy'])} |"
        )
        for item in report["asset_results"]
    ]
    return "\n".join([
        "# CUSTOS synthetic benchmark",
        "",
        "> Evidence label: **synthetic**. Review scores do not confirm structural damage.",
        "",
        f"Seed `{report['seed']}` · {dataset['windows']} windows · {dataset['assets']} fictional assets",
        "",
        "| Synthetic asset | Archetype | Test windows | Review labels | Unknown labels | Environmental accuracy | Raw baseline accuracy |",
        "|---|---|---:|---:|---:|---:|---:|",
        *rows,
        "",
        "## Held-out test comparison",
        "",
        f"- Environmentally normalized accuracy: {percentage(environmental['accuracy'])}",
        f"- Raw-frequency baseline accuracy: {percentage(baseline['accuracy'])}",
        f"- Environmentally normalized review precision: {percentage(environmental['review_precision'])}",
        f"- Environmentally normalized review recall: {percentage(environmental['review_recall'])}",
        f"- Environmentally normalized false-positive rate: {percentage(environmental['false_positive_rate'])}",
        f"- Sensor-fault unknown recall: {percentage(environmental['unknown_recall'])}",
        "",
        "## Chronological partition",
        "",
        f"- Training: days {dataset['train']['days']} with {dataset['train']['windows']} windows",
        f"- Validation: days {dataset['validation']['days']} with {dataset['validation']['windows']} windows",
        f"- Held-out test: days {dataset['test']['days']} with {dataset['test']['windows']} windows",
        "",
        "## Interpretation boundary",
        "",
        *[f"- {item}" for item in report["limitations"]],
        "",
    ])


def render_html(report: dict) -> str:
    dataset = report["dataset"]
    environmental = report["test_metrics"]["environmental_model"]
    baseline = report["test_metrics"]["raw_frequency_baseline"]
    rows = "".join(
        "<tr>"
        f"<td>{html.escape(item['asset_id'])}</td>"
        f"<td>{html.escape(item['archetype'])}</td>"
        f"<td>{item['expected_review_windows']}</td>"
        f"<td>{item['expected_unknown_windows']}</td>"
        f"<td>{percentage(item['environmental_model']['accuracy'])}</td>"
        f"<td>{percentage(item['raw_baseline']['accuracy'])}</td>"
        "</tr>"
        for item in report["asset_results"]
    )
    limits = "".join(f"<li>{html.escape(item)}</li>" for item in report["limitations"])
    environmental_width = 100 * environmental["accuracy"]
    baseline_width = 100 * baseline["accuracy"]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>CUSTOS · Structural Health Screening</title>
  <style>
    :root {{ color-scheme:dark; --bg:#070a0c; --panel:#0d1316; --line:#29343a; --ink:#edf3f0; --muted:#91a19b; --accent:#f0b36b; --base:#77858c; --warn:#e4c66a; }}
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
    .bars {{ border:1px solid var(--line); padding:20px; }} .bar-row {{ display:grid; grid-template-columns:220px 1fr 64px; gap:12px; align-items:center; margin:12px 0; }}
    .track {{ height:12px; background:#182126; }} .fill {{ height:100%; background:var(--accent); }} .fill.base {{ background:var(--base); }}
    table {{ width:100%; border-collapse:collapse; }} th,td {{ padding:11px 9px; border-bottom:1px solid var(--line); text-align:left; }} th {{ color:var(--muted); font-weight:500; }}
    ul {{ padding-left:20px; }} footer {{ margin-top:48px; border-top:1px solid var(--line); padding-top:14px; color:var(--muted); }}
    @media(max-width:760px) {{ .metrics {{ grid-template-columns:1fr 1fr; }} .metric:nth-child(2) {{ border-right:0; }} .metric:nth-child(-n+2) {{ border-bottom:1px solid var(--line); }} .bar-row {{ grid-template-columns:1fr; }} .table-wrap {{ overflow:auto; }} }}
  </style>
</head>
<body><main>
  <header><div class="eyebrow">Civil infrastructure · condition screening</div><h1>CUSTOS</h1><p class="muted">Environmental normalization, sensor-health abstention and inspection support.</p></header>
  <p class="notice"><strong>SYNTHETIC EVIDENCE.</strong> The four assets and all vibration windows are fictional. Review means inspect the evidence, not close a bridge.</p>
  <section class="metrics" aria-label="Benchmark summary">
    <div class="metric"><b>{dataset['windows']}</b><span>WINDOWS</span></div>
    <div class="metric"><b>{dataset['assets']}</b><span>FICTIONAL ASSETS</span></div>
    <div class="metric"><b>{percentage(environmental['accuracy'])}</b><span>TEST ACCURACY</span></div>
    <div class="metric"><b>{percentage(environmental['unknown_recall'])}</b><span>SENSOR-FAULT RECALL</span></div>
  </section>
  <h2>Held-out three-state accuracy</h2>
  <div class="bars" role="img" aria-label="Environmentally normalized accuracy {percentage(environmental['accuracy'])}; raw frequency baseline accuracy {percentage(baseline['accuracy'])}">
    <div class="bar-row"><span>Environmental model</span><div class="track"><div class="fill" style="width:{environmental_width:.3f}%"></div></div><b>{percentage(environmental['accuracy'])}</b></div>
    <div class="bar-row"><span>Raw-frequency baseline</span><div class="track"><div class="fill base" style="width:{baseline_width:.3f}%"></div></div><b>{percentage(baseline['accuracy'])}</b></div>
  </div>
  <h2>Synthetic asset audit</h2><div class="table-wrap"><table><thead><tr><th>Asset</th><th>Archetype</th><th>Review labels</th><th>Unknown labels</th><th>Environmental</th><th>Raw baseline</th></tr></thead><tbody>{rows}</tbody></table></div>
  <h2>Chronological protocol</h2><p class="muted">Train {dataset['train']['days']} · validation {dataset['validation']['days']} · held-out test {dataset['test']['days']}. Thresholds are fixed before test scoring.</p>
  <h2>Interpretation boundary</h2><ul>{limits}</ul>
  <footer>Version {report['version']} · seed {report['seed']} · generated from committed code</footer>
</main></body></html>"""


def main() -> None:
    report = evaluate()
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(f"CUSTOS generated {report['dataset']['windows']} synthetic windows")


if __name__ == "__main__":
    main()
