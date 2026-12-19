"""Regenerate SONORA results, report and static dashboard."""

from __future__ import annotations

import json
from pathlib import Path

from sonora import run_benchmark


ROOT = Path(__file__).resolve().parent


def pct(value: float) -> str:
    return f"{100.0 * value:.1f}%"


def markdown_report(results: dict[str, object]) -> str:
    random_split = results["leaky_random_window_split"]
    group_split = results["group_disjoint_split"]
    stress = results["group_disjoint_feature_noise_stress"]
    consolidation = group_split["temporal_consolidation"]
    return f"""# SONORA {results['version']} benchmark

> Evidence: seeded synthetic overlapping acoustic windows. These measurements are not field results.

| Evaluation | Balanced accuracy | Average precision | False alerts/min | ECE |
| --- | ---: | ---: | ---: | ---: |
| Random windows — invalid for selection | {pct(random_split['balanced_accuracy'])} | {pct(random_split['average_precision'])} | {random_split['false_alerts_per_minute']:.2f} | {random_split['ece']:.3f} |
| Group-disjoint — primary | {pct(group_split['balanced_accuracy'])} | {pct(group_split['average_precision'])} | {group_split['false_alerts_per_minute']:.2f} | {group_split['ece']:.3f} |
| Group-disjoint + feature-noise stress | {pct(stress['balanced_accuracy'])} | {pct(stress['average_precision'])} | {stress['false_alerts_per_minute']:.2f} | {stress['ece']:.3f} |

The random split shares {random_split['groups_shared_between_train_and_test']} source groups between training and test. The primary split shares zero groups. Its calibration threshold is fixed on separate source groups.

## Temporal alert consolidation

The frozen persistence policy requires {consolidation['required_consecutive_windows']} consecutive positive windows and then applies a {consolidation['cooldown_windows']}-window cooldown. It consolidates {consolidation['background_positive_windows_before_consolidation']} positive background windows into {consolidation['false_alert_events']} false alert events, an {pct(consolidation['background_alert_reduction'])} reduction. The resulting rate is {consolidation['false_alert_events_per_1000_background_windows']:.2f} events per 1,000 background windows while synthetic drone-group detection is {pct(consolidation['drone_group_detection_rate'])}.

## Boundary

SONORA processes anonymous synthetic acoustic windows. It performs no source localization, speech transcription, identity inference, continuous tracking or automated response.
"""


def dashboard(results: dict[str, object]) -> str:
    random_split = results["leaky_random_window_split"]
    group_split = results["group_disjoint_split"]
    stress = results["group_disjoint_feature_noise_stress"]
    consolidation = group_split["temporal_consolidation"]
    gap = random_split["balanced_accuracy"] - group_split["balanced_accuracy"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>SONORA / leakage-aware audio</title>
<style>:root{{--bg:#07090b;--panel:#0d1114;--line:#253039;--text:#e7ecef;--muted:#8c9ba3;--accent:#e7c66b;--ok:#74d3ae}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}}main{{max-width:1050px;margin:auto;padding:48px 22px 70px}}header{{border-top:1px solid var(--accent);padding-top:17px}}h1{{font-size:clamp(2.5rem,8vw,5.2rem);letter-spacing:.1em;margin:.05em 0}}h2{{font-size:1rem;color:var(--accent);text-transform:uppercase;letter-spacing:.12em;margin-top:36px}}.muted{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:28px 0}}.cell{{padding:20px;background:var(--panel)}}.value{{display:block;font-size:2rem;color:var(--ok)}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:11px;border-bottom:1px solid var(--line)}}th{{color:var(--muted);font-weight:400}}.notice{{background:#15130d;border-left:3px solid var(--accent);padding:14px}}@media(max-width:620px){{main{{padding-top:28px}}}}</style></head><body><main>
<header><div class="muted">PRIVACY-CONSCIOUS ACOUSTIC RESEARCH / SYNTHETIC EVIDENCE</div><h1>SONORA</h1><p>Auditing temporal leakage before an acoustic detector earns a performance claim.</p></header>
<div class="grid"><div class="cell"><span class="muted">Invalid random split</span><span class="value">{pct(random_split['balanced_accuracy'])}</span></div><div class="cell"><span class="muted">Group-disjoint</span><span class="value">{pct(group_split['balanced_accuracy'])}</span></div><div class="cell"><span class="muted">Inflation gap</span><span class="value">{100*gap:.1f} pp</span></div><div class="cell"><span class="muted">Shared groups / valid split</span><span class="value">0</span></div></div>
<section><h2>Paired evaluation</h2><table><thead><tr><th>Protocol</th><th>Balanced accuracy</th><th>AP</th><th>False alerts/min</th></tr></thead><tbody><tr><td>Random windows — invalid</td><td>{pct(random_split['balanced_accuracy'])}</td><td>{pct(random_split['average_precision'])}</td><td>{random_split['false_alerts_per_minute']:.2f}</td></tr><tr><td>Group-disjoint — primary</td><td>{pct(group_split['balanced_accuracy'])}</td><td>{pct(group_split['average_precision'])}</td><td>{group_split['false_alerts_per_minute']:.2f}</td></tr><tr><td>Feature-noise stress</td><td>{pct(stress['balanced_accuracy'])}</td><td>{pct(stress['average_precision'])}</td><td>{stress['false_alerts_per_minute']:.2f}</td></tr></tbody></table></section>
<section><h2>Persistent-event policy</h2><p>{consolidation['required_consecutive_windows']} consecutive positive windows reduce background alert decisions by {pct(consolidation['background_alert_reduction'])}. The consolidated rate is {consolidation['false_alert_events_per_1000_background_windows']:.2f} false events per 1,000 background windows with {pct(consolidation['drone_group_detection_rate'])} synthetic drone-group detection.</p></section>
<section><h2>Evidence boundary</h2><p class="notice">All windows are synthetic. The invalid random split is shown as an audit warning and cannot be used as the headline model result. The public ITU ARIS corpus is an optional future validation source.</p></section>
<footer class="muted">SONORA 1.1 · features only · human review remains authoritative</footer>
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

