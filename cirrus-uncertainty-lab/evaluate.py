"""Regenerate CIRRUS results, report and dashboard."""

from __future__ import annotations

import json
from pathlib import Path

from cirrus import DOMAINS, run_benchmark


ROOT = Path(__file__).resolve().parent


def pct(value: float) -> str:
    return f"{100.0 * value:.1f}%"


def markdown_report(results: dict[str, object]) -> str:
    rows = []
    for policy_name, policy in results["policies"].items():
        summary = policy["summary"]
        rows.append(
            f"| {policy_name.replace('_', ' ').title()} | {pct(summary['worst_domain_error_rate_on_automated'])} "
            f"| {summary['worst_domain_false_alerts_per_1000']:.1f} | {pct(summary['mean_review_rate'])} |"
        )
    domain_rows = []
    selective = results["policies"]["cirrus_selective"]["by_domain"]
    aurc = results["aurc_calibrated_fusion_by_domain"]
    for domain in DOMAINS:
        metrics = selective[domain]
        domain_rows.append(
            f"| {domain.replace('_', ' ').title()} | {pct(metrics['automated_coverage'])} "
            f"| {pct(metrics['error_rate_on_automated'])} | {metrics['false_alerts_per_1000']:.1f} "
            f"| {pct(metrics['conformal_label_coverage'])} | {aurc[domain]:.4f} |"
        )
    frontier_rows = [
        f"| {point['alpha']:.2f} | {pct(point['nominal_automated_coverage'])} | {pct(point['nominal_automated_error'])} | {pct(point['worst_domain_error_rate_on_automated'])} | {pct(point['mean_review_rate'])} |"
        for point in results["review_frontier"]
    ]
    return "\n".join(
        [
            f"# CIRRUS {results['version']} benchmark",
            "",
            "> Evidence: seeded synthetic anonymous event-score streams. These measurements are not field results.",
            "",
            "| Policy | Worst-domain automated error | Worst-domain false alerts / 1,000 | Mean review rate |",
            "| --- | ---: | ---: | ---: |",
            *rows,
            "",
            "## CIRRUS selective policy by stress domain",
            "",
            "| Domain | Automated coverage | Automated error | False alerts / 1,000 | Label coverage | Calibrated AURC |",
            "| --- | ---: | ---: | ---: | ---: | ---: |",
            *domain_rows,
            "",
            "## Review frontier",
            "",
            "| Alpha | Nominal coverage | Nominal error | Worst-domain error | Mean review |",
            "| ---: | ---: | ---: | ---: | ---: |",
            *frontier_rows,
            "",
            "Split-conformal calibration uses nominal calibration events. Label coverage under shifted domains is an observed audit metric and carries no exchangeability guarantee.",
            "",
            "## Boundary",
            "",
            "CIRRUS fuses anonymous scores and routes uncertainty to human review. It contains no coordinates, trajectories, identities, intent inference, targeting, interference or automated response.",
            "",
        ]
    )


def dashboard(results: dict[str, object]) -> str:
    policies = results["policies"]
    naive = policies["naive_mean"]["summary"]
    calibrated = policies["calibrated_fusion"]["summary"]
    selective = policies["cirrus_selective"]
    frontier = results["review_frontier"]
    frontier_rows = "".join(
        f"<tr><td>{point['alpha']:.2f}</td><td>{pct(point['nominal_automated_coverage'])}</td><td>{pct(point['worst_domain_error_rate_on_automated'])}</td><td>{pct(point['mean_review_rate'])}</td></tr>"
        for point in frontier
    )
    rows = "".join(
        f"<tr><td>{domain.replace('_', ' ')}</td><td>{pct(metrics['automated_coverage'])}</td><td>{pct(metrics['error_rate_on_automated'])}</td><td>{metrics['false_alerts_per_1000']:.1f}</td><td>{pct(metrics['conformal_label_coverage'])}</td></tr>"
        for domain, metrics in selective["by_domain"].items()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>CIRRUS / uncertainty lab</title><style>
:root{{--bg:#07090c;--panel:#0d1217;--line:#24323c;--text:#e6edf2;--muted:#8ea1ad;--accent:#7cc7ff;--review:#e6bd67}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}}main{{max-width:1080px;margin:auto;padding:48px 22px 72px}}header{{border-top:1px solid var(--accent);padding-top:18px}}h1{{font-size:clamp(2.6rem,8vw,5.4rem);letter-spacing:.12em;margin:.05em 0}}h2{{font-size:1rem;color:var(--accent);text-transform:uppercase;letter-spacing:.12em;margin-top:38px}}.muted{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:1px;background:var(--line);border:1px solid var(--line);margin:28px 0}}.metric{{background:var(--panel);padding:20px}}.value{{display:block;font-size:2rem;color:var(--accent)}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:10px;border-bottom:1px solid var(--line)}}th{{color:var(--muted);font-weight:400}}.notice{{background:#15130e;border-left:3px solid var(--review);padding:14px}}@media(max-width:650px){{table{{font-size:.78rem}}main{{padding-top:28px}}}}</style></head><body><main>
<header><div class="muted">MULTIMODAL UNCERTAINTY / SYNTHETIC EVIDENCE</div><h1>CIRRUS</h1><p>Calibrate. Test the shift. Abstain when the evidence stops agreeing.</p></header>
<div class="grid"><div class="metric"><span class="muted">Naive worst-domain error</span><span class="value">{pct(naive['worst_domain_error_rate_on_automated'])}</span></div><div class="metric"><span class="muted">Calibrated worst-domain error</span><span class="value">{pct(calibrated['worst_domain_error_rate_on_automated'])}</span></div><div class="metric"><span class="muted">Selective worst-domain error</span><span class="value">{pct(selective['summary']['worst_domain_error_rate_on_automated'])}</span></div><div class="metric"><span class="muted">Mean human review</span><span class="value">{pct(selective['summary']['mean_review_rate'])}</span></div></div>
<section><h2>Selective policy under shift</h2><table><thead><tr><th>Domain</th><th>Auto coverage</th><th>Auto error</th><th>False alerts / 1k</th><th>Label coverage</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Review frontier</h2><table><thead><tr><th>Alpha</th><th>Nominal coverage</th><th>Worst-domain error</th><th>Mean review</th></tr></thead><tbody>{frontier_rows}</tbody></table></section>
<section><h2>Interpretation</h2><p class="notice">Conformal coverage is calibrated only under the nominal exchangeability assumption. Shifted-domain values above are stress-test observations. They are not guarantees. Review is a first-class output.</p></section>
<footer class="muted">CIRRUS 1.1 · anonymous scores · accountable human decision</footer></main></body></html>"""


def main() -> None:
    results = run_benchmark()
    ROOT.joinpath("results.json").write_text(json.dumps(results, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    report = markdown_report(results)
    ROOT.joinpath("results.md").write_text(report, encoding="utf-8")
    ROOT.joinpath("index.html").write_text(dashboard(results), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

