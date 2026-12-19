"""Regenerate the defensive sensing track integrity report."""

from __future__ import annotations

import html
import json
from pathlib import Path

from validate_track import run_validation


ROOT = Path(__file__).resolve().parent


def markdown_report(results: dict[str, object]) -> str:
    rows = [
        f"| {project['project']} | {project['version']} | {project['evidence']} | {project['status']} |"
        for project in results["projects"]
    ]
    contracts = [
        f"- `{name}` — {status}"
        for name, status in results["contracts"].items()
    ]
    return "\n".join(
        [
            "# Civil defensive sensing integrity report",
            "",
            f"Projects verified: **{results['projects_verified']}**.",
            "",
            "| Project | Version | Committed evidence | Status |",
            "| --- | --- | --- | --- |",
            *rows,
            "",
            "## Contracts",
            "",
            *contracts,
            "",
            "The suite checks reproducibility metadata and declared data boundaries. It does not convert synthetic benchmarks into field evidence.",
            "",
        ]
    )


def dashboard(results: dict[str, object]) -> str:
    rows = "".join(
        f"<tr><td>{html.escape(project['project'])}</td><td>{html.escape(str(project['version']))}</td><td>{html.escape(project['evidence'])}</td><td class='ok'>verified</td></tr>"
        for project in results["projects"]
    )
    contract_rows = "".join(
        f"<li><span>{html.escape(name.replace('_', ' '))}</span><strong>{html.escape(status)}</strong></li>"
        for name, status in results["contracts"].items()
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Defensive sensing / integrity</title><style>
:root{{--bg:#07090b;--panel:#0c1115;--line:#26323a;--text:#e7edf0;--muted:#8c9ba3;--accent:#78d5b5}}*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--text);font:15px/1.6 ui-monospace,SFMono-Regular,Menlo,monospace}}main{{max-width:1080px;margin:auto;padding:48px 22px 72px}}header{{border-top:1px solid var(--accent);padding-top:18px}}h1{{font-size:clamp(2.1rem,7vw,4.6rem);letter-spacing:.08em;margin:.1em 0}}h2{{font-size:1rem;text-transform:uppercase;letter-spacing:.12em;color:var(--accent);margin-top:36px}}.muted{{color:var(--muted)}}.count{{font-size:4rem;color:var(--accent)}}table{{width:100%;border-collapse:collapse}}th,td{{text-align:left;padding:11px;border-bottom:1px solid var(--line)}}th{{color:var(--muted);font-weight:400}}.ok{{color:var(--accent)}}ul{{list-style:none;padding:0;border:1px solid var(--line)}}li{{display:flex;justify-content:space-between;gap:20px;padding:12px 15px;border-bottom:1px solid var(--line)}}li:last-child{{border:0}}strong{{color:var(--accent);font-weight:400}}.notice{{border-left:3px solid var(--accent);padding:12px 16px;background:var(--panel)}}@media(max-width:660px){{table{{font-size:.76rem}}td:nth-child(3),th:nth-child(3){{display:none}}}}</style></head><body><main>
<header><div class="muted">CIVIL DEFENSIVE SENSING / REPRODUCIBILITY GATE</div><h1>INTEGRITY</h1><div class="count">{results['projects_verified']:02d}</div><p>Independent modules passed the shared evidence and interface contracts.</p></header>
<section><h2>Projects</h2><table><thead><tr><th>Project</th><th>Version</th><th>Evidence</th><th>Status</th></tr></thead><tbody>{rows}</tbody></table></section>
<section><h2>Contracts</h2><ul>{contract_rows}</ul></section>
<section><h2>Boundary</h2><p class="notice">Synthetic evidence remains synthetic. This gate verifies files, partitions, metric bounds and anonymous interfaces. It does not establish field performance.</p></section>
</main></body></html>"""


def main() -> None:
    results = run_validation()
    ROOT.joinpath("validation.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    report = markdown_report(results)
    ROOT.joinpath("results.md").write_text(report, encoding="utf-8")
    ROOT.joinpath("index.html").write_text(dashboard(results), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()

