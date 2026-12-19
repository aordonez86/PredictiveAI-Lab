"""Reproduce the committed CIPHERMAP synthetic evaluation."""

from __future__ import annotations

import html
import json
from pathlib import Path

from ciphermap import build_report


ROOT = Path(__file__).parent
FIXTURE = ROOT / "fixtures" / "synthetic_inventory.json"


def render_markdown(report: dict) -> str:
    summary = report["summary"]
    lines = [
        "# CIPHERMAP synthetic evaluation",
        "",
        f"Evidence label: **{report['evidence_label']}**  ",
        f"Inventory date: **{report['as_of']}**",
        "",
        "## Coverage",
        "",
        f"- Assets: {summary['assets']}",
        f"- Cryptographic components: {summary['components']}",
        f"- Quantum-vulnerable components: {summary['status_counts']['quantum_vulnerable']}",
        f"- Unknown components: {summary['status_counts']['unknown']}",
        f"- Monitored components: {summary['status_counts']['monitor']}",
        "",
        "## Prioritized findings",
        "",
        "| Priority | Asset | Algorithm | Use | Score | Planning target |",
        "| --- | --- | --- | --- | ---: | --- |",
    ]
    for finding in report["findings"]:
        lines.append(
            f"| {finding['priority']} | {finding['asset_name']} | {finding['algorithm']} | "
            f"{finding['usage']} | {finding['risk_score']:.1f} | {finding['migration_target']} |"
        )
    effort = report["effort_model"]
    lines.extend([
        "",
        "## Illustrative effort uncertainty",
        "",
        f"- P50: {effort['p50']} sequential engineer-days",
        f"- P90: {effort['p90']} sequential engineer-days",
        f"- Simulations: {effort['simulations']} with seed {effort['seed']}",
        "",
        effort["warning"],
        "",
        "## Interpretation",
        "",
        "The fixture is synthetic. Scores rank declared work items and do not establish legal compliance or operational security.",
    ])
    return "\n".join(lines) + "\n"


def render_html(report: dict) -> str:
    summary = report["summary"]
    rows = "\n".join(
        "<tr>"
        f"<td><span class='status {html.escape(item['priority'])}'>{html.escape(item['priority'])}</span></td>"
        f"<td>{html.escape(item['asset_name'])}</td>"
        f"<td>{html.escape(item['algorithm'])}</td>"
        f"<td>{html.escape(item['usage'])}</td>"
        f"<td class='num'>{item['risk_score']:.1f}</td>"
        f"<td>{html.escape(item['migration_target'])}</td>"
        "</tr>"
        for item in report["findings"]
    )
    effort = report["effort_model"]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>CIPHERMAP · Cryptographic inventory</title>
<style>
:root{{--bg:#080b0c;--panel:#0d1112;--line:#26302c;--text:#d8e0dc;--muted:#87938d;--green:#78e6a3;--amber:#e5bd6b;--red:#ef7f7f}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace}}
main{{max-width:1180px;margin:auto;padding:42px 24px 64px}} header{{display:flex;justify-content:space-between;gap:24px;align-items:end;border-bottom:1px solid var(--line);padding-bottom:22px}}
h1{{font-size:clamp(28px,5vw,54px);letter-spacing:-.06em;margin:0}} h2{{font-size:14px;letter-spacing:.12em;text-transform:uppercase;margin:38px 0 12px;color:var(--green)}}
.kicker,.muted{{color:var(--muted)}} .evidence{{color:var(--green)}} .metrics{{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));border-bottom:1px solid var(--line)}}
.metric{{padding:22px 12px 22px 0}} .metric b{{display:block;font-size:27px;font-weight:500}} .metric span{{color:var(--muted);font-size:12px}}
.table-wrap{{overflow:auto;border-top:1px solid var(--line)}} table{{border-collapse:collapse;width:100%;min-width:900px}} th,td{{padding:12px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}} th{{color:var(--muted);font-weight:400;font-size:11px;text-transform:uppercase;letter-spacing:.08em}}
.num{{font-variant-numeric:tabular-nums}} .status{{font-size:11px;text-transform:uppercase}} .critical{{color:var(--red)}} .high,.medium{{color:var(--amber)}} .monitor{{color:var(--muted)}}
.assumption{{max-width:760px;border-left:2px solid var(--amber);padding-left:16px;color:var(--muted)}} footer{{margin-top:40px;border-top:1px solid var(--line);padding-top:18px;color:var(--muted)}}
@media(max-width:760px){{header{{display:block}}.metrics{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body><main>
<header><div><div class="kicker">CRYPTOGRAPHIC AGILITY / LOCAL ANALYSIS</div><h1>CIPHERMAP</h1></div><div><span class="evidence">SYNTHETIC EVIDENCE</span><br>{html.escape(report['as_of'])}</div></header>
<section class="metrics" aria-label="Evaluation summary">
<div class="metric"><b>{summary['assets']}</b><span>DECLARED ASSETS</span></div>
<div class="metric"><b>{summary['components']}</b><span>COMPONENTS</span></div>
<div class="metric"><b>{summary['status_counts']['quantum_vulnerable']}</b><span>TRANSITION FINDINGS</span></div>
<div class="metric"><b>{summary['status_counts']['unknown']}</b><span>UNKNOWN</span></div>
<div class="metric"><b>{effort['p50']}–{effort['p90']}</b><span>P50–P90 ENGINEER-DAYS</span></div>
</section>
<h2>Migration queue</h2><div class="table-wrap"><table><thead><tr><th>Priority</th><th>Asset</th><th>Algorithm</th><th>Use</th><th>Score</th><th>Planning target</th></tr></thead><tbody>{rows}</tbody></table></div>
<h2>Decision boundary</h2><p class="assumption">CIPHERMAP analyzes a submitted inventory. It performs no network discovery. The US federal reference years guide scenario planning and are not Colombian legal deadlines. All committed assets are fictional.</p>
<footer>Reproduce with <code>python -m unittest -v &amp;&amp; python evaluate.py</code></footer>
</main></body></html>"""


def main() -> None:
    inventory = json.loads(FIXTURE.read_text(encoding="utf-8"))
    report = build_report(inventory, seed=20261219)
    (ROOT / "results.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
