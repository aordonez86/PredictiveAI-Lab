"""Synthetic range-Doppler benchmark for defensive detection research.

The module deliberately models anonymous objects and contains no geospatial,
identity, targeting, or response logic.  It uses only Python's standard
library so the benchmark is easy to reproduce.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Iterable, Literal, Sequence


Detector = Literal["GLOBAL", "CA-CFAR", "OS-CFAR"]


@dataclass(frozen=True)
class Target:
    range_bin: int
    doppler_bin: int
    snr_db: int


@dataclass(frozen=True)
class Scene:
    power: tuple[tuple[float, ...], ...]
    targets: tuple[Target, ...]


@dataclass(frozen=True)
class Detection:
    range_bin: int
    doppler_bin: int
    score: float


def _noise_mean(row: int, column: int, rows: int, columns: int) -> float:
    """Return a smooth, non-stationary synthetic clutter field."""

    row_position = row / max(1, rows - 1)
    column_position = column / max(1, columns - 1)
    broad_clutter = 0.75 * math.exp(
        -((row_position - 0.68) ** 2) / 0.035
        - ((column_position - 0.30) ** 2) / 0.09
    )
    range_trend = 0.45 * row_position
    ripple = 0.12 * (1.0 + math.sin(column_position * 5.0 * math.pi))
    return 0.8 + broad_clutter + range_trend + ripple


def generate_scene(
    seed: int,
    *,
    rows: int = 18,
    columns: int = 24,
    include_targets: bool = True,
    event_probability: float = 0.72,
) -> Scene:
    """Generate one deterministic scene with optional anonymous objects."""

    if rows < 11 or columns < 11:
        raise ValueError("scene must be at least 11 by 11 bins")
    if not 0.0 <= event_probability <= 1.0:
        raise ValueError("event_probability must be between zero and one")

    rng = random.Random(seed)
    grid = [
        [rng.expovariate(1.0 / _noise_mean(r, c, rows, columns)) for c in range(columns)]
        for r in range(rows)
    ]

    targets: list[Target] = []
    if include_targets and rng.random() < event_probability:
        count = 2 if rng.random() < 0.22 else 1
        snr_levels = (5, 9, 13)
        for _ in range(count):
            for _attempt in range(40):
                row = rng.randrange(4, rows - 4)
                column = rng.randrange(4, columns - 4)
                if all(
                    max(abs(row - target.range_bin), abs(column - target.doppler_bin)) >= 5
                    for target in targets
                ):
                    break
            snr_db = rng.choice(snr_levels)
            targets.append(Target(row, column, snr_db))
            amplitude = _noise_mean(row, column, rows, columns) * 10.0 ** (snr_db / 10.0)
            for dr in range(-2, 3):
                for dc in range(-2, 3):
                    spread = math.exp(-0.5 * ((dr / 0.85) ** 2 + (dc / 0.85) ** 2))
                    grid[row + dr][column + dc] += amplitude * spread

    return Scene(
        power=tuple(tuple(value for value in row) for row in grid),
        targets=tuple(targets),
    )


def generate_scenes(
    count: int,
    seed: int,
    *,
    include_targets: bool,
) -> list[Scene]:
    """Generate independent scenes from a master seed."""

    if count <= 0:
        raise ValueError("count must be positive")
    rng = random.Random(seed)
    return [
        generate_scene(rng.randrange(1, 2**31), include_targets=include_targets)
        for _ in range(count)
    ]


def _training_cells(
    scene: Scene,
    row: int,
    column: int,
    *,
    training_radius: int = 3,
    guard_radius: int = 1,
) -> list[float] | None:
    rows = len(scene.power)
    columns = len(scene.power[0])
    if (
        row < training_radius
        or column < training_radius
        or row >= rows - training_radius
        or column >= columns - training_radius
    ):
        return None

    values: list[float] = []
    for dr in range(-training_radius, training_radius + 1):
        for dc in range(-training_radius, training_radius + 1):
            if abs(dr) <= guard_radius and abs(dc) <= guard_radius:
                continue
            values.append(scene.power[row + dr][column + dc])
    return values


def cell_score(scene: Scene, row: int, column: int, detector: Detector) -> float | None:
    """Return a detector score for one cell, or None at unsupported borders."""

    value = scene.power[row][column]
    if detector == "GLOBAL":
        return value

    training = _training_cells(scene, row, column)
    if training is None:
        return None
    if detector == "CA-CFAR":
        background = sum(training) / len(training)
    elif detector == "OS-CFAR":
        ordered = sorted(training)
        background = ordered[round(0.75 * (len(ordered) - 1))]
    else:
        raise ValueError(f"unknown detector: {detector}")
    return value / max(background, 1e-12)


def all_scores(scenes: Iterable[Scene], detector: Detector) -> list[float]:
    values: list[float] = []
    for scene in scenes:
        for row in range(len(scene.power)):
            for column in range(len(scene.power[0])):
                score = cell_score(scene, row, column, detector)
                if score is not None:
                    values.append(score)
    return values


def quantile(values: Sequence[float], probability: float) -> float:
    if not values:
        raise ValueError("values cannot be empty")
    if not 0.0 <= probability <= 1.0:
        raise ValueError("probability must be between zero and one")
    ordered = sorted(values)
    position = probability * (len(ordered) - 1)
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    fraction = position - lower
    return ordered[lower] * (1.0 - fraction) + ordered[upper] * fraction


def wilson_interval(successes: int, trials: int, z_value: float = 1.959964) -> list[float]:
    """Return a two-sided Wilson score interval for a binomial proportion."""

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


def calibrate_threshold(
    scenes: Iterable[Scene],
    detector: Detector,
    *,
    target_cell_false_alarm_rate: float,
) -> float:
    """Calibrate on background-only scenes using an empirical quantile."""

    if not 0.0 < target_cell_false_alarm_rate < 1.0:
        raise ValueError("target false-alarm rate must be between zero and one")
    return quantile(
        all_scores(scenes, detector),
        1.0 - target_cell_false_alarm_rate,
    )


def detect(
    scene: Scene,
    detector: Detector,
    threshold: float,
    *,
    suppression_radius: int = 1,
) -> list[Detection]:
    """Detect local peaks and suppress duplicate responses around one peak."""

    candidates: list[Detection] = []
    for row in range(len(scene.power)):
        for column in range(len(scene.power[0])):
            score = cell_score(scene, row, column, detector)
            if score is not None and score >= threshold:
                candidates.append(Detection(row, column, score))

    detections: list[Detection] = []
    for candidate in sorted(candidates, key=lambda item: item.score, reverse=True):
        if all(
            max(
                abs(candidate.range_bin - kept.range_bin),
                abs(candidate.doppler_bin - kept.doppler_bin),
            )
            > suppression_radius
            for kept in detections
        ):
            detections.append(candidate)
    return detections


def match_detections(
    targets: Sequence[Target],
    detections: Sequence[Detection],
    *,
    tolerance_bins: int = 1,
) -> tuple[list[tuple[Target, Detection]], list[Detection]]:
    """Greedily form one-to-one target matches by decreasing detection score."""

    available = set(range(len(targets)))
    matches: list[tuple[Target, Detection]] = []
    false_detections: list[Detection] = []
    for detection in sorted(detections, key=lambda item: item.score, reverse=True):
        candidates = [
            index
            for index in available
            if max(
                abs(targets[index].range_bin - detection.range_bin),
                abs(targets[index].doppler_bin - detection.doppler_bin),
            )
            <= tolerance_bins
        ]
        if not candidates:
            false_detections.append(detection)
            continue
        chosen = min(
            candidates,
            key=lambda index: (
                abs(targets[index].range_bin - detection.range_bin)
                + abs(targets[index].doppler_bin - detection.doppler_bin)
            ),
        )
        available.remove(chosen)
        matches.append((targets[chosen], detection))
    return matches, false_detections


def evaluate_detector(
    scenes: Sequence[Scene],
    detector: Detector,
    threshold: float,
) -> dict[str, object]:
    total_targets = 0
    matched_targets = 0
    false_detections = 0
    eligible_cells = 0
    by_snr: dict[int, list[int]] = {5: [0, 0], 9: [0, 0], 13: [0, 0]}

    for scene in scenes:
        detections = detect(scene, detector, threshold)
        matches, false_items = match_detections(scene.targets, detections)
        matched_target_ids = {id(target) for target, _ in matches}
        total_targets += len(scene.targets)
        matched_targets += len(matches)
        false_detections += len(false_items)
        eligible_cells += sum(
            cell_score(scene, row, column, detector) is not None
            for row in range(len(scene.power))
            for column in range(len(scene.power[0]))
        )
        for target in scene.targets:
            by_snr[target.snr_db][1] += 1
            if id(target) in matched_target_ids:
                by_snr[target.snr_db][0] += 1

    detection_probability = matched_targets / total_targets if total_targets else 0.0
    return {
        "detector": detector,
        "threshold": round(threshold, 6),
        "targets": total_targets,
        "matched_targets": matched_targets,
        "probability_of_detection": round(detection_probability, 6),
        "probability_of_detection_wilson_95": wilson_interval(
            matched_targets,
            total_targets,
        ),
        "unmatched_detections": false_detections,
        "false_alarms_per_frame": round(false_detections / len(scenes), 6),
        "unmatched_detection_rate_per_eligible_cell": round(
            false_detections / eligible_cells,
            8,
        ),
        "detection_probability_by_snr_db": {
            str(snr): round(matched / total, 6) if total else 0.0
            for snr, (matched, total) in by_snr.items()
        },
    }


def run_benchmark(
    *,
    calibration_seed: int = 8601,
    test_seed: int = 8602,
    calibration_frames: int = 80,
    test_frames: int = 240,
    target_cell_false_alarm_rate: float = 0.002,
) -> dict[str, object]:
    calibration = generate_scenes(
        calibration_frames,
        calibration_seed,
        include_targets=False,
    )
    test = generate_scenes(test_frames, test_seed, include_targets=True)
    detectors: tuple[Detector, ...] = ("GLOBAL", "CA-CFAR", "OS-CFAR")
    results = []
    for detector in detectors:
        threshold = calibrate_threshold(
            calibration,
            detector,
            target_cell_false_alarm_rate=target_cell_false_alarm_rate,
        )
        results.append(evaluate_detector(test, detector, threshold))
    return {
        "schema_version": 1,
        "evidence": "fully synthetic range-Doppler power scenes",
        "calibration_seed": calibration_seed,
        "test_seed": test_seed,
        "calibration_frames": calibration_frames,
        "test_frames": test_frames,
        "target_cell_false_alarm_rate": target_cell_false_alarm_rate,
        "matching_tolerance_bins": 1,
        "detectors": results,
    }
