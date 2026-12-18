"""Run the frozen SPECTRA benchmark and render its static report."""

from __future__ import annotations

import html
import json
from pathlib import Path

from spectra import run_benchmark


ROOT = Path(__file__).resolve().parent


def markdown_report(results: dict[str, object]) -> str:
    rows = [
        "| Detector | Pd | False alarms/frame | Unmatched detections/eligible cell | Pd at 5 dB | Pd at 9 dB | Pd at 13 dB |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for result in results["detectors"]:
        snr = result["detection_probability_by_snr_db"]
        rows.append(
            f"| {result['detector']} | {result['probability_of_detection']:.3f} "
            f"| {result['false_alarms_per_frame']:.3f} "
            f"| {result['unmatched_detection_rate_per_eligible_cell']:.5f} "
            f"| {snr['5']:.3f} | {snr['9']:.3f} | {snr['13']:.3f} |"
        )
    return "\n".join(rows) + "\n"


def dashboard(results: dict[str, object]) -> str:
    detectors = results["detectors"]
    table_rows = "".join(
        "<tr>"
        f"<th scope='row'>{html.escape(result['detector'])}</th>"
        f"<td>{result['probability_of_detection']:.3f}</td>"
        f"<td>{result['false_alarms_per_frame']:.3f}</td>"
        f"<td>{result['unmatched_detection_rate_per_eligible_cell']:.5f}</td>"
        "</tr>"
        for result in detectors
    )
    bars = "".join(
        "<div class='bar-row'>"
        f"<span>{html.escape(result['detector'])}</span>"
        "<div class='track'>"
        f"<div class='bar' style='width:{100 * result['probability_of_detection']:.1f}%'></div>"
        "</div>"
        f"<strong>{result['probability_of_detection']:.1%}</strong>"
        "</div>"
        for result in detectors
    )
    return f"""<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>SPECTRA synthetic benchmark</title>
<style>
:root{{--bg:#080c0e;--ink:#d7e2df;--muted:#82908d;--line:#283438;--signal:#78d6bb;--warn:#e2b866}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 ui-monospace,SFMono-Regular,Consolas,monospace}}
main{{width:min(960px,92vw);margin:5rem auto}} h1{{font-size:clamp(2rem,6vw,4.5rem);letter-spacing:.08em;margin:.2rem 0}}
.eyebrow,.meta{{color:var(--signal);letter-spacing:.12em;text-transform:uppercase}} .meta{{color:var(--muted);font-size:.8rem}}
section{{border-top:1px solid var(--line);padding:2rem 0;margin-top:2rem}} table{{width:100%;border-collapse:collapse}}
th,td{{padding:.8rem .4rem;border-bottom:1px solid var(--line);text-align:right}} th:first-child{{text-align:left}}
.bar-row{{display:grid;grid-template-columns:7rem 1fr 5rem;gap:1rem;align-items:center;margin:1rem 0}} .track{{height:8px;background:#172125}}
.bar{{height:100%;background:var(--signal)}} strong{{text-align:right}} .notice{{color:var(--warn);max-width:70ch}} a{{color:var(--signal)}}
@media(max-width:600px){{main{{margin:2rem auto}}.bar-row{{grid-template-columns:1fr}}table{{font-size:.78rem}}}}
</style>
<main>
<p class="eyebrow">Defensive sensing research / synthetic evidence</p>
<h1>SPECTRA</h1>
<p>Range-Doppler detection benchmark with independently seeded calibration and test scenes.</p>
<p class="meta">{results['calibration_frames']} calibration frames · {results['test_frames']} test frames · target cell Pfa {results['target_cell_false_alarm_rate']}</p>
<section aria-labelledby="pd-title"><h2 id="pd-title">Probability of detection</h2>{bars}</section>
<section aria-labelledby="table-title"><h2 id="table-title">Held-out results</h2><div style="overflow:auto"><table><thead><tr><th>Detector</th><th>Pd</th><th>False alarms/frame</th><th>Unmatched detections/cell</th></tr></thead><tbody>{table_rows}</tbody></table></div></section>
<section><h2>Evidence boundary</h2><p class="notice">All scenes are synthetic. These measurements establish software behavior on the frozen generator. They do not establish field performance, object identity, intent, coverage, or deployment readiness.</p></section>
</main>
</html>
"""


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
