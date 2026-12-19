"""Reproduce VESTA integrity and proof checks on synthetic events."""

from __future__ import annotations

import copy
import html
import json
from pathlib import Path

from vesta import (
    Checkpoint,
    MerkleLog,
    create_checkpoint,
    deterministic_demo_key,
    encode_proof,
    merkle_root,
    verify_checkpoint,
    verify_consistency,
    verify_inclusion,
)


ROOT = Path(__file__).parent
EVENTS_PATH = ROOT / "fixtures" / "synthetic_events.json"


def build_evaluation() -> dict:
    events = json.loads(EVENTS_PATH.read_text(encoding="utf-8"))
    log = MerkleLog()
    for event in events[:6]:
        log.append(event)
    first_key = deterministic_demo_key("2026-Q4")
    first_checkpoint = create_checkpoint(
        log, first_key, key_id="demo-2026-Q4", timestamp="2026-12-19T10:20:00Z"
    )
    old_root = log.root
    for event in events[6:]:
        log.append(event)
    second_key = deterministic_demo_key("2027-Q1")
    second_checkpoint = create_checkpoint(
        log, second_key, key_id="demo-2027-Q1", timestamp="2026-12-19T10:45:00Z"
    )
    keyring = {
        "demo-2026-Q4": first_key.public_key(),
        "demo-2027-Q1": second_key.public_key(),
    }

    proofs = [log.inclusion_proof(index) for index in range(log.tree_size)]
    inclusion_results = [
        verify_inclusion(event, index, log.tree_size, proofs[index], log.root)
        for index, event in enumerate(log.events)
    ]
    consistency = log.consistency_proof(6)
    consistency_valid = verify_consistency(6, log.tree_size, old_root, log.root, consistency)

    tampered = copy.deepcopy(events[3])
    tampered["payload"]["decision"] = "normal"
    tampered_inclusion_rejected = not verify_inclusion(
        tampered, 3, log.tree_size, proofs[3], log.root
    )
    changed_events = copy.deepcopy(events)
    changed_events[3] = tampered
    root_change_detected = merkle_root(changed_events) != log.root
    altered_checkpoint = Checkpoint(**{
        **second_checkpoint.__dict__, "root_hash": "00" * 32,
    })
    altered_checkpoint_rejected = not verify_checkpoint(altered_checkpoint, keyring)

    return {
        "project": "VESTA",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "tree": {
            "events": log.tree_size,
            "root_hash": log.root.hex(),
            "first_checkpoint_size": first_checkpoint.tree_size,
            "inclusion_proofs": [encode_proof(proof) for proof in proofs],
            "consistency_proof": encode_proof(consistency),
            "max_inclusion_proof_hashes": max(map(len, proofs)),
        },
        "checks": {
            "all_inclusion_proofs_valid": all(inclusion_results),
            "append_only_consistency_valid": consistency_valid,
            "first_checkpoint_signature_valid": verify_checkpoint(first_checkpoint, keyring),
            "rotated_checkpoint_signature_valid": verify_checkpoint(second_checkpoint, keyring),
            "tampered_event_rejected": tampered_inclusion_rejected,
            "tampered_root_changed": root_change_detected,
            "altered_checkpoint_rejected": altered_checkpoint_rejected,
        },
        "checkpoints": [first_checkpoint.__dict__, second_checkpoint.__dict__],
        "limitations": [
            "The deterministic demo signing keys are public and unsuitable for operational evidence.",
            "The log proves integrity relative to a trusted checkpoint, not event truth.",
            "Independent witnesses are needed to detect split views.",
            "The experiment uses synthetic anonymous events.",
        ],
    }


def render_markdown(result: dict) -> str:
    checks = result["checks"]
    lines = [
        "# VESTA synthetic integrity evaluation",
        "",
        "Evidence label: **synthetic**",
        "",
        "| Check | Result |",
        "| --- | --- |",
    ]
    for name, passed in checks.items():
        lines.append(f"| {name.replace('_', ' ')} | {'PASS' if passed else 'FAIL'} |")
    lines.extend([
        "",
        "## Tree evidence",
        "",
        f"- Events: {result['tree']['events']}",
        f"- Root: `{result['tree']['root_hash']}`",
        f"- Maximum inclusion proof length: {result['tree']['max_inclusion_proof_hashes']} hashes",
        f"- Consistency proof length: {len(result['tree']['consistency_proof'])} hashes",
        "",
        "The signed fixtures use public deterministic demonstration keys. Passing checks characterize this implementation and fixture only.",
    ])
    return "\n".join(lines) + "\n"


def render_html(result: dict) -> str:
    rows = "\n".join(
        f"<tr><td>{html.escape(name.replace('_', ' '))}</td><td class='pass'>{'PASS' if passed else 'FAIL'}</td></tr>"
        for name, passed in result["checks"].items()
    )
    tree = result["tree"]
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>VESTA · Integrity log</title><style>
:root{{--bg:#080a0b;--line:#29312f;--text:#dce2df;--muted:#89928e;--green:#73e39b;--amber:#d8b96f}}*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--text);font:14px/1.55 ui-monospace,SFMono-Regular,Menlo,monospace}}main{{max-width:980px;margin:auto;padding:44px 24px 64px}}
header{{border-bottom:1px solid var(--line);padding-bottom:22px;display:flex;justify-content:space-between;align-items:end}}h1{{margin:0;font-size:clamp(30px,7vw,64px);letter-spacing:-.07em}}h2{{font-size:13px;color:var(--green);letter-spacing:.12em;text-transform:uppercase;margin-top:38px}}
.kicker,.muted{{color:var(--muted)}}.metrics{{display:grid;grid-template-columns:repeat(3,1fr);border-bottom:1px solid var(--line)}}.metric{{padding:22px 8px 22px 0}}.metric b{{display:block;font-size:28px;font-weight:500}}.metric span{{font-size:11px;color:var(--muted)}}
table{{width:100%;border-collapse:collapse;border-top:1px solid var(--line)}}td{{padding:12px 8px;border-bottom:1px solid var(--line)}}.pass{{color:var(--green);text-align:right}}code{{overflow-wrap:anywhere;color:var(--amber)}}.warning{{border-left:2px solid var(--amber);padding-left:16px;color:var(--muted)}}
@media(max-width:640px){{header{{display:block}}.metrics{{grid-template-columns:1fr}}}}
</style></head><body><main><header><div><div class="kicker">APPEND-ONLY EVIDENCE / LOCAL VERIFICATION</div><h1>VESTA</h1></div><div class="pass">SYNTHETIC · VERIFIED</div></header>
<section class="metrics"><div class="metric"><b>{tree['events']}</b><span>EVENTS</span></div><div class="metric"><b>{tree['max_inclusion_proof_hashes']}</b><span>MAX PROOF HASHES</span></div><div class="metric"><b>{len(tree['consistency_proof'])}</b><span>CONSISTENCY HASHES</span></div></section>
<h2>Integrity checks</h2><table><tbody>{rows}</tbody></table><h2>Committed root</h2><code>{tree['root_hash']}</code>
<h2>Boundary</h2><p class="warning">Integrity is relative to a trusted checkpoint. The experiment does not establish event truth. Demonstration keys are public and must never protect operational evidence.</p>
</main></body></html>"""


def main() -> None:
    result = build_evaluation()
    (ROOT / "results.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    (ROOT / "results.md").write_text(render_markdown(result), encoding="utf-8")
    (ROOT / "index.html").write_text(render_html(result), encoding="utf-8")
    print(json.dumps(result["checks"], sort_keys=True))


if __name__ == "__main__":
    main()
