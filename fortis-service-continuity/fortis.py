"""Reproducible staffing experiment for fictional civil assistance desks."""
from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SERVICES = ("Housing information", "Assistance registration", "Document replacement")
DAYS = 10
RESERVE = 6
BASE_STAFF = (5, 5, 4)
PRODUCTIVITY = (7, 6, 8)
DEMAND = (39, 40, 34)
Allocation = tuple[int, int, int]


@dataclass(frozen=True)
class Scenario:
    arrivals: tuple[tuple[int, ...], ...]
    staff: tuple[tuple[int, ...], ...]
    severity: str


def generate(seed: int, count: int, stress: bool = False) -> list[Scenario]:
    """Synthetic demand and attendance; common daily shocks induce correlation."""
    rng = random.Random(seed)
    scenarios = []
    for _ in range(count):
        severity = rng.choices(["moderate", "high"], weights=[3, 7] if stress else [7, 3])[0]
        arrivals, staff = [], []
        amplitude = 0.75 if severity == "high" else 0.35
        for day in range(DAYS):
            shock = amplitude * math.exp(-day / 4) + rng.gauss(0, 0.09)
            arrivals.append(tuple(max(0, round(base * (1 + shock) + rng.gauss(0, 5)))
                                  for base in DEMAND))
            absence = min(0.65, max(0, 0.06 + shock * 0.16))
            staff.append(tuple(sum(rng.random() >= absence for _ in range(n))
                               for n in BASE_STAFF))
        scenarios.append(Scenario(tuple(arrivals), tuple(staff), severity))
    return scenarios


def allocations() -> list[Allocation]:
    return [a for a in itertools.product(range(RESERVE + 1), repeat=3) if sum(a) == RESERVE]


def simulate(scenario: Scenario, allocation: Allocation) -> dict:
    if len(allocation) != len(SERVICES) or any(type(n) is not int or n < 0 for n in allocation) or sum(allocation) != RESERVE:
        raise ValueError("Allocate exactly six nonnegative integer reserve shifts.")
    backlog = [0, 0, 0]
    person_days = [0, 0, 0]
    served = [0, 0, 0]
    history = []
    for arrivals, staff in zip(scenario.arrivals, scenario.staff, strict=True):
        for i in range(len(SERVICES)):
            pending = backlog[i] + arrivals[i]
            capacity = (staff[i] + allocation[i]) * PRODUCTIVITY[i]
            completed = min(pending, capacity)
            served[i] += completed
            backlog[i] = pending - completed
            person_days[i] += backlog[i]
        history.append(backlog.copy())
    total = sum(map(sum, scenario.arrivals))
    return {"loss": sum(person_days), "served": sum(served), "demand": total,
            "final_backlog": sum(backlog), "service_loss": person_days, "history": history}


def cvar(values: list[int], alpha: float = 0.9) -> float:
    """Empirical expected shortfall with fractional mass at the tail boundary."""
    if not values or not 0 <= alpha < 1:
        raise ValueError("CVaR requires observations and 0 <= alpha < 1.")
    ordered = sorted(values, reverse=True)
    mass = (1 - alpha) * len(ordered)
    whole = int(mass)
    partial = mass - whole
    return (sum(ordered[:whole]) + (partial * ordered[whole] if whole < len(ordered) else 0)) / mass


def metrics(results: list[dict]) -> dict:
    if not results or sum(r["demand"] for r in results) <= 0:
        raise ValueError("Metrics require positive aggregate demand")
    losses = [r["loss"] for r in results]
    return {"mean_loss": statistics.mean(losses), "cvar90": cvar(losses),
            "served_pct": 100 * sum(r["served"] for r in results) / sum(r["demand"] for r in results),
            "mean_final_backlog": statistics.mean(r["final_backlog"] for r in results),
            "mean_by_service": [statistics.mean(r["service_loss"][i] for r in results)
                                for i in range(3)]}


def evaluate(policies: dict, scenarios: list[Scenario]) -> dict:
    trial = {name: [simulate(s, a) for s in scenarios] for name, a in policies.items()}
    output = {}
    for name, results in trial.items():
        m = metrics(results)
        differences = [base["loss"] - current["loss"]
                       for base, current in zip(trial["equal"], results, strict=True)]
        rng = random.Random(92)
        boot = sorted(statistics.mean(rng.choices(differences, k=len(differences))) for _ in range(500))
        m["mean_improvement"] = statistics.mean(differences)
        m["bootstrap_interval"] = [boot[12], boot[487]]
        output[name] = m
    return output


def run() -> dict:
    calibration = generate(42, 600)
    candidates = []
    for a in allocations():
        m = metrics([simulate(s, a) for s in calibration])
        candidates.append({"allocation": a, "mean_loss": m["mean_loss"], "cvar90": m["cvar90"]})
    expected = min(candidates, key=lambda x: (x["mean_loss"], x["cvar90"], x["allocation"]))
    robust = min(candidates, key=lambda x: (x["cvar90"], x["mean_loss"], x["allocation"]))
    policies = {"equal": (2, 2, 2), "expected": expected["allocation"], "robust": robust["allocation"]}
    normal, stress = generate(71, 1000), generate(83, 1000, stress=True)
    return {"synthetic": True, "services": SERVICES, "days": DAYS, "reserve": RESERVE,
            "calibration_n": len(calibration), "evaluation_n": len(normal),
            "policies": policies, "candidates": candidates,
            "evaluation": {"standard": evaluate(policies, normal), "stress": evaluate(policies, stress)},
            "example": {"severity": stress[0].severity,
                        "histories": {k: simulate(stress[0], a)["history"] for k, a in policies.items()}}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "public/report.json")
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(run(), indent=2) + "\n", encoding="utf-8")
    print(f"Report: {args.output}")
