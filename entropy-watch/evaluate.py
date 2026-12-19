"""Reproduce the ENTROPY WATCH seeded synthetic benchmark."""

from __future__ import annotations

import html
import json
from pathlib import Path

from entropy_watch import build_report


ROOT = Path(__file__).parent


def render_markdown(report: dict) -> str:
    lines = [
        "# ENTROPY WATCH synthetic evaluation",
        "",
        "Evidence label: **synthetic**",
        "",
        "| Scenario | Samples | Health failure | First alert | MCV lower bound | Dependence flag |",
        "| --- | ---: | --- | ---: | ---: | --- |",
    ]
    for item in report["scenario_results"]:
        first = item["first_health_alert_index"]
        lines.append(
            f"| {item['scenario']} | {item['samples']} | {item['health_test_failure']} | "
            f"{first if first is not None else '—'} | {item['mcv_diagnostic']['min_entropy_lower_bound']:.4f} | "
            f"{item['autocorrelation_diagnostic']['flag']} |"
        )
    audit = report["restart_prefix_audit"]
    lines.extend([
        "",
        "## Restart-prefix diagnostic",
        "",
        f"- Streams: {audit['streams']}",
        f"- Duplicate prefixes: {audit['duplicate_prefixes']}",
        f"- Result: {'PASS' if audit['pass'] else 'FLAG'}",
        "",
        "RCT and APT are health tests. MCV, autocorrelation and exact-prefix outputs are separately labelled diagnostics. The benchmark does not validate a physical entropy source.",
    ])
    return "\n".join(lines) + "\n"


def render_html(report: dict) -> str:
    rows = []
    for item in report["scenario_results"]:
        failure = item["health_test_failure"]
        dependency = item["autocorrelation_diagnostic"]["flag"]
        first = item["first_health_alert_index"]
        rows.append(
            "<tr>"
            f"<td>{html.escape(item['scenario'])}</td>"
            f"<td class='num'>{item['samples']}</td>"
            f"<td class='{'flag' if failure else 'pass'}'>{'FAIL' if failure else 'PASS'}</td>"
            f"<td class='num'>{first if first is not None else '—'}</td>"
            f"<td class='num'>{item['mcv_diagnostic']['min_entropy_lower_bound']:.4f}</td>"
            f"<td class='{'flag' if dependency else 'pass'}'>{'FLAG' if dependency else 'CLEAR'}</td>"
            "</tr>"
        )
    config = report["config"]
    summary = report["summary"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>ENTROPY WATCH · Health monitor</title><style>
:root{{--bg:#080b0c;--line:#26312d;--text:#d8e0dc;--muted:#87928d;--green:#78e6a3;--amber:#e3b968;--red:#ee7c7c}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace}}main{{max-width:1050px;margin:auto;padding:44px 24px 64px}}
header{{display:flex;justify-content:space-between;align-items:end;border-bottom:1px solid var(--line);padding-bottom:22px}}h1{{font-size:clamp(30px,6vw,60px);letter-spacing:-.07em;margin:0}}h2{{font-size:13px;color:var(--green);letter-spacing:.12em;text-transform:uppercase;margin-top:38px}}
.kicker,.muted{{color:var(--muted)}}.metrics{{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--line)}}.metric{{padding:22px 8px 22px 0}}.metric b{{font-size:27px;font-weight:500;display:block}}.metric span{{color:var(--muted);font-size:11px}}
.table-wrap{{overflow:auto}}table{{width:100%;border-collapse:collapse;min-width:760px;border-top:1px solid var(--line)}}th,td{{padding:12px 9px;border-bottom:1px solid var(--line);text-align:left}}th{{font-size:11px;color:var(--muted);font-weight:400;text-transform:uppercase}}.num{{font-variant-numeric:tabular-nums}}.pass{{color:var(--green)}}.flag{{color:var(--red)}}.boundary{{border-left:2px solid var(--amber);padding-left:16px;color:var(--muted);max-width:780px}}
@media(max-width:700px){{header{{display:block}}.metrics{{grid-template-columns:repeat(2,1fr)}}}}
</style></head><body><main><header><div><div class="kicker">RANDOMNESS HEALTH / STREAMING DIAGNOSTICS</div><h1>ENTROPY WATCH</h1></div><div class="pass">SYNTHETIC EVIDENCE</div></header>
<section class="metrics"><div class="metric"><b>{summary['scenarios']}</b><span>SCENARIOS</span></div><div class="metric"><b>{summary['health_failures']}</b><span>HEALTH FAILURES</span></div><div class="metric"><b>{config['apt_window_size']}</b><span>APT WINDOW</span></div><div class="metric"><b>2<sup>−20</sup></b><span>ALPHA</span></div></section>
<h2>Seeded scenarios</h2><div class="table-wrap"><table><thead><tr><th>Scenario</th><th>Samples</th><th>RCT / APT</th><th>First alert</th><th>MCV H lower</th><th>Dependence</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<h2>Boundary</h2><p class="boundary">Passing the displayed checks does not certify a physical entropy source. RCT and APT are continuous health tests. The dependence and MCV columns are experimental diagnostics with separate claims.</p>
</main></body></html>"""


def main() -> None:
    report = build_report(seed=20261219, samples=8_192)
    (ROOT / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(report), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(report), encoding="utf-8")
    print(json.dumps(report["summary"], sort_keys=True))


if __name__ == "__main__":
    main()
