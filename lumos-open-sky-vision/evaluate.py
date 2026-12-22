"""Reproduce the LUMOS synthetic open-sky benchmark."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from lumos import evaluate, fit_model, generate_partition, tune_open_set


ROOT = Path(__file__).resolve().parent


def _rounded(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: _rounded(item) for key, item in value.items()}
    return value


def render_html(result: dict) -> str:
    metrics = result["test"]["metrics"]
    rows = "".join(f"<tr><th>{escape(key.replace('_', ' ').upper())}</th><td>{value:.3f}</td></tr>"
                   for key, value in metrics.items())
    class_rows = "".join(
        f"<tr><th>{label.upper()}</th><td>{values['precision']:.3f}</td><td>{values['recall']:.3f}</td><td>{values['f1']:.3f}</td></tr>"
        for label, values in result["test"]["per_class"].items()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LUMOS Open-Sky Vision</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#080d10;color:#e8eef0}}body{{margin:0}}main{{max-width:920px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #34444c;padding:20px 0}}h1{{letter-spacing:.12em}}.tag{{color:#82d4c1}}.notice{{border-left:2px solid #e5bd68;background:#14130e;padding:12px}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #27343a}}.status{{display:inline-block;border:1px solid #557078;padding:4px 8px;color:#b8d9df}}</style></head><body><main>
<header><p class="tag">ANONYMOUS CIVIL AIRSPACE REVIEW</p><h1>LUMOS</h1><p>Single-frame open-set classification with explicit unknown handling.</p></header>
<p class="notice">SYNTHETIC EVIDENCE. Outputs are review signals and do not confirm an aircraft type or authorize a response.</p>
<section><span class="status">NO TRACKING</span> <span class="status">NO GEOLOCATION</span> <span class="status">FRAME DISCARDED</span><h2>Held-out evaluation</h2><table>{rows}</table></section>
<section><h2>Class performance</h2><table><thead><tr><th>Class</th><th>Precision</th><th>Recall</th><th>F1</th></tr></thead><tbody>{class_rows}</tbody></table></section>
<section><h2>Evidence boundary</h2><p>{result['counts']['train']} train, {result['counts']['calibration']} calibration and {result['counts']['test']} test candidates use disjoint synthetic capture sessions. The test partition increases blur and sensor noise.</p><p>Temperature {result['model']['temperature']:.2f} · distance rejection {result['model']['distance_threshold']:.2f} · confidence rejection {result['model']['confidence_threshold']:.2f}</p></section>
</main></body></html>"""


def main() -> dict:
    train = generate_partition(0, 24, 20, 9101)
    calibration = generate_partition(100, 14, 20, 9102, shift=0.35)
    test = generate_partition(200, 20, 20, 9103, shift=1.0)
    model = tune_open_set(fit_model(train), calibration)
    result = {
        "project": "LUMOS Open-Sky Vision",
        "version": "1.0.0",
        "evidence": "seeded synthetic anonymous image candidates",
        "seeds": {"train": 9101, "calibration": 9102, "test": 9103},
        "counts": {"train": len(train), "calibration": len(calibration), "test": len(test)},
        "session_ranges": {"train": [0, 23], "calibration": [100, 113], "test": [200, 219]},
        "model": {
            "temperature": model.temperature,
            "distance_threshold": model.distance_threshold,
            "confidence_threshold": model.confidence_threshold,
            "feature_names": list(model.feature_names),
        },
        "calibration": evaluate(model, calibration),
        "test": evaluate(model, test),
        "limitations": [
            "Synthetic silhouettes and noise do not establish field performance.",
            "The MVP classifies one anonymous candidate frame at a time and does not track objects.",
            "External challenge data require a separate usage agreement and prospective evaluation.",
        ],
    }
    result = _rounded(result)
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    report = "# LUMOS evaluation\n\n" + "\n".join(
        f"- {key}: {value:.6f}" for key, value in result["test"]["metrics"].items())
    report += "\n\nAll evaluated images are seeded synthetic candidates from held-out sessions.\n"
    (ROOT / "results.md").write_text(report, encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
