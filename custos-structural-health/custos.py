"""Synthetic structural-health screening with environmental normalization."""

from __future__ import annotations

import json
import math
import random
import statistics
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


SAMPLE_RATE_HZ = 32.0
WINDOW_SAMPLES = 256
ASSETS = {
    "SYN-CONCRETE-01": ("reinforced_concrete", (2.8, 5.1, 8.2)),
    "SYN-STEEL-01": ("steel", (3.4, 6.2, 9.4)),
    "SYN-PRESTRESSED-01": ("prestressed_concrete", (4.0, 7.0, 10.2)),
    "SYN-COMPOSITE-01": ("composite", (3.1, 5.8, 8.8)),
}


@dataclass(frozen=True)
class VibrationWindow:
    asset_id: str
    archetype: str
    day: int
    temperature_c: float
    samples: tuple[float, ...]
    fault_kind: str
    fault_active: bool
    expected_decision: str
    evidence_label: str = "synthetic"


@dataclass(frozen=True)
class WindowFeatures:
    asset_id: str
    day: int
    temperature_c: float
    peak_frequencies_hz: tuple[float, float, float]
    rms: float
    kurtosis: float
    zero_fraction: float
    expected_decision: str
    fault_kind: str


def generate_windows(*, seed: int = 20261220, days: int = 180) -> list[VibrationWindow]:
    if days < 170:
        raise ValueError("at least 170 days are required for the temporal benchmark")
    rng = random.Random(seed)
    windows: list[VibrationWindow] = []
    damaged_assets = {"SYN-CONCRETE-01", "SYN-PRESTRESSED-01"}
    sensor_fault_asset = "SYN-STEEL-01"

    for day in range(days):
        seasonal_temperature = 20.0 + 9.5 * math.sin(2 * math.pi * day / 180.0)
        for asset_index, (asset_id, (archetype, base_modes)) in enumerate(ASSETS.items()):
            temperature = seasonal_temperature + rng.gauss(0.0, 1.1) + 0.4 * asset_index
            damage_active = asset_id in damaged_assets and day >= 130
            sensor_fault = asset_id == sensor_fault_asset and 145 <= day < 158
            severity = min(0.09, 0.0018 * (day - 129)) if damage_active else 0.0
            temperature_scale = 1.0 - 0.0025 * (temperature - 20.0)
            frequencies = [
                base_modes[0] * temperature_scale * (1.0 - severity),
                base_modes[1] * temperature_scale * (1.0 - 0.55 * severity),
                base_modes[2] * temperature_scale,
            ]
            phases = [rng.uniform(0.0, 2 * math.pi) for _ in frequencies]
            amplitudes = (1.0, 0.58, 0.34)
            values: list[float] = []
            for sample_index in range(WINDOW_SAMPLES):
                time_s = sample_index / SAMPLE_RATE_HZ
                value = sum(
                    amplitude * math.sin(2 * math.pi * frequency * time_s + phase)
                    for amplitude, frequency, phase in zip(amplitudes, frequencies, phases)
                )
                value += rng.gauss(0.0, 0.16)
                values.append(value)
            if sensor_fault:
                for sample_index in range(0, WINDOW_SAMPLES, 2):
                    values[sample_index] = 0.0

            expected = "unknown" if sensor_fault else ("review" if damage_active else "accept")
            fault_kind = "sensor_dropout" if sensor_fault else ("modal_shift" if damage_active else "none")
            windows.append(VibrationWindow(
                asset_id=asset_id,
                archetype=archetype,
                day=day,
                temperature_c=temperature,
                samples=tuple(values),
                fault_kind=fault_kind,
                fault_active=damage_active or sensor_fault,
                expected_decision=expected,
            ))
    return windows


def validate_window(window: VibrationWindow) -> None:
    if window.asset_id not in ASSETS:
        raise ValueError("unknown synthetic asset")
    if window.archetype != ASSETS[window.asset_id][0]:
        raise ValueError("asset archetype does not match the benchmark contract")
    if window.evidence_label != "synthetic":
        raise ValueError("the committed benchmark accepts synthetic evidence only")
    if not isinstance(window.day, int) or window.day < 0:
        raise ValueError("window day must be a non-negative integer")
    if window.expected_decision not in {"accept", "review", "unknown"}:
        raise ValueError("unsupported expected decision")
    if window.fault_kind not in {"none", "modal_shift", "sensor_dropout"}:
        raise ValueError("unsupported synthetic fault kind")
    if len(window.samples) != WINDOW_SAMPLES:
        raise ValueError("unexpected vibration window length")
    if not math.isfinite(window.temperature_c) or not all(math.isfinite(value) for value in window.samples):
        raise ValueError("window values must be finite")


def _spectral_power(samples: Sequence[float], frequency_hz: float) -> float:
    cosine_sum = 0.0
    sine_sum = 0.0
    for index, value in enumerate(samples):
        angle = 2 * math.pi * frequency_hz * index / SAMPLE_RATE_HZ
        cosine_sum += value * math.cos(angle)
        sine_sum += value * math.sin(angle)
    return cosine_sum * cosine_sum + sine_sum * sine_sum


def _peak_frequency(samples: Sequence[float], nominal_hz: float) -> float:
    candidates = [nominal_hz - 0.8 + 0.05 * index for index in range(33)]
    return max(candidates, key=lambda frequency: _spectral_power(samples, frequency))


def extract_features(window: VibrationWindow) -> WindowFeatures:
    validate_window(window)
    base_modes = ASSETS[window.asset_id][1]
    mean = sum(window.samples) / len(window.samples)
    centered = [value - mean for value in window.samples]
    variance = sum(value * value for value in centered) / len(centered)
    rms = math.sqrt(sum(value * value for value in window.samples) / len(window.samples))
    kurtosis = (
        sum(value ** 4 for value in centered) / len(centered) / (variance * variance)
        if variance > 1e-12 else 0.0
    )
    return WindowFeatures(
        asset_id=window.asset_id,
        day=window.day,
        temperature_c=window.temperature_c,
        peak_frequencies_hz=tuple(_peak_frequency(window.samples, mode) for mode in base_modes),
        rms=rms,
        kurtosis=kurtosis,
        zero_fraction=sum(value == 0.0 for value in window.samples) / len(window.samples),
        expected_decision=window.expected_decision,
        fault_kind=window.fault_kind,
    )


def _linear_fit(x_values: Sequence[float], y_values: Sequence[float]) -> tuple[float, float]:
    x_mean = sum(x_values) / len(x_values)
    y_mean = sum(y_values) / len(y_values)
    denominator = sum((value - x_mean) ** 2 for value in x_values)
    slope = (
        sum((x_value - x_mean) * (y_value - y_mean) for x_value, y_value in zip(x_values, y_values))
        / denominator
        if denominator > 1e-12 else 0.0
    )
    return y_mean - slope * x_mean, slope


def _robust_scale(values: Sequence[float]) -> tuple[float, float]:
    center = float(statistics.median(values))
    mad = float(statistics.median(abs(value - center) for value in values))
    return center, max(1.4826 * mad, 0.025)


def _percentile(values: Sequence[float], quantile: float) -> float:
    ordered = sorted(values)
    position = quantile * (len(ordered) - 1)
    lower = int(math.floor(position))
    upper = int(math.ceil(position))
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


class EnvironmentalModel:
    def __init__(self) -> None:
        self.models: dict[str, list[dict[str, float]]] = {}
        self.threshold = 0.0

    def fit(self, training: Sequence[WindowFeatures], validation: Sequence[WindowFeatures]) -> None:
        for asset_id in ASSETS:
            selected = [item for item in training if item.asset_id == asset_id]
            temperatures = [item.temperature_c for item in selected]
            mode_models: list[dict[str, float]] = []
            for mode_index in range(3):
                values = [item.peak_frequencies_hz[mode_index] for item in selected]
                intercept, slope = _linear_fit(temperatures, values)
                residuals = [
                    value - (intercept + slope * temperature)
                    for value, temperature in zip(values, temperatures)
                ]
                center, scale = _robust_scale(residuals)
                mode_models.append({"intercept": intercept, "slope": slope, "center": center, "scale": scale})
            self.models[asset_id] = mode_models
        validation_scores = [self.score(item) for item in validation if item.zero_fraction <= 0.25]
        self.threshold = max(3.5, _percentile(validation_scores, 0.99))

    def score(self, item: WindowFeatures) -> float:
        if item.asset_id not in self.models:
            raise ValueError("model is not fitted for the asset")
        scores = []
        for value, model in zip(item.peak_frequencies_hz, self.models[item.asset_id]):
            expected = model["intercept"] + model["slope"] * item.temperature_c + model["center"]
            scores.append(abs(value - expected) / model["scale"])
        return max(scores)

    def decide(self, item: WindowFeatures) -> str:
        if item.zero_fraction > 0.25 or item.rms < 0.05:
            return "unknown"
        return "review" if self.score(item) > self.threshold else "accept"


class RawFrequencyBaseline:
    def __init__(self) -> None:
        self.centers: dict[str, tuple[float, float, float]] = {}
        self.scales: dict[str, tuple[float, float, float]] = {}
        self.threshold = 0.0

    def fit(self, training: Sequence[WindowFeatures], validation: Sequence[WindowFeatures]) -> None:
        for asset_id in ASSETS:
            selected = [item for item in training if item.asset_id == asset_id]
            centers: list[float] = []
            scales: list[float] = []
            for mode_index in range(3):
                center, scale = _robust_scale([item.peak_frequencies_hz[mode_index] for item in selected])
                centers.append(center)
                scales.append(scale)
            self.centers[asset_id] = tuple(centers)
            self.scales[asset_id] = tuple(scales)
        validation_scores = [self.score(item) for item in validation if item.zero_fraction <= 0.25]
        self.threshold = max(3.5, _percentile(validation_scores, 0.99))

    def score(self, item: WindowFeatures) -> float:
        return max(
            abs(value - center) / scale
            for value, center, scale in zip(
                item.peak_frequencies_hz,
                self.centers[item.asset_id],
                self.scales[item.asset_id],
            )
        )

    def decide(self, item: WindowFeatures) -> str:
        if item.zero_fraction > 0.25 or item.rms < 0.05:
            return "unknown"
        return "review" if self.score(item) > self.threshold else "accept"


def _metrics(expected: Sequence[str], predicted: Sequence[str]) -> dict[str, float | int]:
    accuracy = sum(left == right for left, right in zip(expected, predicted)) / len(expected)
    review_truth = [value == "review" for value in expected]
    review_pred = [value == "review" for value in predicted]
    tp = sum(left and right for left, right in zip(review_truth, review_pred))
    fp = sum(not left and right for left, right in zip(review_truth, review_pred))
    tn = sum(not left and not right for left, right in zip(review_truth, review_pred))
    fn = sum(left and not right for left, right in zip(review_truth, review_pred))
    unknown_truth = [value == "unknown" for value in expected]
    unknown_correct = sum(left and right == "unknown" for left, right in zip(unknown_truth, predicted))
    return {
        "accuracy": round(accuracy, 6),
        "review_precision": round(tp / (tp + fp), 6) if tp + fp else 1.0,
        "review_recall": round(tp / (tp + fn), 6) if tp + fn else 1.0,
        "false_positive_rate": round(fp / (fp + tn), 6) if fp + tn else 0.0,
        "unknown_recall": round(unknown_correct / sum(unknown_truth), 6) if any(unknown_truth) else 1.0,
        "errors": sum(left != right for left, right in zip(expected, predicted)),
    }


def evaluate(*, seed: int = 20261220) -> dict[str, Any]:
    windows = generate_windows(seed=seed)
    features = [extract_features(window) for window in windows]
    training = [item for item in features if item.day <= 89]
    validation = [item for item in features if 90 <= item.day <= 119]
    test = [item for item in features if item.day >= 120]
    environmental = EnvironmentalModel()
    baseline = RawFrequencyBaseline()
    environmental.fit(training, validation)
    baseline.fit(training, validation)
    expected = [item.expected_decision for item in test]
    environmental_decisions = [environmental.decide(item) for item in test]
    baseline_decisions = [baseline.decide(item) for item in test]

    per_asset = []
    for asset_id in ASSETS:
        indexes = [index for index, item in enumerate(test) if item.asset_id == asset_id]
        per_asset.append({
            "asset_id": asset_id,
            "archetype": ASSETS[asset_id][0],
            "test_windows": len(indexes),
            "expected_review_windows": sum(expected[index] == "review" for index in indexes),
            "expected_unknown_windows": sum(expected[index] == "unknown" for index in indexes),
            "environmental_model": _metrics(
                [expected[index] for index in indexes],
                [environmental_decisions[index] for index in indexes],
            ),
            "raw_baseline": _metrics(
                [expected[index] for index in indexes],
                [baseline_decisions[index] for index in indexes],
            ),
        })

    return {
        "project": "CUSTOS",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "dataset": {
            "windows": len(windows),
            "assets": len(ASSETS),
            "samples_per_window": WINDOW_SAMPLES,
            "train": {"days": "0-89", "windows": len(training)},
            "validation": {"days": "90-119", "windows": len(validation)},
            "test": {"days": "120-179", "windows": len(test)},
        },
        "thresholds": {
            "environmentally_normalized": round(environmental.threshold, 6),
            "raw_frequency_baseline": round(baseline.threshold, 6),
        },
        "test_metrics": {
            "environmental_model": _metrics(expected, environmental_decisions),
            "raw_frequency_baseline": _metrics(expected, baseline_decisions),
        },
        "asset_results": per_asset,
        "data_contract": {
            "benchmark": "synthetic vibration only",
            "invias_adapter": "local public inventory metadata only",
            "automated_closure_decision": False,
            "damage_confirmation": False,
        },
        "limitations": [
            "All vibration windows, damage labels and asset identifiers are synthetic.",
            "The signal model is a simplified modal mixture and is not a finite-element bridge model.",
            "Public inventory metadata supplies context and does not provide damage labels.",
            "A review score cannot establish structural damage or replace a professional inspection.",
        ],
    }


def main() -> None:
    output = Path("custos-report.json")
    output.write_text(json.dumps(evaluate(), indent=2) + "\n", encoding="utf-8")
    print(f"wrote {output}")


if __name__ == "__main__":
    main()
