"""Synthetic PNT integrity monitoring for civil, human-reviewed systems."""

from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Sequence


SCENARIOS = {
    "nominal",
    "single_constellation_bias",
    "common_step",
    "gradual_common_drift",
    "limited_constellation",
    "multipath_burst",
}


@dataclass(frozen=True)
class ConstellationFix:
    constellation: str
    x_m: float
    y_m: float
    uncertainty_m: float


@dataclass(frozen=True)
class PntObservation:
    scenario: str
    sequence: int
    time_s: float
    fixes: tuple[ConstellationFix, ...]
    inertial_dx_m: float
    inertial_dy_m: float
    fault_active: bool
    expected_decision: str
    fault_kind: str
    evidence_label: str = "synthetic"


@dataclass(frozen=True)
class IntegrityDecision:
    decision: str
    reasons: tuple[str, ...]
    consensus_x_m: float | None
    consensus_y_m: float | None
    constellation_spread_m: float | None
    innovation_m: float | None
    cusum_score: float


def _true_position(time_s: float) -> tuple[float, float]:
    return (
        0.42 * time_s + 18.0 * math.sin(time_s / 64.0),
        0.19 * time_s + 11.0 * math.sin(time_s / 91.0),
    )


def generate_scenario(
    scenario: str,
    *,
    seed: int,
    samples: int = 520,
    fault_start: int = 240,
) -> list[PntObservation]:
    if scenario not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario}")
    if samples <= fault_start + 80:
        raise ValueError("scenario must extend at least 80 samples after fault start")
    rng = random.Random(seed)
    observations: list[PntObservation] = []
    previous_true = _true_position(0.0)
    constellations = ("GPS", "GALILEO", "BEIDOU")
    for sequence in range(samples):
        true_x, true_y = _true_position(float(sequence))
        inertial_dx = true_x - previous_true[0] + rng.gauss(0.0, 0.18)
        inertial_dy = true_y - previous_true[1] + rng.gauss(0.0, 0.18)
        previous_true = (true_x, true_y)
        active = False
        expected = "accept"
        fault_kind = "none"
        selected_constellations = list(constellations)

        if scenario == "single_constellation_bias" and sequence >= fault_start:
            active, expected, fault_kind = True, "review", "constellation_disagreement"
        elif scenario == "common_step" and sequence >= fault_start:
            active, expected, fault_kind = True, "review", "common_position_step"
        elif scenario == "gradual_common_drift" and sequence >= fault_start:
            active, expected, fault_kind = True, "review", "gradual_common_drift"
        elif scenario == "limited_constellation" and fault_start <= sequence < fault_start + 65:
            active, expected, fault_kind = True, "unknown", "insufficient_constellations"
            selected_constellations = ["GPS"]
        elif scenario == "multipath_burst" and fault_start <= sequence < fault_start + 32:
            active, expected, fault_kind = True, "review", "constellation_disagreement"

        fixes: list[ConstellationFix] = []
        for constellation in selected_constellations:
            x_m = true_x + rng.gauss(0.0, 1.8)
            y_m = true_y + rng.gauss(0.0, 1.8)
            if scenario == "single_constellation_bias" and active and constellation == "GPS":
                x_m += 68.0
                y_m -= 35.0
            elif scenario == "common_step" and active:
                x_m += 72.0
                y_m += 48.0
            elif scenario == "gradual_common_drift" and active:
                drift = 0.36 * (sequence - fault_start + 1)
                x_m += drift
                y_m += 0.55 * drift
            elif scenario == "multipath_burst" and active and constellation == "GALILEO":
                x_m -= 52.0
                y_m += 61.0
            fixes.append(ConstellationFix(constellation, x_m, y_m, 3.5))

        observations.append(PntObservation(
            scenario=scenario,
            sequence=sequence,
            time_s=float(sequence),
            fixes=tuple(fixes),
            inertial_dx_m=inertial_dx,
            inertial_dy_m=inertial_dy,
            fault_active=active,
            expected_decision=expected,
            fault_kind=fault_kind,
        ))
    return observations


def validate_observation(observation: PntObservation) -> None:
    if observation.scenario not in SCENARIOS:
        raise ValueError("unsupported PNT scenario")
    if observation.evidence_label != "synthetic":
        raise ValueError("the committed benchmark accepts synthetic evidence only")
    if observation.sequence < 0 or not math.isfinite(observation.time_s):
        raise ValueError("invalid sequence or time")
    if not all(math.isfinite(value) for value in (observation.inertial_dx_m, observation.inertial_dy_m)):
        raise ValueError("inertial increments must be finite")
    names = [fix.constellation for fix in observation.fixes]
    if len(names) != len(set(names)):
        raise ValueError("duplicate constellation fixes")
    for fix in observation.fixes:
        if not fix.constellation or not all(math.isfinite(value) for value in (fix.x_m, fix.y_m, fix.uncertainty_m)):
            raise ValueError("invalid constellation fix")
        if fix.uncertainty_m <= 0:
            raise ValueError("uncertainty must be positive")


class PntIntegrityMonitor:
    def __init__(
        self,
        *,
        minimum_constellations: int = 2,
        spread_limit_m: float = 24.0,
        innovation_limit_m: float = 18.0,
        cusum_allowance: float = 1.8,
        cusum_limit: float = 10.0,
    ) -> None:
        self.minimum_constellations = minimum_constellations
        self.spread_limit_m = spread_limit_m
        self.innovation_limit_m = innovation_limit_m
        self.cusum_allowance = cusum_allowance
        self.cusum_limit = cusum_limit
        self.predicted_x_m: float | None = None
        self.predicted_y_m: float | None = None
        self.cusum_score = 0.0
        self.last_sequence: int | None = None

    def update(self, observation: PntObservation) -> IntegrityDecision:
        validate_observation(observation)
        if self.last_sequence is not None and observation.sequence <= self.last_sequence:
            return IntegrityDecision("review", ("replay_or_reorder",), None, None, None, None, self.cusum_score)
        self.last_sequence = observation.sequence

        if self.predicted_x_m is not None:
            self.predicted_x_m += observation.inertial_dx_m
            self.predicted_y_m += observation.inertial_dy_m

        if len(observation.fixes) < self.minimum_constellations:
            return IntegrityDecision(
                "unknown", ("insufficient_constellations",), None, None, None, None, self.cusum_score
            )

        consensus_x = float(statistics.median(fix.x_m for fix in observation.fixes))
        consensus_y = float(statistics.median(fix.y_m for fix in observation.fixes))
        spread = max(
            math.hypot(fix.x_m - consensus_x, fix.y_m - consensus_y)
            for fix in observation.fixes
        )
        uncertainty = float(statistics.median(fix.uncertainty_m for fix in observation.fixes))
        if self.predicted_x_m is None:
            if spread > self.spread_limit_m:
                return IntegrityDecision(
                    "review", ("constellation_disagreement",),
                    consensus_x, consensus_y, spread, None, self.cusum_score,
                )
            self.predicted_x_m, self.predicted_y_m = consensus_x, consensus_y
            return IntegrityDecision("accept", (), consensus_x, consensus_y, spread, 0.0, self.cusum_score)

        innovation = math.hypot(consensus_x - self.predicted_x_m, consensus_y - self.predicted_y_m)
        normalized_innovation = innovation / max(uncertainty, 1.0)
        reasons: list[str] = []
        if spread > self.spread_limit_m:
            reasons.append("constellation_disagreement")
        else:
            self.cusum_score = max(0.0, self.cusum_score + normalized_innovation - self.cusum_allowance)
            if innovation > self.innovation_limit_m:
                reasons.append("inertial_position_inconsistency")
            if self.cusum_score > self.cusum_limit:
                reasons.append("persistent_innovation")
        if reasons:
            return IntegrityDecision(
                "review", tuple(reasons), consensus_x, consensus_y, spread, innovation, self.cusum_score
            )

        self.cusum_score *= 0.35
        return IntegrityDecision("accept", (), consensus_x, consensus_y, spread, innovation, self.cusum_score)


class SingleGpsBaseline:
    """A simple comparator that trusts one GPS fix and checks only displacement."""

    def __init__(self, innovation_limit_m: float = 25.0) -> None:
        self.predicted_x_m: float | None = None
        self.predicted_y_m: float | None = None
        self.innovation_limit_m = innovation_limit_m

    def update(self, observation: PntObservation) -> str:
        if self.predicted_x_m is not None:
            self.predicted_x_m += observation.inertial_dx_m
            self.predicted_y_m += observation.inertial_dy_m
        gps = next((fix for fix in observation.fixes if fix.constellation == "GPS"), None)
        if gps is None:
            return "unknown"
        if self.predicted_x_m is None:
            self.predicted_x_m, self.predicted_y_m = gps.x_m, gps.y_m
            return "accept"
        innovation = math.hypot(gps.x_m - self.predicted_x_m, gps.y_m - self.predicted_y_m)
        if innovation > self.innovation_limit_m:
            return "review"
        self.predicted_x_m, self.predicted_y_m = gps.x_m, gps.y_m
        return "accept"


def _metrics(expected: Sequence[str], predicted: Sequence[str]) -> dict[str, float | int]:
    accuracy = sum(left == right for left, right in zip(expected, predicted)) / len(expected)
    review_truth = [item == "review" for item in expected]
    review_pred = [item == "review" for item in predicted]
    tp = sum(left and right for left, right in zip(review_truth, review_pred))
    fp = sum(not left and right for left, right in zip(review_truth, review_pred))
    fn = sum(left and not right for left, right in zip(review_truth, review_pred))
    unknown_truth = [item == "unknown" for item in expected]
    unknown_pred = [item == "unknown" for item in predicted]
    unknown_correct = sum(left and right for left, right in zip(unknown_truth, unknown_pred))
    return {
        "accuracy": round(accuracy, 6),
        "review_precision": round(tp / (tp + fp), 6) if tp + fp else 1.0,
        "review_recall": round(tp / (tp + fn), 6) if tp + fn else 1.0,
        "unknown_recall": round(unknown_correct / sum(unknown_truth), 6) if any(unknown_truth) else 1.0,
        "errors": sum(left != right for left, right in zip(expected, predicted)),
    }


def evaluate_scenario(observations: Sequence[PntObservation]) -> dict[str, Any]:
    monitor = PntIntegrityMonitor()
    baseline = SingleGpsBaseline()
    robust_decisions = [monitor.update(item) for item in observations]
    baseline_decisions = [baseline.update(item) for item in observations]
    expected = [item.expected_decision for item in observations]
    first_fault = next((index for index, item in enumerate(observations) if item.fault_active), None)

    def detection_delay(predicted: Sequence[str]) -> int | None:
        if first_fault is None or observations[first_fault].expected_decision != "review":
            return None
        detected = next((index for index in range(first_fault, len(predicted)) if predicted[index] == "review"), None)
        return None if detected is None else detected - first_fault

    return {
        "scenario": observations[0].scenario,
        "samples": len(observations),
        "fault_samples": sum(item.fault_active for item in observations),
        "expected_review_samples": sum(item.expected_decision == "review" for item in observations),
        "expected_unknown_samples": sum(item.expected_decision == "unknown" for item in observations),
        "monitor": {
            **_metrics(expected, [item.decision for item in robust_decisions]),
            "detection_delay_samples": detection_delay([item.decision for item in robust_decisions]),
        },
        "single_gps_baseline": {
            **_metrics(expected, baseline_decisions),
            "detection_delay_samples": detection_delay(baseline_decisions),
        },
    }


def evaluate(*, seed: int = 20261220) -> dict[str, Any]:
    results = [
        evaluate_scenario(generate_scenario(scenario, seed=seed + index * 1000))
        for index, scenario in enumerate(sorted(SCENARIOS))
    ]
    total = sum(item["samples"] for item in results)
    monitor_errors = sum(item["monitor"]["errors"] for item in results)
    baseline_errors = sum(item["single_gps_baseline"]["errors"] for item in results)
    return {
        "project": "ATLAS",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "summary": {
            "scenarios": len(results),
            "samples": total,
            "monitor_accuracy": round(1 - monitor_errors / total, 6),
            "baseline_accuracy": round(1 - baseline_errors / total, 6),
            "monitor_errors": monitor_errors,
            "baseline_errors": baseline_errors,
        },
        "scenario_results": results,
        "data_contract": {
            "benchmark": "synthetic only",
            "rinex_adapter": "local metadata and availability QC only",
            "live_navigation_output": False,
            "autonomous_control": False,
        },
        "limitations": [
            "All benchmark positions, trajectories and faults are synthetic.",
            "The local Cartesian model is not a complete GNSS measurement or RAIM implementation.",
            "Fault labels describe injected inconsistencies and do not attribute intent or cause.",
            "The monitor is not calibrated or certified for navigation or safety-of-life use.",
        ],
    }


def main() -> None:
    output = Path("atlas-report.json")
    output.write_text(json.dumps(evaluate(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
