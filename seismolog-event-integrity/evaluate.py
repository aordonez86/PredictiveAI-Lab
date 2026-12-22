"""Reproduce the SEISMOLOG synthetic linkage benchmark."""

import json
from html import escape
from pathlib import Path

from seismolog import evaluate_links, generate_catalog_pair, link_catalogs, tune_linker


ROOT = Path(__file__).resolve().parent


def render_html(result):
    rows = "".join(f"<tr><th>{escape(key.replace('_', ' ').upper())}</th><td>{value:.3f}</td></tr>"
                   for key, value in result["test"].items())
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SEISMOLOG Event Integrity</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#0d1114;color:#e8edef}}body{{margin:0}}main{{max-width:900px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #46535a;padding:18px 0}}.tag{{color:#8bc6dd}}.notice{{border-left:2px solid #e4bd68;padding:12px;background:#17150e}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:9px;border-bottom:1px solid #2d373c}}</style></head><body><main>
<header><p class="tag">CIVIL SEISMIC BULLETIN INTEGRITY</p><h1>SEISMOLOG</h1><p>Probabilistic reconciliation with explicit ambiguity abstention.</p></header>
<p class="notice">The committed benchmark is synthetic. Source agreement does not confirm an earthquake or replace an official bulletin.</p>
<section><h2>Held-out linkage</h2><table>{rows}</table></section>
<section><h2>Decision rule</h2><p>Similarity threshold {result['threshold']:.2f} · ambiguity margin {result['ambiguity_margin']:.2f}</p><p>The parameters were selected on a separate calibration partition and applied once to a noisier held-out catalog pair.</p></section>
<section><h2>Sources</h2><p>The adapters normalize locally saved SGC ArcGIS and USGS FDSN GeoJSON responses. The reproducible benchmark performs no network calls.</p></section>
</main></body></html>"""


def main():
    calibration_left, calibration_right = generate_catalog_pair(7201, 220)
    test_left, test_right = generate_catalog_pair(7202, 260, shift=2.2)
    threshold, margin, calibration_metrics = tune_linker(calibration_left, calibration_right)
    links, abstained = link_catalogs(test_left, test_right, threshold, margin)
    test_metrics = evaluate_links(test_left, test_right, links, abstained)
    result = {
        "project": "SEISMOLOG Event Integrity",
        "evidence": "seeded synthetic paired catalogs",
        "seeds": {"calibration": 7201, "test": 7202},
        "threshold": threshold,
        "ambiguity_margin": margin,
        "calibration": calibration_metrics,
        "test": test_metrics,
        "limitations": [
            "Synthetic perturbations do not establish performance on official catalogs.",
            "Cross-source agreement does not confirm an event.",
            "Official source revisions and analyst review remain authoritative.",
        ],
    }
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text("# SEISMOLOG evaluation\n\n" +
        "\n".join(f"- {key}: {value:.6f}" for key, value in test_metrics.items()) +
        "\n\nThe benchmark uses seeded synthetic event pairs.\n", encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()

