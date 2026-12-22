"""Synthetic, civil weather-radar integrity benchmark.

The module screens data quality. It does not infer a weather emergency or issue
public alerts. Committed evidence is generated from fixed seeds.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import atan2, exp, hypot, pi, sqrt
from random import Random
from statistics import median
from typing import Sequence


ANOMALIES = (
    "missing_wedge",
    "radial_spoke",
    "calibration_jump",
    "clutter",
    "attenuation_shadow",
    "rhohv_dropout",
)


@dataclass(frozen=True)
class RadarVolume:
    volume_id: str
    timestamp_index: int
    reflectivity: tuple[tuple[float | None, ...], ...]
    rhohv: tuple[tuple[float | None, ...], ...]
    anomaly: str

    @property
    def label(self) -> int:
        return int(self.anomaly != "clean")


@dataclass(frozen=True)
class RobustModel:
    feature_names: tuple[str, ...]
    centers: tuple[float, ...]
    scales: tuple[float, ...]

    def score(self, volume: RadarVolume) -> float:
        vector = feature_vector(volume)
        return max(abs(value - center) / scale for value, center, scale in zip(vector, self.centers, self.scales))


def _angle_difference(left: float, right: float) -> float:
    return abs((left - right + pi) % (2 * pi) - pi)


def generate_volume(index: int, seed: int, anomaly: str = "clean", size: int = 24, shift: float = 0.0,
                    severity: float = 1.0) -> RadarVolume:
    if anomaly != "clean" and anomaly not in ANOMALIES:
        raise ValueError(f"unsupported anomaly {anomaly}")
    if size < 12:
        raise ValueError("size must be at least 12")
    if not 0.1 <= severity <= 2.0:
        raise ValueError("severity must be between 0.1 and 2.0")
    rng = Random(seed)
    centers = [
        (rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45), rng.uniform(0.22, 0.48), rng.uniform(18, 40))
        for _ in range(rng.randint(1, 3))
    ]
    target_angle = rng.uniform(-pi, pi)
    clutter_x = rng.randint(size // 4, 3 * size // 4)
    clutter_y = rng.randint(size // 4, 3 * size // 4)
    z_rows: list[tuple[float | None, ...]] = []
    rho_rows: list[tuple[float | None, ...]] = []
    for row in range(size):
        z_row: list[float | None] = []
        rho_row: list[float | None] = []
        y = 2 * row / (size - 1) - 1
        for column in range(size):
            x = 2 * column / (size - 1) - 1
            radius = hypot(x, y)
            angle = atan2(y, x)
            weather = sum(amplitude * exp(-((x - cx) ** 2 + (y - cy) ** 2) / (2 * width**2))
                          for cx, cy, width, amplitude in centers)
            z = 4.5 + shift + weather + rng.gauss(0, 1.1 + 0.15 * shift)
            rho = 0.985 - 0.0015 * max(z - 20, 0) + rng.gauss(0, 0.008)
            rho = min(1.0, max(0.4, rho))

            if anomaly == "missing_wedge" and radius > 0.2 and _angle_difference(angle, target_angle) < 0.26 * severity:
                z_row.append(None)
                rho_row.append(None)
                continue
            if anomaly == "radial_spoke" and radius > 0.12 and _angle_difference(angle, target_angle) < 0.055:
                z += 28 * severity
                rho = min(rho, max(0.45, 0.98 - 0.4 * severity))
            elif anomaly == "calibration_jump":
                z += 12 * severity
            elif anomaly == "clutter" and abs(column - clutter_x) <= 2 and abs(row - clutter_y) <= 2:
                z += 35 * severity
                rho = max(0.4, 0.97 - 0.5 * severity) + rng.random() * 0.04
            elif anomaly == "attenuation_shadow" and radius > 0.35 and _angle_difference(angle, target_angle) < 0.32:
                z -= 19 * severity
            elif anomaly == "rhohv_dropout" and radius > 0.25 and _angle_difference(angle, target_angle) < 0.38:
                rho = max(0.2, 0.98 - 0.78 * severity) + rng.random() * 0.04
            z_row.append(round(z, 4))
            rho_row.append(round(rho, 5))
        z_rows.append(tuple(z_row))
        rho_rows.append(tuple(rho_row))
    return RadarVolume(f"V{index:05d}", index, tuple(z_rows), tuple(rho_rows), anomaly)


def generate_partition(start: int, count: int, seed: int, anomaly_rate: float, shift: float = 0.0,
                       severity_range: tuple[float, float] = (0.35, 1.1)) -> list[RadarVolume]:
    if not 0 <= anomaly_rate <= 1:
        raise ValueError("anomaly_rate must be between zero and one")
    if not 0.1 <= severity_range[0] <= severity_range[1] <= 2.0:
        raise ValueError("invalid severity range")
    rng = Random(seed)
    volumes = []
    for offset in range(count):
        anomaly = rng.choice(ANOMALIES) if rng.random() < anomaly_rate else "clean"
        severity = rng.uniform(*severity_range) if anomaly != "clean" else 1.0
        volumes.append(generate_volume(start + offset, rng.randrange(1, 2**31), anomaly, shift=shift, severity=severity))
    return volumes


def _valid_pairs(volume: RadarVolume) -> list[tuple[float, float]]:
    return [(z, rho) for z_row, rho_row in zip(volume.reflectivity, volume.rhohv)
            for z, rho in zip(z_row, rho_row) if z is not None and rho is not None]


def feature_vector(volume: RadarVolume) -> tuple[float, ...]:
    pairs = _valid_pairs(volume)
    total = sum(len(row) for row in volume.reflectivity)
    if not pairs:
        return (1.0, 0.0, 0.0, 1.0, 100.0, 100.0, 0.0, 1.0, 0.0, 1.0)
    values = [item[0] for item in pairs]
    sorted_values = sorted(values)
    mean_z = sum(values) / len(values)
    std_z = sqrt(sum((value - mean_z) ** 2 for value in values) / len(values))
    low_rho = sum(z > 10 and rho < 0.72 for z, rho in pairs) / len(pairs)
    high_z = sum(z > 35 for z in values) / len(values)

    size = len(volume.reflectivity)
    ray_means: list[float] = []
    for sector in range(24):
        sector_values = []
        center_angle = -pi + (sector + 0.5) * 2 * pi / 24
        for row, z_row in enumerate(volume.reflectivity):
            y = 2 * row / (size - 1) - 1
            for column, z in enumerate(z_row):
                if z is None:
                    continue
                x = 2 * column / (size - 1) - 1
                if hypot(x, y) > 0.18 and _angle_difference(atan2(y, x), center_angle) < pi / 24:
                    sector_values.append(z)
        if sector_values:
            ray_means.append(sum(sector_values) / len(sector_values))
    ray_median = median(ray_means) if ray_means else mean_z
    ray_contrast = max((abs(value - ray_median) for value in ray_means), default=0.0)

    roughness_values = []
    for row in range(size):
        for column in range(size):
            value = volume.reflectivity[row][column]
            if value is None:
                continue
            if column + 1 < size and volume.reflectivity[row][column + 1] is not None:
                roughness_values.append(abs(value - volume.reflectivity[row][column + 1]))
            if row + 1 < size and volume.reflectivity[row + 1][column] is not None:
                roughness_values.append(abs(value - volume.reflectivity[row + 1][column]))
    roughness = sum(roughness_values) / max(1, len(roughness_values))
    return (
        1 - len(pairs) / total,
        mean_z,
        std_z,
        low_rho,
        ray_contrast,
        roughness,
        high_z,
        sum(rho < 0.5 for _, rho in pairs) / len(pairs),
        sorted_values[max(0, int(len(sorted_values) * 0.1) - 1)],
        sum(z < -5 for z in values) / len(values),
    )


FEATURE_NAMES = (
    "missing_fraction",
    "mean_reflectivity",
    "reflectivity_std",
    "low_rho_high_echo_fraction",
    "sector_contrast",
    "spatial_roughness",
    "high_echo_fraction",
    "rhohv_dropout_fraction",
    "low_decile_reflectivity",
    "negative_echo_fraction",
)


def fit_robust_model(clean_volumes: Sequence[RadarVolume]) -> RobustModel:
    if not clean_volumes or any(volume.label for volume in clean_volumes):
        raise ValueError("fit requires one or more clean volumes")
    vectors = [feature_vector(volume) for volume in clean_volumes]
    centers = tuple(median(column) for column in zip(*vectors))
    scales = []
    for index, center in enumerate(centers):
        deviations = [abs(vector[index] - center) for vector in vectors]
        scales.append(max(1e-4, 1.4826 * median(deviations)))
    return RobustModel(FEATURE_NAMES, centers, tuple(scales))


def tune_threshold(model: RobustModel, calibration: Sequence[RadarVolume], max_fpr: float = 0.1) -> float:
    scored = [(model.score(volume), volume.label) for volume in calibration]
    candidates = sorted({score for score, _ in scored})
    best = None
    for threshold in candidates:
        metrics = binary_metrics([label for _, label in scored], [score >= threshold for score, _ in scored])
        if metrics["fpr"] <= max_fpr:
            key = (metrics["f1"], metrics["recall"], -threshold)
            if best is None or key > best[0]:
                best = (key, threshold)
    return best[1] if best else max(candidates)


def binary_metrics(labels: Sequence[int], predictions: Sequence[bool]) -> dict[str, float]:
    tp = sum(label == 1 and prediction for label, prediction in zip(labels, predictions))
    fp = sum(label == 0 and prediction for label, prediction in zip(labels, predictions))
    tn = sum(label == 0 and not prediction for label, prediction in zip(labels, predictions))
    fn = sum(label == 1 and not prediction for label, prediction in zip(labels, predictions))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "fpr": fp / (fp + tn) if fp + tn else 0.0,
        "accuracy": (tp + tn) / max(1, len(labels)),
        "tp": float(tp),
        "fp": float(fp),
        "tn": float(tn),
        "fn": float(fn),
    }


def average_precision(labels: Sequence[int], scores: Sequence[float]) -> float:
    positives = sum(labels)
    if not positives:
        return 0.0
    ranked = sorted(zip(scores, labels), reverse=True)
    hits = 0
    total = 0.0
    for rank, (_, label) in enumerate(ranked, 1):
        if label:
            hits += 1
            total += hits / rank
    return total / positives


def probability(score: float, threshold: float) -> float:
    value = max(-40.0, min(40.0, score - threshold))
    return 1 / (1 + exp(-value))


def evaluate(model: RobustModel, threshold: float, volumes: Sequence[RadarVolume]) -> dict[str, object]:
    labels = [volume.label for volume in volumes]
    scores = [model.score(volume) for volume in volumes]
    predictions = [score >= threshold for score in scores]
    metrics = binary_metrics(labels, predictions)
    probabilities = [probability(score, threshold) for score in scores]
    metrics["average_precision"] = average_precision(labels, scores)
    metrics["brier"] = sum((probability_value - label) ** 2 for probability_value, label in zip(probabilities, labels)) / len(labels)
    per_class = {}
    for anomaly in ANOMALIES:
        subset = [prediction for prediction, volume in zip(predictions, volumes) if volume.anomaly == anomaly]
        per_class[anomaly] = sum(subset) / len(subset) if subset else None
    return {"metrics": metrics, "per_class_recall": per_class, "scores": scores}

