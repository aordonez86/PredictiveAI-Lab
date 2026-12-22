"""Reproduce the committed NIMBUS synthetic benchmark."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from nimbus import evaluate, fit_robust_model, generate_partition, tune_threshold


ROOT = Path(__file__).resolve().parent


def rounded(value):
    return round(value, 6) if isinstance(value, float) else value


def render_html(result: dict) -> str:
    metrics = result["test"]["metrics"]
    rows = "".join(f"<tr><th>{escape(name.replace('_', ' ').upper())}</th><td>{value:.3f}</td></tr>"
                   for name, value in metrics.items() if name not in {"tp", "fp", "tn", "fn"})
    class_rows = "".join(f"<tr><th>{escape(name.replace('_', ' '))}</th><td>{value:.3f}</td></tr>"
                         for name, value in result["test"]["per_class_recall"].items())
    bars = "".join(
        f'<rect x="110" y="{20 + i * 34}" width="{260 * value:.1f}" height="18"><title>{escape(name)} {value:.3f}</title></rect>'
        f'<text x="4" y="{34 + i * 34}">{escape(name[:17])}</text>'
        for i, (name, value) in enumerate(result["test"]["per_class_recall"].items())
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NIMBUS Radar Integrity</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#0b1012;color:#e4ebed}}body{{margin:0}}main{{max-width:940px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #425158;padding:18px 0}}h1{{letter-spacing:.08em}}.tag{{color:#80d4b5}}.warning{{border-left:2px solid #e5bd68;padding:12px;background:#15140f}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:8px;border-bottom:1px solid #2c383d}}svg{{max-width:100%;height:auto}}rect{{fill:#80d4b5}}text{{fill:#e4ebed;font-size:11px}}</style></head><body><main>
<header><p class="tag">CIVIL WEATHER-RADAR DATA QUALITY</p><h1>NIMBUS</h1><p>Human-review support for radar integrity. Synthetic committed benchmark.</p></header>
<p class="warning">This prototype screens data quality. It does not infer an emergency or issue a public warning.</p>
<section><h2>Held-out evaluation</h2><table>{rows}</table></section>
<section><h2>Recall by injected degradation</h2><svg role="img" aria-label="Recall by synthetic degradation" viewBox="0 0 390 230">{bars}</svg><table>{class_rows}</table></section>
<section><h2>Evidence</h2><p>Train, calibration and test partitions use separate seeds and chronological index ranges. Test weather variability is shifted. All anomaly labels are synthetic.</p><p>Threshold {result['threshold']:.4f} · {result['counts']['train']} clean train · {result['counts']['calibration']} calibration · {result['counts']['test']} test volumes.</p></section>
</main></body></html>"""


def main() -> dict:
    train = generate_partition(0, 180, 6101, 0.0)
    calibration = generate_partition(10_000, 240, 6102, 0.55)
    test = generate_partition(20_000, 360, 6103, 0.55, shift=0.8, severity_range=(0.2, 1.0))
    model = fit_robust_model(train)
    threshold = tune_threshold(model, calibration, max_fpr=0.08)
    result = {
        "project": "NIMBUS Radar Integrity",
        "evidence": "seeded synthetic weather-radar volumes",
        "seeds": {"train": 6101, "calibration": 6102, "test": 6103},
        "counts": {"train": len(train), "calibration": len(calibration), "test": len(test)},
        "threshold": threshold,
        "feature_names": list(model.feature_names),
        "calibration": evaluate(model, threshold, calibration),
        "test": evaluate(model, threshold, test),
        "limitations": [
            "Synthetic degradations are controlled tests and do not establish field performance.",
            "The detector screens data integrity and does not classify meteorological hazards.",
            "IDEAM raw volumes require a separately validated decoder and prospective evaluation.",
        ],
    }
    result["calibration"].pop("scores")
    result["test"].pop("scores")
    result = json.loads(json.dumps(result, default=rounded))
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    metrics = result["test"]["metrics"]
    report = "# NIMBUS evaluation\n\n" + "\n".join(f"- {key}: {value:.6f}" for key, value in metrics.items())
    report += "\n\nAll anomalies in this benchmark are seeded synthetic degradations.\n"
    (ROOT / "results.md").write_text(report, encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()

