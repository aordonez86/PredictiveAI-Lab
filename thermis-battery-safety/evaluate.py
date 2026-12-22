"""Reproduce the THERMIS synthetic battery-health benchmark."""

import json
from html import escape
from pathlib import Path

from thermis import evaluate, fit_model, generate_partition, temperature_score, tune_temperature_threshold, tune_threshold


ROOT = Path(__file__).resolve().parent


def _round(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: _round(item) for key, item in value.items()}
    return value


def render_html(result):
    multichannel = result["test_multichannel"]["metrics"]
    baseline = result["test_temperature_baseline"]["metrics"]
    rows = "".join(f"<tr><th>{escape(key.replace('_', ' ').upper())}</th><td>{multichannel[key]:.3f}</td><td>{baseline[key]:.3f}</td></tr>"
                   for key in multichannel)
    recall_rows = "".join(f"<tr><th>{escape(name.replace('_', ' '))}</th><td>{value:.3f}</td></tr>"
                          for name, value in result["test_multichannel"]["per_anomaly_recall"].items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>THERMIS Battery Safety</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#090c0e;color:#e8edef}}body{{margin:0}}main{{max-width:940px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #39474d;padding:20px 0}}h1{{letter-spacing:.11em}}.tag{{color:#e1b96c}}.notice{{border-left:2px solid #e1b96c;background:#16130d;padding:12px}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #29343a}}</style></head><body><main>
<header><p class="tag">CIVIL BACKUP-POWER HEALTH</p><h1>THERMIS</h1><p>Multichannel anomaly screening with early review evidence.</p></header>
<p class="notice">SYNTHETIC EVIDENCE. A flag requests inspection and does not diagnose a battery or predict a fire.</p>
<section><h2>Held-out comparison</h2><table><thead><tr><th>Metric</th><th>Multichannel</th><th>Temperature-only</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Recall by injected condition</h2><table>{recall_rows}</table></section>
<section><h2>Evidence boundary</h2><p>{result['counts']['train_clean']} clean train, {result['counts']['calibration']} calibration and {result['counts']['test']} held-out synthetic series. Test conditions change ambient temperature, load noise, and severity.</p><p>Multichannel threshold {result['thresholds']['multichannel']:.3f} · temperature threshold {result['thresholds']['temperature_only']:.3f}</p></section>
</main></body></html>"""


def main():
    train = generate_partition(0, 180, 9301, 0.0)
    calibration = generate_partition(10_000, 260, 9302, 0.55)
    test = generate_partition(20_000, 380, 9303, 0.55, shift=0.9, severity_range=(0.45, 1.15))
    model = fit_model(train)
    threshold = tune_threshold(model, calibration)
    temperature_threshold = tune_temperature_threshold(calibration)
    result = {
        "project": "THERMIS Battery Safety",
        "version": "1.0.0",
        "evidence": "seeded synthetic multichannel battery series",
        "seeds": {"train": 9301, "calibration": 9302, "test": 9303},
        "counts": {"train_clean": len(train), "calibration": len(calibration), "test": len(test)},
        "thresholds": {"multichannel": threshold, "temperature_only": temperature_threshold},
        "feature_names": list(model.feature_names),
        "calibration_multichannel": evaluate(model, threshold, calibration),
        "test_multichannel": evaluate(model, threshold, test),
        "test_temperature_baseline": evaluate(model, temperature_threshold, test, temperature_score),
        "limitations": [
            "Injected degradation patterns do not establish field performance or a thermal-runaway prediction claim.",
            "Warning steps are synthetic sample intervals and have no real-time interpretation.",
            "Maintenance and emergency decisions require qualified personnel and equipment-specific procedures.",
        ],
    }
    result = _round(result)
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    report = "# THERMIS evaluation\n\n## Multichannel held-out pipeline\n\n" + "\n".join(
        f"- {key}: {value:.6f}" for key, value in result["test_multichannel"]["metrics"].items())
    report += "\n\n## Temperature-only held-out baseline\n\n" + "\n".join(
        f"- {key}: {value:.6f}" for key, value in result["test_temperature_baseline"]["metrics"].items())
    report += "\n\nAll evaluated conditions are seeded synthetic evidence.\n"
    (ROOT / "results.md").write_text(report, encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
