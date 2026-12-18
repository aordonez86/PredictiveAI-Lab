"""Generate VIGIA's frozen evaluation and accessible static dashboard."""

from __future__ import annotations

import html
import json
from pathlib import Path

from vigia import run_benchmark


ROOT = Path(__file__).resolve().parent


def markdown_report(results: dict[str, object]) -> str:
    lines = [
        "| Policy | False alerts/1,000 | Misses/1,000 | Review rate | Auto coverage | Alert precision |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for policy in results["policies"]:
        lines.append(
            f"| {policy['policy']} | {policy['automated_false_alerts_per_1000']:.3f} "
            f"| {policy['automated_misses_per_1000']:.3f} "
            f"| {policy['review_rate']:.3f} | {policy['automated_coverage']:.3f} "
            f"| {policy['alert_precision']:.3f} |"
        )
    return "\n".join(lines) + "\n"


def dashboard(results: dict[str, object]) -> str:
    rows = "".join(
        "<tr>"
        f"<th scope='row'>{html.escape(policy['policy'])}</th>"
        f"<td>{policy['automated_false_alerts_per_1000']:.1f}</td>"
        f"<td>{policy['automated_misses_per_1000']:.1f}</td>"
        f"<td>{policy['review_rate']:.1%}</td>"
        f"<td>{policy['alert_precision']:.1%}</td>"
        "</tr>"
        for policy in results["policies"]
    )
    thresholds = results["review_thresholds"]
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VIGIA sensor fusion</title>
<style>
:root{{--bg:#080c0e;--ink:#d9e3e1;--muted:#879490;--line:#2a3639;--signal:#78d6bb;--review:#e4bc68}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace}}
main{{width:min(1000px,92vw);margin:5rem auto}}h1{{font-size:clamp(2.2rem,7vw,5rem);letter-spacing:.09em;margin:.2rem 0}}.eyebrow{{color:var(--signal);letter-spacing:.14em;text-transform:uppercase}}
section{{border-top:1px solid var(--line);padding:2rem 0;margin-top:2rem}}table{{width:100%;border-collapse:collapse}}th,td{{padding:.85rem .4rem;text-align:right;border-bottom:1px solid var(--line)}}th:first-child{{text-align:left}}
.rule{{display:grid;grid-template-columns:1fr 1fr 1fr;margin:2rem 0;border:1px solid var(--line)}}.rule span{{padding:1rem;text-align:center}}.clear{{color:var(--signal)}}.review{{color:var(--review);border-inline:1px solid var(--line)}}.notice{{color:var(--review);max-width:75ch}}
@media(max-width:650px){{main{{margin:2rem auto}}table{{font-size:.74rem}}.rule{{grid-template-columns:1fr}}.review{{border:0;border-block:1px solid var(--line)}}}}
</style><main>
<p class="eyebrow">Human-supervised defensive sensing</p><h1>VIGIA</h1>
<p>Calibrated fusion of anonymous synthetic radar, acoustic and optical event scores.</p>
<section><h2>Decision policy</h2><div class="rule"><span class="clear">CLEAR ≤ {thresholds['clear_at_or_below']:.2f}</span><span class="review">HUMAN REVIEW</span><span>ALERT ≥ {thresholds['alert_at_or_above']:.2f}</span></div></section>
<section><h2>Held-out paired comparison</h2><div style="overflow:auto"><table><thead><tr><th>Policy</th><th>False alerts/1,000</th><th>Misses/1,000</th><th>Review rate</th><th>Alert precision</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>Evidence boundary</h2><p class="notice">The benchmark contains synthetic, event-level scores without coordinates or identities. Human review is unresolved in the reported metrics. Results do not establish field performance or authorize an operational response.</p></section>
</main></html>"""


def main() -> None:
    results = run_benchmark()
    ROOT.joinpath("results.json").write_text(
        json.dumps(results, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    report = markdown_report(results)
    ROOT.joinpath("results.md").write_text(report, encoding="utf-8")
    ROOT.joinpath("index.html").write_text(dashboard(results), encoding="utf-8")
    print(report)


if __name__ == "__main__":
    main()
