"""Generate the frozen PULSEGUARD benchmark and static report."""

from __future__ import annotations

import html
import json
from pathlib import Path

from pulseguard import run_benchmark


ROOT = Path(__file__).resolve().parent


def markdown_report(results: dict[str, object]) -> str:
    lines = [
        "| Detector | Detection rate | Median delay | False crossings/1,000 pre-change samples |",
        "| --- | ---: | ---: | ---: |",
    ]
    for detector in results["detectors"]:
        lines.append(
            f"| {detector['detector']} | {detector['detection_rate']:.3f} "
            f"| {detector['median_detection_delay_samples']} "
            f"| {detector['false_alarm_crossings_per_1000_prechange_samples']:.3f} |"
        )
    return "\n".join(lines) + "\n"


def dashboard(results: dict[str, object]) -> str:
    rows = "".join(
        "<tr>"
        f"<th scope='row'>{html.escape(detector['detector'])}</th>"
        f"<td>{detector['detection_rate']:.1%}</td>"
        f"<td>{detector['median_detection_delay_samples']}</td>"
        f"<td>{detector['false_alarm_crossings_per_1000_prechange_samples']:.3f}</td>"
        "</tr>"
        for detector in results["detectors"]
    )
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>PULSEGUARD sensor health</title><style>
:root{{--bg:#080c0e;--ink:#d9e3e1;--muted:#879490;--line:#2a3639;--signal:#78d6bb;--warn:#e4bc68}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace}}main{{width:min(980px,92vw);margin:5rem auto}}
h1{{font-size:clamp(2rem,7vw,4.7rem);letter-spacing:.08em;margin:.2rem 0}}.eyebrow{{color:var(--signal);letter-spacing:.14em;text-transform:uppercase}}section{{border-top:1px solid var(--line);padding:2rem 0;margin-top:2rem}}
table{{width:100%;border-collapse:collapse}}th,td{{padding:.85rem .4rem;text-align:right;border-bottom:1px solid var(--line)}}th:first-child{{text-align:left}}.notice{{color:var(--warn);max-width:75ch}}
@media(max-width:650px){{main{{margin:2rem auto}}table{{font-size:.73rem}}}}
</style><main><p class="eyebrow">Preventive maintenance / synthetic telemetry</p><h1>PULSEGUARD</h1>
<p>Change-detection benchmark for amplitude, noise, packet-loss and clock-health signals.</p>
<section><h2>Held-out scenario results</h2><div style="overflow:auto"><table><thead><tr><th>Detector</th><th>Detection rate</th><th>Median delay</th><th>False crossings/1,000</th></tr></thead><tbody>{rows}</tbody></table></div></section>
<section><h2>Evidence boundary</h2><p class="notice">Every stream and degradation is synthetic. Delay is measured in samples after a known simulated change. Thresholds require recalibration before use with any physical sensor.</p></section>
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
