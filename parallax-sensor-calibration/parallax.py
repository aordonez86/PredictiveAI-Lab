"""Synthetic, privacy-bounded spatial calibration audit for civil sensors."""

from __future__ import annotations

import bisect
import json
import math
import random
import statistics
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Sequence


SCENARIOS = {
    "nominal",
    "yaw_drift",
    "translation_shift",
    "clock_shift",
    "outliers",
    "insufficient_geometry",
}


@dataclass(frozen=True)
class PointSample:
    reported_time_s: float
    x_m: float
    y_m: float


@dataclass(frozen=True)
class CalibrationSession:
    scenario: str
    source: tuple[PointSample, ...]
    target: tuple[PointSample, ...]
    true_angle_deg: float
    true_tx_m: float
    true_ty_m: float
    true_time_bias_s: float
    expected_decision: str
    evidence_label: str = "synthetic"


@dataclass(frozen=True)
class CalibrationEstimate:
    angle_deg: float
    tx_m: float
    ty_m: float
    time_bias_s: float
    rmse_m: float
    inlier_fraction: float
    geometry_ratio: float
    decision: str
    reasons: tuple[str, ...]


DECLARED_ANGLE_DEG = 5.0
DECLARED_TX_M = 8.0
DECLARED_TY_M = -4.0
DECLARED_TIME_BIAS_S = 0.04


def _trajectory(time_s: float, degenerate: bool = False) -> tuple[float, float]:
    if degenerate:
        return 0.06 * time_s, 0.0002 * time_s + 0.00001 * time_s * time_s
    return (
        24.0 * math.cos(0.095 * time_s) + 0.22 * time_s,
        17.0 * math.sin(0.151 * time_s) + 4.0 * math.sin(0.037 * time_s),
    )


def _transform(x_m: float, y_m: float, angle_deg: float, tx_m: float, ty_m: float) -> tuple[float, float]:
    angle = math.radians(angle_deg)
    cosine, sine = math.cos(angle), math.sin(angle)
    return cosine * x_m - sine * y_m + tx_m, sine * x_m + cosine * y_m + ty_m


def generate_session(
    scenario: str,
    *,
    seed: int,
    samples: int = 82,
) -> CalibrationSession:
    if scenario not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario}")
    if samples < 30:
        raise ValueError("at least 30 samples are required")

    angle = DECLARED_ANGLE_DEG + (3.2 if scenario == "yaw_drift" else 0.0)
    tx_m = DECLARED_TX_M + (2.4 if scenario == "translation_shift" else 0.0)
    ty_m = DECLARED_TY_M + (1.7 if scenario == "translation_shift" else 0.0)
    time_bias_s = 0.105 if scenario == "clock_shift" else DECLARED_TIME_BIAS_S
    expected = "unknown" if scenario == "insufficient_geometry" else (
        "review" if scenario in {"yaw_drift", "translation_shift", "clock_shift"} else "accept"
    )
    rng = random.Random(seed)
    source: list[PointSample] = []
    target: list[PointSample] = []
    for index in range(samples):
        true_time = index * 0.25
        x_m, y_m = _trajectory(true_time, scenario == "insufficient_geometry")
        source.append(PointSample(
            true_time,
            x_m + rng.gauss(0.0, 0.035),
            y_m + rng.gauss(0.0, 0.035),
        ))
        target_x, target_y = _transform(x_m, y_m, angle, tx_m, ty_m)
        if scenario == "outliers" and rng.random() < 0.16:
            target_x += rng.uniform(-12.0, 12.0)
            target_y += rng.uniform(-12.0, 12.0)
        target.append(PointSample(
            true_time + time_bias_s,
            target_x + rng.gauss(0.0, 0.05),
            target_y + rng.gauss(0.0, 0.05),
        ))
    return CalibrationSession(
        scenario=scenario,
        source=tuple(source),
        target=tuple(target),
        true_angle_deg=angle,
        true_tx_m=tx_m,
        true_ty_m=ty_m,
        true_time_bias_s=time_bias_s,
        expected_decision=expected,
    )


def validate_session(session: CalibrationSession) -> None:
    if session.scenario not in SCENARIOS:
        raise ValueError("unsupported calibration scenario")
    if session.evidence_label != "synthetic":
        raise ValueError("the committed benchmark accepts synthetic evidence only")
    if len(session.source) < 3 or len(session.target) < 3:
        raise ValueError("calibration requires at least three observations per sensor")
    for sample in (*session.source, *session.target):
        if not all(math.isfinite(value) for value in (sample.reported_time_s, sample.x_m, sample.y_m)):
            raise ValueError("calibration observations must be finite")
    for name, samples in (("source", session.source), ("target", session.target)):
        if any(right.reported_time_s <= left.reported_time_s for left, right in zip(samples, samples[1:])):
            raise ValueError(f"{name} observations must be strictly time ordered")


def _interpolate(samples: Sequence[PointSample], corrected_time_s: float, candidate_bias_s: float) -> tuple[float, float] | None:
    corrected_times = [item.reported_time_s - candidate_bias_s for item in samples]
    position = bisect.bisect_left(corrected_times, corrected_time_s)
    if position == 0 or position == len(samples):
        return None
    left, right = samples[position - 1], samples[position]
    left_time = left.reported_time_s - candidate_bias_s
    right_time = right.reported_time_s - candidate_bias_s
    weight = (corrected_time_s - left_time) / (right_time - left_time)
    return (
        left.x_m + weight * (right.x_m - left.x_m),
        left.y_m + weight * (right.y_m - left.y_m),
    )


def fit_rigid(source: Sequence[tuple[float, float]], target: Sequence[tuple[float, float]]) -> tuple[float, float, float]:
    if len(source) != len(target) or len(source) < 2:
        raise ValueError("rigid fit requires aligned point sets")
    source_x = sum(point[0] for point in source) / len(source)
    source_y = sum(point[1] for point in source) / len(source)
    target_x = sum(point[0] for point in target) / len(target)
    target_y = sum(point[1] for point in target) / len(target)
    dot = 0.0
    cross = 0.0
    for left, right in zip(source, target):
        sx, sy = left[0] - source_x, left[1] - source_y
        tx, ty = right[0] - target_x, right[1] - target_y
        dot += sx * tx + sy * ty
        cross += sx * ty - sy * tx
    angle = math.atan2(cross, dot)
    cosine, sine = math.cos(angle), math.sin(angle)
    translation_x = target_x - (cosine * source_x - sine * source_y)
    translation_y = target_y - (sine * source_x + cosine * source_y)
    return math.degrees(angle), translation_x, translation_y


def _residuals(
    source: Sequence[tuple[float, float]],
    target: Sequence[tuple[float, float]],
    angle_deg: float,
    tx_m: float,
    ty_m: float,
) -> list[float]:
    values = []
    for left, right in zip(source, target):
        predicted = _transform(left[0], left[1], angle_deg, tx_m, ty_m)
        values.append(math.hypot(predicted[0] - right[0], predicted[1] - right[1]))
    return values


def _geometry_ratio(points: Sequence[tuple[float, float]]) -> float:
    center_x = sum(point[0] for point in points) / len(points)
    center_y = sum(point[1] for point in points) / len(points)
    xx = sum((point[0] - center_x) ** 2 for point in points) / len(points)
    yy = sum((point[1] - center_y) ** 2 for point in points) / len(points)
    xy = sum((point[0] - center_x) * (point[1] - center_y) for point in points) / len(points)
    trace = xx + yy
    discriminant = math.sqrt(max(0.0, (xx - yy) ** 2 + 4 * xy * xy))
    largest = (trace + discriminant) / 2
    smallest = (trace - discriminant) / 2
    return smallest / largest if largest > 1e-12 else 0.0


def _fit_for_bias(
    session: CalibrationSession,
    candidate_bias_s: float,
    *,
    robust: bool,
) -> tuple[float, float, float, float, float, float]:
    source_points: list[tuple[float, float]] = []
    target_points: list[tuple[float, float]] = []
    for sample in session.source:
        interpolated = _interpolate(session.target, sample.reported_time_s, candidate_bias_s)
        if interpolated is not None:
            source_points.append((sample.x_m, sample.y_m))
            target_points.append(interpolated)
    selected = list(range(len(source_points)))
    iterations = 4 if robust else 1
    keep_count = max(8, int(0.78 * len(selected))) if robust else len(selected)
    angle = tx_m = ty_m = 0.0
    for _ in range(iterations):
        angle, tx_m, ty_m = fit_rigid(
            [source_points[index] for index in selected],
            [target_points[index] for index in selected],
        )
        residuals = _residuals(source_points, target_points, angle, tx_m, ty_m)
        selected = sorted(range(len(residuals)), key=residuals.__getitem__)[:keep_count]
    selected_residuals = [
        _residuals(source_points, target_points, angle, tx_m, ty_m)[index]
        for index in selected
    ]
    rmse = math.sqrt(sum(value * value for value in selected_residuals) / len(selected_residuals))
    return angle, tx_m, ty_m, rmse, len(selected) / len(source_points), _geometry_ratio(source_points)


def estimate_calibration(session: CalibrationSession, *, robust: bool = True) -> CalibrationEstimate:
    validate_session(session)
    candidates = [value / 1000 for value in range(-120, 121, 5)] if robust else [0.0]
    fitted = [(*_fit_for_bias(session, candidate, robust=robust), candidate) for candidate in candidates]
    angle, tx_m, ty_m, rmse, inlier_fraction, geometry_ratio, time_bias = min(
        fitted,
        key=lambda item: item[3],
    )
    if geometry_ratio < 0.02:
        return CalibrationEstimate(
            angle, tx_m, ty_m, time_bias, rmse, inlier_fraction, geometry_ratio,
            "unknown", ("insufficient_geometry",),
        )

    reasons: list[str] = []
    angle_difference = abs((angle - DECLARED_ANGLE_DEG + 180) % 360 - 180)
    translation_difference = math.hypot(tx_m - DECLARED_TX_M, ty_m - DECLARED_TY_M)
    if angle_difference > 1.0:
        reasons.append("rotation_drift")
    if translation_difference > 0.8:
        reasons.append("translation_drift")
    if abs(time_bias - DECLARED_TIME_BIAS_S) > 0.04:
        reasons.append("time_alignment_drift")
    if rmse > 0.35:
        reasons.append("excess_residual")
    return CalibrationEstimate(
        angle, tx_m, ty_m, time_bias, rmse, inlier_fraction, geometry_ratio,
        "review" if reasons else "accept", tuple(reasons),
    )


def _decision_metrics(expected: Sequence[str], predicted: Sequence[str]) -> dict[str, float | int]:
    accuracy = sum(left == right for left, right in zip(expected, predicted)) / len(expected)
    review_truth = [value == "review" for value in expected]
    review_pred = [value == "review" for value in predicted]
    tp = sum(left and right for left, right in zip(review_truth, review_pred))
    fp = sum(not left and right for left, right in zip(review_truth, review_pred))
    fn = sum(left and not right for left, right in zip(review_truth, review_pred))
    unknown_truth = sum(value == "unknown" for value in expected)
    unknown_correct = sum(left == right == "unknown" for left, right in zip(expected, predicted))
    return {
        "accuracy": round(accuracy, 6),
        "review_precision": round(tp / (tp + fp), 6) if tp + fp else 1.0,
        "review_recall": round(tp / (tp + fn), 6) if tp + fn else 1.0,
        "unknown_recall": round(unknown_correct / unknown_truth, 6) if unknown_truth else 1.0,
        "errors": sum(left != right for left, right in zip(expected, predicted)),
    }


def evaluate(*, seed: int = 20261220, trials_per_scenario: int = 14) -> dict[str, Any]:
    records: list[dict[str, Any]] = []
    for scenario_index, scenario in enumerate(sorted(SCENARIOS)):
        for trial in range(trials_per_scenario):
            session = generate_session(
                scenario,
                seed=seed + scenario_index * 1000 + trial,
            )
            robust = estimate_calibration(session, robust=True)
            baseline = estimate_calibration(session, robust=False)
            records.append({
                "scenario": scenario,
                "trial": trial,
                "expected": session.expected_decision,
                "robust": asdict(robust),
                "zero_lag_baseline": asdict(baseline),
                "robust_parameter_error": {
                    "rotation_deg": abs(robust.angle_deg - session.true_angle_deg),
                    "translation_m": math.hypot(robust.tx_m - session.true_tx_m, robust.ty_m - session.true_ty_m),
                    "time_ms": 1000 * abs(robust.time_bias_s - session.true_time_bias_s),
                },
                "baseline_parameter_error": {
                    "rotation_deg": abs(baseline.angle_deg - session.true_angle_deg),
                    "translation_m": math.hypot(baseline.tx_m - session.true_tx_m, baseline.ty_m - session.true_ty_m),
                    "time_ms": 1000 * abs(baseline.time_bias_s - session.true_time_bias_s),
                },
            })
    expected = [item["expected"] for item in records]
    robust_decisions = [item["robust"]["decision"] for item in records]
    baseline_decisions = [item["zero_lag_baseline"]["decision"] for item in records]
    identifiable = [item for item in records if item["expected"] != "unknown"]

    def median_error(model: str, field: str) -> float:
        values = [item[f"{model}_parameter_error"][field] for item in identifiable]
        return round(statistics.median(values), 6)

    scenarios = []
    for scenario in sorted(SCENARIOS):
        selected = [item for item in records if item["scenario"] == scenario]
        scenarios.append({
            "scenario": scenario,
            "trials": len(selected),
            "expected": selected[0]["expected"],
            "robust_accuracy": round(sum(item["robust"]["decision"] == item["expected"] for item in selected) / len(selected), 6),
            "baseline_accuracy": round(sum(item["zero_lag_baseline"]["decision"] == item["expected"] for item in selected) / len(selected), 6),
            "median_robust_rmse_m": round(statistics.median(item["robust"]["rmse_m"] for item in selected), 6),
        })
    return {
        "project": "PARALLAX",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "trials": len(records),
        "summary": {
            "robust": _decision_metrics(expected, robust_decisions),
            "zero_lag_baseline": _decision_metrics(expected, baseline_decisions),
            "robust_median_rotation_error_deg": median_error("robust", "rotation_deg"),
            "baseline_median_rotation_error_deg": median_error("baseline", "rotation_deg"),
            "robust_median_translation_error_m": median_error("robust", "translation_m"),
            "baseline_median_translation_error_m": median_error("baseline", "translation_m"),
            "robust_median_time_error_ms": median_error("robust", "time_ms"),
            "baseline_median_time_error_ms": median_error("baseline", "time_ms"),
        },
        "scenario_results": scenarios,
        "data_contract": {
            "calibration_object": "anonymous synthetic beacon",
            "live_reception": False,
            "person_tracking": False,
            "persistent_trajectory": False,
        },
        "limitations": [
            "All measurements, trajectories and faults are synthetic.",
            "The two-dimensional model omits elevation, lens distortion and sensor-specific latency.",
            "Thresholds are research assumptions and require prospective equipment-specific calibration.",
            "A successful audit does not certify a sensing system or identify the cause of drift.",
        ],
    }


def main() -> None:
    output = Path("parallax-report.json")
    output.write_text(json.dumps(evaluate(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
