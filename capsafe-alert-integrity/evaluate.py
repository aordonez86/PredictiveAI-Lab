"""Reproduce the CAPSAFE synthetic message-integrity benchmark."""

import json
from html import escape
from pathlib import Path

from capsafe import evaluate, generate_partition, tune_clarity_threshold


ROOT = Path(__file__).resolve().parent


def _round(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {key: _round(item) for key, item in value.items()}
    return value


def render_html(result):
    metrics = result["test"]
    rows = "".join(f"<tr><th>{escape(key.replace('_', ' ').upper())}</th><td>{value:.3f}</td></tr>"
                   for key, value in metrics.items() if key != "per_issue")
    issues = "".join(f"<tr><th>{escape(name.replace('_', ' '))}</th><td>{values['precision']:.3f}</td><td>{values['recall']:.3f}</td><td>{values['support']}</td></tr>"
                     for name, values in metrics["per_issue"].items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CAPSAFE Alert Integrity</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#090d0f;color:#e7edef}}body{{margin:0}}main{{max-width:940px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #3a4850;padding:20px 0}}h1{{letter-spacing:.1em}}.tag{{color:#9bc6eb}}.notice{{border-left:2px solid #e5bd68;background:#15130e;padding:12px}}table{{border-collapse:collapse;width:100%}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #29343a}}</style></head><body><main>
<header><p class="tag">PUBLIC WARNING MESSAGE ASSURANCE</p><h1>CAPSAFE</h1><p>Structural, lifecycle, geographic, bilingual, and clarity checks for human review.</p></header>
<p class="notice">SYNTHETIC EXERCISE MESSAGES. This validator does not originate, approve, or distribute public alerts.</p>
<section><h2>Held-out mutation audit</h2><table>{rows}</table></section>
<section><h2>Issue detection</h2><table><thead><tr><th>Issue</th><th>Precision</th><th>Recall</th><th>Support</th></tr></thead><tbody>{issues}</tbody></table></section>
<section><h2>Profile</h2><p>Required exercise languages are en-US and es-CO. The clarity threshold {result['clarity_threshold']:.2f} was selected on a separate calibration partition. Standards-based checks and local profile checks are reported as distinct issue codes.</p></section>
</main></body></html>"""


def main():
    calibration = generate_partition(0, 240, 9201)
    test = generate_partition(10_000, 360, 9202)
    threshold = tune_clarity_threshold(calibration)
    result = {
        "project": "CAPSAFE Alert Integrity",
        "version": "1.0.0",
        "evidence": "seeded synthetic CAP 1.2 exercise messages",
        "seeds": {"calibration": 9201, "test": 9202},
        "counts": {"calibration_cases": len(calibration), "test_cases": len(test)},
        "clarity_threshold": threshold,
        "calibration": evaluate(calibration, threshold),
        "test": evaluate(test, threshold),
        "limitations": [
            "The validator implements a bounded CAP 1.2 profile and is not a complete XSD or IPAWS conformance certification.",
            "Synthetic corruptions test known invariants and do not represent every operational failure.",
            "Language clarity flags require trained human review before any dissemination decision.",
        ],
    }
    result = _round(result)
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    summary = {key: value for key, value in result["test"].items() if key != "per_issue"}
    (ROOT / "results.md").write_text("# CAPSAFE evaluation\n\n" +
        "\n".join(f"- {key}: {value:.6f}" for key, value in summary.items()) +
        "\n\nAll messages are synthetic exercise fixtures.\n", encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()
