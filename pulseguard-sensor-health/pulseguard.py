"""Synthetic sensor-health monitoring and drift benchmark.

PULSEGUARD evaluates maintenance-oriented change detection.  The telemetry is
fully synthetic and contains no object observations, coordinates, or people.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from statistics import median
from typing import Literal, Sequence


Scenario = Literal[
    "healthy",
    "amplitude_drift",
    "noise_jump",
    "packet_loss",
    "clock_drift",
    "compound",
]
Detector = Literal["EWMA", "CUSUM", "ROBUST-WINDOW", "2-OF-3"]
SCENARIOS: tuple[Scenario, ...] = (
    "amplitude_drift",
    "noise_jump",
    "packet_loss",
    "clock_drift",
    "compound",
)


@dataclass(frozen=True)
class Sample:
    amplitude_bias: float
    noise_floor_shift: float
    packet_loss_rate: float
    clock_offset_ms: float


def generate_stream(
    seed: int,
    scenario: Scenario,
    *,
    length: int = 420,
    change_index: int = 300,
    severity: float = 1.0,
) -> list[Sample]:
    if length <= change_index or change_index < 120:
        raise ValueError("change_index must leave baseline and evaluation samples")
    if severity <= 0.0:
        raise ValueError("severity must be positive")
    rng = random.Random(seed)
    stream: list[Sample] = []
    for index in range(length):
        slow_cycle = math.sin(index * 2.0 * math.pi / 180.0)
        amplitude = 0.015 * slow_cycle + rng.gauss(0.0, 0.045)
        noise = 0.025 * slow_cycle + rng.gauss(0.0, 0.070)
        packet_loss = max(0.0, rng.gauss(0.010, 0.006))
        clock = 0.08 * slow_cycle + rng.gauss(0.0, 0.24)

        if index >= change_index and scenario != "healthy":
            elapsed = index - change_index
            progress = min(1.0, elapsed / 120.0)
            if scenario in ("amplitude_drift", "compound"):
                amplitude += severity * 0.42 * progress
            if scenario in ("noise_jump", "compound"):
                noise += severity * 0.48
            if scenario in ("packet_loss", "compound"):
                packet_loss += severity * 0.105 + rng.gauss(0.0, 0.012)
            if scenario in ("clock_drift", "compound"):
                clock += severity * 2.4 * progress

        stream.append(Sample(amplitude, noise, packet_loss, clock))
    return stream


def _columns(stream: Sequence[Sample]) -> list[list[float]]:
    return [
        [sample.amplitude_bias for sample in stream],
        [sample.noise_floor_shift for sample in stream],
        [sample.packet_loss_rate for sample in stream],
        [sample.clock_offset_ms for sample in stream],
    ]


def robust_standardize(
    stream: Sequence[Sample],
    *,
    baseline_samples: int = 120,
) -> list[tuple[float, ...]]:
    if len(stream) <= baseline_samples:
        raise ValueError("stream must be longer than the baseline")
    columns = _columns(stream)
    centers: list[float] = []
    scales: list[float] = []
    for values in columns:
        baseline = values[:baseline_samples]
        center = median(baseline)
        mad = median(abs(value - center) for value in baseline)
        centers.append(center)
        scales.append(max(1.4826 * mad, 1e-6))
    return [
        tuple((columns[column][index] - centers[column]) / scales[column] for column in range(4))
        for index in range(len(stream))
    ]


def ewma_scores(standardized: Sequence[tuple[float, ...]], alpha: float = 0.12) -> list[float]:
    state = [0.0] * len(standardized[0])
    output = []
    for row in standardized:
        state = [alpha * value + (1.0 - alpha) * previous for value, previous in zip(row, state)]
        output.append(max(abs(value) for value in state))
    return output


def cusum_scores(
    standardized: Sequence[tuple[float, ...]],
    allowance: float = 0.65,
) -> list[float]:
    positive = [0.0] * len(standardized[0])
    negative = [0.0] * len(standardized[0])
    output = []
    for row in standardized:
        for index, value in enumerate(row):
            positive[index] = max(0.0, positive[index] + value - allowance)
            negative[index] = max(0.0, negative[index] - value - allowance)
        output.append(max(positive + negative))
    return output


def robust_window_scores(
    standardized: Sequence[tuple[float, ...]],
    window: int = 24,
) -> list[float]:
    output = [0.0] * len(standardized)
    for index in range(window - 1, len(standardized)):
        window_rows = standardized[index - window + 1 : index + 1]
        output[index] = max(
            abs(median(row[column] for row in window_rows))
            for column in range(len(standardized[0]))
        )
    return output


def detector_scores(stream: Sequence[Sample], detector: Detector) -> list[float]:
    standardized = robust_standardize(stream)
    if detector == "EWMA":
        return ewma_scores(standardized)
    if detector == "CUSUM":
        return cusum_scores(standardized)
    if detector == "ROBUST-WINDOW":
        return robust_window_scores(standardized)
    raise ValueError(f"score stream is unavailable for detector {detector}")


def quantile(values: Sequence[float], probability: float) -> float:
    if not values:
        raise ValueError("values cannot be empty")
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def wilson_interval(successes: int, trials: int, z_value: float = 1.959964) -> list[float]:
    if trials <= 0 or not 0 <= successes <= trials:
        raise ValueError("successes and trials are inconsistent")
    proportion = successes / trials
    denominator = 1.0 + z_value**2 / trials
    center = (proportion + z_value**2 / (2.0 * trials)) / denominator
    radius = (
        z_value
        * math.sqrt(
            proportion * (1.0 - proportion) / trials
            + z_value**2 / (4.0 * trials**2)
        )
        / denominator
    )
    return [round(max(0.0, center - radius), 6), round(min(1.0, center + radius), 6)]


def calibrate_thresholds(
    *,
    master_seed: int = 8801,
    streams: int = 50,
    sample_false_alarm_target: float = 0.001,
) -> dict[str, float]:
    rng = random.Random(master_seed)
    detectors: tuple[Detector, ...] = ("EWMA", "CUSUM", "ROBUST-WINDOW")
    collected = {detector: [] for detector in detectors}
    for _ in range(streams):
        stream = generate_stream(rng.randrange(1, 2**31), "healthy")
        for detector in detectors:
            collected[detector].extend(detector_scores(stream, detector)[120:])
    return {
        detector: quantile(values, 1.0 - sample_false_alarm_target)
        for detector, values in collected.items()
    }


def _ensemble_scores(
    component_scores: dict[str, Sequence[float]],
    thresholds: dict[str, float],
) -> list[float]:
    length = len(next(iter(component_scores.values())))
    output = []
    for index in range(length):
        normalized = sorted(
            component_scores[name][index] / thresholds[name]
            for name in component_scores
        )
        output.append(normalized[-2])
    return output


def _crossings(scores: Sequence[float], threshold: float, start: int, end: int) -> list[int]:
    crossings = []
    previous_above = start > 0 and scores[start - 1] >= threshold
    for index in range(start, end):
        above = scores[index] >= threshold
        if above and not previous_above:
            crossings.append(index)
        previous_above = above
    return crossings


def evaluate_detector(
    records: Sequence[tuple[str, int, dict[str, Sequence[float]]]],
    detector: Detector,
    thresholds: dict[str, float],
    *,
    change_index: int = 300,
) -> dict[str, object]:
    detected = 0
    delays: list[int] = []
    false_crossings = 0
    pre_change_samples = 0
    by_scenario: dict[str, list[int]] = {scenario: [0, 0] for scenario in SCENARIOS}

    for scenario, _seed, components in records:
        if detector == "2-OF-3":
            scores = _ensemble_scores(components, thresholds)
            threshold = 1.0
        else:
            scores = components[detector]
            threshold = thresholds[detector]
        false_crossings += len(_crossings(scores, threshold, 120, change_index))
        pre_change_samples += change_index - 120
        post_change = _crossings(scores, threshold, change_index, len(scores))
        by_scenario[scenario][1] += 1
        if post_change:
            detected += 1
            by_scenario[scenario][0] += 1
            delays.append(post_change[0] - change_index)

    return {
        "detector": detector,
        "streams": len(records),
        "detected_streams": detected,
        "detection_rate": round(detected / len(records), 6),
        "detection_rate_wilson_95": wilson_interval(detected, len(records)),
        "median_detection_delay_samples": round(median(delays), 3) if delays else None,
        "false_alarm_crossings_per_1000_prechange_samples": round(
            false_crossings * 1000.0 / pre_change_samples,
            6,
        ),
        "detection_rate_by_scenario": {
            scenario: round(found / total, 6)
            for scenario, (found, total) in by_scenario.items()
        },
    }


def run_benchmark(
    *,
    calibration_seed: int = 8801,
    test_seed: int = 8802,
    streams_per_scenario: int = 30,
) -> dict[str, object]:
    thresholds = calibrate_thresholds(master_seed=calibration_seed)
    rng = random.Random(test_seed)
    records: list[tuple[str, int, dict[str, Sequence[float]]]] = []
    components: tuple[Detector, ...] = ("EWMA", "CUSUM", "ROBUST-WINDOW")
    for scenario in SCENARIOS:
        for _ in range(streams_per_scenario):
            seed = rng.randrange(1, 2**31)
            severity = rng.uniform(0.05, 1.00)
            stream = generate_stream(seed, scenario, severity=severity)
            records.append(
                (
                    scenario,
                    seed,
                    {detector: detector_scores(stream, detector) for detector in components},
                )
            )
    metrics = [
        evaluate_detector(records, detector, thresholds)
        for detector in (*components, "2-OF-3")
    ]
    return {
        "schema_version": 1,
        "evidence": "fully synthetic sensor-health telemetry",
        "calibration_seed": calibration_seed,
        "test_seed": test_seed,
        "calibration_streams": 50,
        "test_streams_per_scenario": streams_per_scenario,
        "baseline_samples": 120,
        "change_index": 300,
        "sample_false_alarm_target": 0.001,
        "synthetic_severity_range": [0.05, 1.00],
        "thresholds": {name: round(value, 6) for name, value in thresholds.items()},
        "detectors": metrics,
    }
