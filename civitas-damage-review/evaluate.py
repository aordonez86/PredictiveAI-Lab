"""Reproduce the CIVITAS synthetic change-review benchmark."""

import json
from html import escape
from pathlib import Path

from civitas import difference_grid, generate_partition, register, segmentation_metrics, tune_threshold


ROOT = Path(__file__).resolve().parent


def example_svg(scene, threshold):
    differences = difference_grid(scene, register(scene))
    cells = []
    cell = 7
    for y, row in enumerate(differences):
        for x, value in enumerate(row):
            if value is None:
                color = "#222a2e"
            elif value >= threshold:
                color = "#e8bd68"
            elif value >= threshold * 0.82:
                color = "#668f9f"
            else:
                color = "#172126"
            cells.append(f'<rect x="{x * cell}" y="{y * cell}" width="{cell}" height="{cell}" fill="{color}"><title>cell {x},{y} difference {0 if value is None else value:.2f}</title></rect>')
    return f'<svg role="img" aria-label="Synthetic registered change review map" viewBox="0 0 {len(differences) * cell} {len(differences) * cell}">{"".join(cells)}</svg>'


def render_html(result, scene):
    registered = result["test_registered"]
    baseline = result["test_unregistered"]
    rows = "".join(f"<tr><th>{escape(key.replace('_', ' ').upper())}</th><td>{registered[key]:.3f}</td><td>{baseline[key]:.3f}</td></tr>"
                   for key in ("precision", "recall", "dice", "iou", "false_positive_rate", "review_fraction", "registration_accuracy"))
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CIVITAS Damage Review</title><style>
:root{{color-scheme:dark;font-family:ui-monospace,monospace;background:#0c1113;color:#e7edef}}body{{margin:0}}main{{max-width:940px;margin:auto;padding:24px}}header,section{{border-bottom:1px solid #46545a;padding:18px 0}}.tag{{color:#d9aa66}}.notice{{border-left:2px solid #d9aa66;padding:12px;background:#17140f}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:8px;border-bottom:1px solid #2e393e}}svg{{width:min(100%,420px);image-rendering:pixelated;border:1px solid #46545a}}</style></head><body><main>
<header><p class="tag">CIVIL POST-DISASTER REVIEW</p><h1>CIVITAS</h1><p>Registered change evidence with a human-review band.</p></header>
<p class="notice">SYNTHETIC EVIDENCE. Highlighted cells are review candidates and do not confirm damage.</p>
<section><h2>Held-out comparison</h2><table><thead><tr><th>Metric</th><th>Registered</th><th>Unregistered baseline</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Example review surface</h2>{example_svg(scene, result['threshold'])}<p>Gold marks predicted change. Blue marks the uncertainty band. Coordinates are synthetic grid cells.</p></section>
<section><h2>Evaluation boundary</h2><p>Threshold {result['threshold']:.2f}. Calibration and test scenes use separate seeds. Test scenes increase image noise. Metrics describe controlled synthetic changes.</p></section>
</main></body></html>"""


def main():
    calibration = generate_partition(0, 90, 8301, noise=1.4)
    test = generate_partition(10_000, 140, 8302, noise=2.1)
    threshold, calibration_metrics = tune_threshold(calibration)
    registered = segmentation_metrics(test, threshold, register_images=True)
    unregistered = segmentation_metrics(test, threshold, register_images=False)
    result = {
        "project": "CIVITAS Damage Review",
        "evidence": "seeded synthetic pre/post image grids",
        "seeds": {"calibration": 8301, "test": 8302},
        "counts": {"calibration_scenes": len(calibration), "test_scenes": len(test)},
        "threshold": threshold,
        "calibration": calibration_metrics,
        "test_registered": registered,
        "test_unregistered": unregistered,
        "limitations": [
            "Synthetic change masks do not establish disaster-mapping performance.",
            "Review candidates do not confirm physical damage.",
            "Real deployment requires source-specific registration, licensing and expert validation.",
        ],
    }
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    report = "# CIVITAS evaluation\n\n## Registered pipeline\n\n" + "\n".join(
        f"- {key}: {value:.6f}" for key, value in registered.items())
    report += "\n\n## Unregistered baseline\n\n" + "\n".join(
        f"- {key}: {value:.6f}" for key, value in unregistered.items())
    report += "\n\nAll scenes and change masks are seeded synthetic evidence.\n"
    (ROOT / "results.md").write_text(report, encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result, test[0]), encoding="utf-8")
    return result


if __name__ == "__main__":
    main()

