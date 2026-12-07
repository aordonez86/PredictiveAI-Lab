"""Offline verification of synthetic civil-service bulletins."""
from __future__ import annotations

import argparse
import json
import random
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent


@dataclass(frozen=True)
class Bulletin:
    id: str
    period: str
    service: str
    status: str
    text: str
    source: str


def tokens(text: str) -> set[str]:
    return set(re.findall(r"\w+", text.casefold()))


def similarity(a: str, b: str) -> float:
    left, right = tokens(a), tokens(b)
    return len(left & right) / len(left | right) if left | right else 0.0


def compare(a: Bulletin, b: Bulletin, threshold: float) -> str:
    if (a.period, a.service) != (b.period, b.service):
        return "unrelated"
    if a.status != b.status:
        return "review"
    if similarity(a.text, b.text) >= threshold:
        return "duplicate_candidate"
    return "review"


def generate(seed: int, count: int) -> list[tuple[Bulletin, Bulletin, str]]:
    rng = random.Random(seed)
    pairs = []
    services = ["water", "library", "waste", "community centre"]
    for i in range(count):
        service = rng.choice(services)
        period = f"exercise-{i:04d}"
        status = rng.choice(["open", "paused"])
        original = f"{service} service status {status} during scheduled maintenance"
        kind = rng.choice(["duplicate_candidate", "review", "unrelated"])
        other_service, other_period, other_status = service, period, status
        if kind == "duplicate_candidate":
            variant = rng.choice([original, f"notice {original}", f"{original} bulletin", f"maintenance update: {service} remains {status}", f"{service}: {status}"])
        elif kind == "review":
            if rng.random() < 0.6:
                other_status = "paused" if status == "open" else "open"
                variant = f"{service} service status {other_status} during scheduled maintenance"
            else:
                variant = f"{service} service status {status} during an unrelated inspection"
        else:
            other_period = period + "-other"
            variant = original
        pairs.append((
            Bulletin(f"{period}-a", period, service, status, original, "Synthetic source A"),
            Bulletin(f"{period}-b", other_period, other_service, other_status, variant, "Synthetic source B"),
            kind,
        ))
    return pairs


def evaluate(pairs, threshold):
    if not pairs or not 0 <= threshold <= 1:
        raise ValueError("Evaluation requires pairs and a threshold in [0, 1]")
    counts = Counter((label, compare(a, b, threshold)) for a, b, label in pairs)
    labels = ["duplicate_candidate", "review", "unrelated"]
    matrix = [[counts[(actual, predicted)] for predicted in labels] for actual in labels]
    total = len(pairs)
    return {"labels": labels, "matrix": matrix, "n": total,
            "accuracy": sum(matrix[i][i] for i in range(len(labels))) / total}


def run():
    calibration = generate(11, 150)
    threshold = max([0.5, 0.65, 0.8, 0.95],
                    key=lambda t: evaluate(calibration, t)["accuracy"])
    holdout = generate(27, 300)
    report = evaluate(holdout, threshold)
    report["threshold"] = threshold
    report["baseline_accuracy"] = sum(
        label == ("unrelated" if (a.period, a.service) != (b.period, b.service) else
                  "review" if a.status != b.status else "duplicate_candidate")
        for a, b, label in holdout
    ) / len(holdout)
    report["examples"] = [
        {"left": asdict(a), "right": asdict(b), "expected": label,
         "decision": compare(a, b, threshold), "similarity": similarity(a.text, b.text)}
        for a, b, label in holdout[:24]
    ]
    report["dataset"] = "Synthetic civil-service notices; no live alerts"
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "public" / "report.json")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(run(), indent=2) + "\n", encoding="utf-8")
    print(f"Report written to {args.output}")
