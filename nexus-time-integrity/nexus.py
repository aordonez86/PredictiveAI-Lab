"""Robust time-integrity monitoring for synthetic civil sensor networks."""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from collections import deque
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence


SCENARIOS = {"nominal", "drift", "jump", "replay", "reference_degradation"}


@dataclass(frozen=True)
class TimeObservation:
    scenario: str
    sensor_id: str
    sequence: int
    source_time_s: float
    received_time_s: float
    references_s: tuple[float, float, float]
    fault_kind: str
    fault_active: bool
    fault_start: int | None
    evidence_label: str = "synthetic"


@dataclass(frozen=True)
class TimeDecision:
    sequence: int
    alerts: tuple[str, ...]
    decision: str
    reference_time_s: float
    reference_spread_s: float
    estimated_drift_ppm: float | None
    residual_s: float | None
    corrected_time_s: float | None


def median(values: Iterable[float]) -> float:
    return float(statistics.median(values))


def robust_affine_fit(points: Sequence[tuple[float, float]]) -> tuple[float, float]:
    """Fit y = slope*x + intercept with a deterministic Theil-Sen estimator."""

    if len(points) < 2:
        raise ValueError("at least two points are required")
    slopes: list[float] = []
    for left in range(len(points) - 1):
        x_left, y_left = points[left]
        for right in range(left + 1, len(points)):
            x_right, y_right = points[right]
            delta = x_right - x_left
            if abs(delta) > 1e-12:
                slopes.append((y_right - y_left) / delta)
    if not slopes:
        raise ValueError("reference times must not all be equal")
    slope = median(slopes)
    intercept = median(y - slope * x for x, y in points)
    return slope, intercept


def validate_observation(observation: TimeObservation) -> None:
    if observation.scenario not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {observation.scenario}")
    if observation.evidence_label != "synthetic":
        raise ValueError("the committed monitor accepts synthetic evidence only")
    if len(observation.references_s) != 3:
        raise ValueError("exactly three reference times are required")
    values = (
        observation.source_time_s,
        observation.received_time_s,
        *observation.references_s,
    )
    if not all(math.isfinite(value) for value in values):
        raise ValueError("time observations must be finite")


class RobustTimeMonitor:
    def __init__(
        self,
        *,
        calibration_samples: int = 60,
        window_size: int = 80,
        drift_limit_ppm: float = 80.0,
        jump_limit_s: float = 0.12,
        reference_spread_limit_s: float = 0.05,
    ) -> None:
        if calibration_samples < 10 or window_size < calibration_samples:
            raise ValueError("window_size must cover the calibration period")
        self.calibration_samples = calibration_samples
        self.drift_limit_ppm = drift_limit_ppm
        self.jump_limit_s = jump_limit_s
        self.reference_spread_limit_s = reference_spread_limit_s
        self.history: deque[tuple[float, float]] = deque(maxlen=window_size)
        self.last_sequence: int | None = None
        self.last_source_time: float | None = None

    def update(self, observation: TimeObservation) -> TimeDecision:
        validate_observation(observation)
        reference = median(observation.references_s)
        spread = max(observation.references_s) - min(observation.references_s)
        alerts: list[str] = []

        replay = (
            self.last_sequence is not None
            and (observation.sequence <= self.last_sequence or observation.source_time_s <= self.last_source_time)
        )
        if replay:
            alerts.append("replay_or_reorder")
        if spread > self.reference_spread_limit_s:
            alerts.append("reference_disagreement")

        slope: float | None = None
        intercept: float | None = None
        residual: float | None = None
        corrected: float | None = None
        drift_ppm: float | None = None
        if len(self.history) >= self.calibration_samples:
            slope, intercept = robust_affine_fit(tuple(self.history))
            predicted = slope * reference + intercept
            residual = observation.source_time_s - predicted
            drift_ppm = (slope - 1.0) * 1_000_000
            corrected = (observation.source_time_s - intercept) / slope
            if abs(residual) > self.jump_limit_s:
                alerts.append("clock_jump")
            if abs(drift_ppm) > self.drift_limit_ppm:
                alerts.append("clock_drift")

        should_accept = not replay and (residual is None or abs(residual) <= 0.30)
        if should_accept:
            self.history.append((reference, observation.source_time_s))
        self.last_sequence = max(observation.sequence, self.last_sequence or observation.sequence)
        self.last_source_time = max(
            observation.source_time_s,
            self.last_source_time if self.last_source_time is not None else observation.source_time_s,
        )
        return TimeDecision(
            sequence=observation.sequence,
            alerts=tuple(dict.fromkeys(alerts)),
            decision="review" if alerts else ("calibrating" if slope is None else "accept"),
            reference_time_s=reference,
            reference_spread_s=spread,
            estimated_drift_ppm=drift_ppm,
            residual_s=residual,
            corrected_time_s=corrected,
        )


class FixedOffsetBaseline:
    def __init__(self, calibration_samples: int = 60, threshold_s: float = 0.12) -> None:
        self.calibration_samples = calibration_samples
        self.threshold_s = threshold_s
        self.offsets: list[float] = []
        self.offset: float | None = None
        self.last_sequence: int | None = None

    def update(self, observation: TimeObservation) -> tuple[str, ...]:
        reference = observation.references_s[0]
        if self.offset is None:
            self.offsets.append(observation.source_time_s - reference)
            if len(self.offsets) == self.calibration_samples:
                self.offset = median(self.offsets)
            self.last_sequence = observation.sequence
            return ()
        alerts: list[str] = []
        if abs((observation.source_time_s - reference) - self.offset) > self.threshold_s:
            alerts.append("clock_deviation")
        if self.last_sequence is not None and observation.sequence <= self.last_sequence:
            alerts.append("sequence_reorder")
        self.last_sequence = max(observation.sequence, self.last_sequence or observation.sequence)
        return tuple(alerts)


def generate_scenario(
    scenario: str,
    *,
    seed: int,
    samples: int = 520,
    fault_start: int = 240,
) -> list[TimeObservation]:
    if scenario not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario}")
    if samples <= fault_start + 20:
        raise ValueError("samples must extend beyond the fault start")
    rng = random.Random(seed)
    observations: list[TimeObservation] = []
    base_ppm = 18.0
    offset_s = 0.37
    for index in range(samples):
        true_time = float(index)
        references = [true_time + rng.gauss(0.0, 0.002) for _ in range(3)]
        source_time = offset_s + true_time * (1.0 + base_ppm / 1_000_000) + rng.gauss(0.0, 0.001)
        sequence = index
        active = index >= fault_start
        kind = "none"
        if scenario == "drift" and active:
            source_time += (index - fault_start) * 240.0 / 1_000_000
            kind = "clock_drift"
        elif scenario == "jump" and active:
            source_time += 0.62
            kind = "clock_jump"
        elif scenario == "replay" and fault_start <= index < fault_start + 12:
            replay_index = index - 45
            source_time = offset_s + replay_index * (1.0 + base_ppm / 1_000_000)
            sequence = replay_index
            kind = "replay_or_reorder"
        elif scenario == "reference_degradation" and active:
            references[0] += 1.4
            kind = "reference_disagreement"
        else:
            active = False
        observations.append(
            TimeObservation(
                scenario=scenario,
                sensor_id="synthetic-sensor-01",
                sequence=sequence,
                source_time_s=source_time,
                received_time_s=true_time + 0.02 + abs(rng.gauss(0.0, 0.004)),
                references_s=tuple(references),
                fault_kind=kind,
                fault_active=active,
                fault_start=fault_start if scenario != "nominal" else None,
            )
        )
    return observations


def _classification_metrics(truth: Sequence[bool], predictions: Sequence[bool]) -> dict[str, float | int]:
    tp = sum(actual and predicted for actual, predicted in zip(truth, predictions))
    fp = sum(not actual and predicted for actual, predicted in zip(truth, predictions))
    tn = sum(not actual and not predicted for actual, predicted in zip(truth, predictions))
    fn = sum(actual and not predicted for actual, predicted in zip(truth, predictions))
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    fpr = fp / (fp + tn) if fp + tn else 0.0
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "false_positive_rate": round(fpr, 6),
    }


def evaluate_scenario(observations: Sequence[TimeObservation]) -> dict[str, Any]:
    robust = RobustTimeMonitor()
    baseline = FixedOffsetBaseline()
    robust_decisions: list[TimeDecision] = []
    baseline_alerts: list[tuple[str, ...]] = []
    for observation in observations:
        robust_decisions.append(robust.update(observation))
        baseline_alerts.append(baseline.update(observation))

    truth = [item.fault_active for item in observations]
    robust_pred = [decision.decision == "review" for decision in robust_decisions]
    baseline_pred = [bool(alerts) for alerts in baseline_alerts]
    first_fault = next((index for index, value in enumerate(truth) if value), None)

    def delay(predictions: Sequence[bool]) -> int | None:
        if first_fault is None:
            return None
        first_alert = next((index for index in range(first_fault, len(predictions)) if predictions[index]), None)
        return None if first_alert is None else first_alert - first_fault

    fault_pairs = [
        (observation.fault_kind, decision.alerts)
        for observation, decision in zip(observations, robust_decisions)
        if observation.fault_active and decision.alerts
    ]
    attribution = (
        sum(expected in alerts for expected, alerts in fault_pairs) / len(fault_pairs)
        if fault_pairs else 1.0
    )
    correction_errors = [
        abs(decision.corrected_time_s - decision.reference_time_s)
        for decision in robust_decisions
        if decision.corrected_time_s is not None and not decision.alerts
    ]
    return {
        "scenario": observations[0].scenario,
        "samples": len(observations),
        "fault_samples": sum(truth),
        "robust": {
            **_classification_metrics(truth, robust_pred),
            "detection_delay_samples": delay(robust_pred),
            "attribution_accuracy": round(attribution, 6),
            "accepted_time_mae_ms": round(1000 * sum(correction_errors) / len(correction_errors), 6)
            if correction_errors else None,
        },
        "fixed_offset_baseline": {
            **_classification_metrics(truth, baseline_pred),
            "detection_delay_samples": delay(baseline_pred),
        },
    }


def build_report(*, seed: int = 20261219) -> dict[str, Any]:
    scenarios = ["nominal", "drift", "jump", "replay", "reference_degradation"]
    results = [
        evaluate_scenario(generate_scenario(name, seed=seed + index * 100))
        for index, name in enumerate(scenarios)
    ]
    truth_weight = sum(item["fault_samples"] for item in results)
    robust_tp = sum(item["robust"]["tp"] for item in results)
    baseline_tp = sum(item["fixed_offset_baseline"]["tp"] for item in results)
    robust_fp = sum(item["robust"]["fp"] for item in results)
    baseline_fp = sum(item["fixed_offset_baseline"]["fp"] for item in results)
    negative_samples = sum(item["robust"]["tn"] + item["robust"]["fp"] for item in results)
    return {
        "project": "NEXUS",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "scenario_results": results,
        "summary": {
            "scenarios": len(results),
            "samples": sum(item["samples"] for item in results),
            "robust_recall": round(robust_tp / truth_weight, 6),
            "baseline_recall": round(baseline_tp / truth_weight, 6),
            "robust_false_positive_rate": round(robust_fp / negative_samples, 6),
            "baseline_false_positive_rate": round(baseline_fp / negative_samples, 6),
        },
        "limitations": [
            "All clocks, faults and references are synthetic.",
            "The monitor detects inconsistency and does not identify a physical cause or actor.",
            "Thresholds require prospective calibration for each civil sensor network.",
            "Three references in the fixture are an experimental assumption, not a deployment requirement.",
        ],
    }


def observations_from_json(path: Path) -> list[TimeObservation]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return [
        TimeObservation(
            **{
                **item,
                "references_s": tuple(item["references_s"]),
            }
        )
        for item in payload
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit synthetic sensor time integrity.")
    parser.add_argument("observations", type=Path, nargs="?")
    parser.add_argument("--output", type=Path, default=Path("nexus-report.json"))
    args = parser.parse_args()
    if args.observations:
        result: dict[str, Any] = evaluate_scenario(observations_from_json(args.observations))
    else:
        result = build_report()
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output}")


if __name__ == "__main__":
    main()
