"""Regenerate AERIS machine-readable results, report, and static dashboard."""

from __future__ import annotations

import html
import json
from pathlib import Path

from aeris import run_benchmark


ROOT = Path(__file__).resolve().parent


def percentage(value: float) -> str:
    return f"{100.0 * value:.1f}%"


def markdown_report(results: dict[str, object]) -> str:
    policies = results["policies"]
    rows = []
    for name, metrics in policies.items():
        rows.append(
            f"| {name.replace('_', ' ').title()} | {percentage(metrics['known_balanced_accuracy'])} "
            f"| {percentage(metrics['bird_to_drone_false_alert_rate'])} "
            f"| {percentage(metrics['unknown_rejection_rate'])} "
            f"| {percentage(metrics['known_coverage'])} | {metrics['ece_known']:.3f} |"
        )
    stability = results["held_out_seed_stability"]["metrics"]
    stability_rows = [
        f"| {name.replace('_', ' ').title()} | {percentage(values['mean'])} | {percentage(values['minimum'])}–{percentage(values['maximum'])} | {percentage(values['standard_deviation'])} |"
        for name, values in stability.items()
    ]
    return "\n".join(
        [
            f"# AERIS {results['version']} benchmark",
            "",
            "> Evidence: seeded synthetic IQ fixtures. These measurements are not field results.",
            "",
            "| Policy | Known accuracy | Bird→drone false alerts | Unknown rejection | Known coverage | ECE |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            *rows,
            "",
            "## Held-out seed sensitivity",
            "",
            "| Metric | Mean | Range | Population SD |",
            "| --- | ---: | ---: | ---: |",
            *stability_rows,
            "",
            "Training and calibration remain fixed while five independently seeded synthetic test sets vary.",
            "",
            "The classifier, temperature, and open-set threshold use independent training and calibration seeds. The test seed is untouched until final evaluation.",
            "",
            "## Boundary",
            "",
            "AERIS classifies anonymous radar windows for civil protective research. It contains no location, trajectory, identity, intent, targeting, interference, or response capability.",
            "",
        ]
    )


def dashboard(results: dict[str, object]) -> str:
    policies = results["policies"]
    aeris = policies["open_set_aeris"]
    baseline = policies["closed_set_prototype"]
    stability = results["held_out_seed_stability"]["metrics"]["unknown_rejection_rate"]
    condition_rows = "".join(
        f"<tr><td>{html.escape(name.replace('_', ' '))}</td><td>{percentage(values['three_way_accuracy'])}</td><td>{values['samples']}</td></tr>"
        for name, values in aeris["by_condition"].items()
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AERIS / open-set radar benchmark</title>
<style>
:root{{--bg:#070a0c;--panel:#0d1216;--line:#26333b;--text:#e7edf0;--muted:#8fa1aa;--accent:#74d3ae;--warn:#e4b363}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}main{{max-width:1080px;margin:auto;padding:48px 22px 72px}}header{{border-top:1px solid var(--accent);padding-top:18px;margin-bottom:34px}}h1{{font-size:clamp(2rem,7vw,5rem);letter-spacing:.12em;margin:.1em 0}}h2{{font-size:1rem;text-transform:uppercase;letter-spacing:.14em;color:var(--accent)}}p{{max-width:76ch}}.eyebrow,.muted{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:28px 0}}.metric{{background:var(--panel);padding:20px}}.value{{display:block;font-size:2rem;color:var(--accent)}}table{{width:100%;border-collapse:collapse;margin:18px 0}}th,td{{text-align:left;padding:10px;border-bottom:1px solid var(--line)}}th{{color:var(--muted);font-weight:400}}.notice{{border-left:3px solid var(--warn);padding:12px 16px;background:#15120c}}code{{color:var(--accent)}}a{{color:inherit}}@media(max-width:620px){{main{{padding-top:28px}}h1{{font-size:2.6rem}}}}
</style></head><body><main>
<header><div class="eyebrow">CIVIL DEFENSIVE SENSING / SYNTHETIC EVIDENCE</div><h1>AERIS</h1><p>Open-set classification of anonymous radar windows with an explicit unknown state.</p></header>
<section><h2>Held-out test</h2><div class="grid">
<div class="metric"><span class="muted">Known accuracy</span><span class="value">{percentage(aeris['known_balanced_accuracy'])}</span></div>
<div class="metric"><span class="muted">Unknown rejection</span><span class="value">{percentage(aeris['unknown_rejection_rate'])}</span></div>
<div class="metric"><span class="muted">Bird→drone alerts</span><span class="value">{percentage(aeris['bird_to_drone_false_alert_rate'])}</span></div>
<div class="metric"><span class="muted">Known coverage</span><span class="value">{percentage(aeris['known_coverage'])}</span></div>
</div></section>
<section><h2>Seed sensitivity</h2><p>Across five independent synthetic test seeds, unknown rejection ranges from {percentage(stability['minimum'])} to {percentage(stability['maximum'])}. Training and calibration remain fixed.</p></section>
<section><h2>Why rejection matters</h2><p>The closed-set comparator rejects {percentage(baseline['unknown_rejection_rate'])} of controlled unknowns. AERIS rejects {percentage(aeris['unknown_rejection_rate'])} while retaining {percentage(aeris['known_coverage'])} coverage on known classes.</p></section>
<section><h2>Stress conditions</h2><table><thead><tr><th>Condition</th><th>Three-way accuracy</th><th>Samples</th></tr></thead><tbody>{condition_rows}</tbody></table></section>
<section><h2>Evidence boundary</h2><p class="notice">Every number above comes from seeded synthetic IQ windows. No physical sensor or public corpus was executed in this repository. The KTH adapter is a documented future validation path.</p></section>
<footer class="muted">AERIS 1.1 · human review remains authoritative</footer>
</main></body></html>"""


def main() -> None:
    results = run_benchmark()
    ROOT.joinpath("results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = markdown_report(results)
    ROOT.joinpath("results.md").write_text(report, encoding="utf-8")
    ROOT.joinpath("index.html").write_text(dashboard(results), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

