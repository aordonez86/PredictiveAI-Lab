"""Synthetic battery health screening for civil backup-power maintenance."""

from __future__ import annotations

from dataclasses import dataclass
from math import exp, sin, sqrt
from random import Random
from statistics import mean, median
from typing import Callable, Sequence


ANOMALIES = ("thermal_rise", "resistance_growth", "cooling_loss", "sensor_dropout")


@dataclass(frozen=True)
class BatterySeries:
    series_id: str
    cell_group: str
    ambient_temperature: float
    temperature: tuple[float | None, ...]
    voltage: tuple[float | None, ...]
    current: tuple[float | None, ...]
    impedance: tuple[float | None, ...]
    anomaly: str
    onset: int | None

    @property
    def label(self) -> int:
        return int(self.anomaly != "clean")

    def prefix(self, length: int) -> "BatterySeries":
        if not 1 <= length <= len(self.temperature):
            raise ValueError("invalid prefix length")
        return BatterySeries(self.series_id, self.cell_group, self.ambient_temperature,
                             self.temperature[:length], self.voltage[:length], self.current[:length],
                             self.impedance[:length], self.anomaly,
                             self.onset if self.onset is not None and self.onset < length else None)


@dataclass(frozen=True)
class RobustHealthModel:
    feature_names: tuple[str, ...]
    centers: tuple[float, ...]
    scales: tuple[float, ...]

    def score(self, series: BatterySeries) -> float:
        vector = feature_vector(series)
        z_scores = [abs(value - center) / scale for value, center, scale in zip(vector, self.centers, self.scales)]
        return max(z_scores) + 0.20 * sum(sorted(z_scores, reverse=True)[1:3])


def generate_series(index: int, cell_group: str, seed: int, anomaly: str = "clean", length: int = 96,
                    shift: float = 0.0, severity: float = 1.0) -> BatterySeries:
    if anomaly != "clean" and anomaly not in ANOMALIES:
        raise ValueError(f"unsupported anomaly {anomaly}")
    if length < 48:
        raise ValueError("length must be at least 48")
    rng = Random(seed)
    group_rng = Random(f"{cell_group}-profile")
    ambient = group_rng.uniform(20.0, 29.0) + 1.2 * shift
    base_resistance = group_rng.uniform(0.038, 0.058)
    thermal_response = group_rng.uniform(0.16, 0.25)
    onset = rng.randint(length // 2, int(length * 0.72)) if anomaly != "clean" else None
    temperatures: list[float | None] = []
    voltages: list[float | None] = []
    currents: list[float | None] = []
    impedances: list[float | None] = []
    previous_temperature = ambient + 0.8
    for step in range(length):
        state_of_charge = max(0.12, 0.94 - 0.0075 * step)
        current = 3.5 + 1.8 * sin(step / 7.0 + group_rng.random()) + rng.gauss(0, 0.28 + 0.05 * shift)
        current = max(0.4, current)
        resistance = base_resistance + 0.004 * (1 - state_of_charge) + rng.gauss(0, 0.0007 + 0.0002 * shift)
        voltage = 3.05 + 1.20 * state_of_charge - resistance * current + rng.gauss(0, 0.012 + 0.004 * shift)
        target_temperature = ambient + 0.6 + thermal_response * current
        temperature = previous_temperature + 0.32 * (target_temperature - previous_temperature) + rng.gauss(0, 0.10 + 0.025 * shift)
        if onset is not None and step >= onset:
            progress = (step - onset + 1) / (length - onset)
            if anomaly == "thermal_rise":
                temperature += severity * (0.10 * (step - onset) + 2.3 * progress**2)
            elif anomaly == "resistance_growth":
                resistance += severity * (0.0007 * (step - onset) + 0.012 * progress)
                voltage -= severity * resistance * current * (0.7 + progress)
            elif anomaly == "cooling_loss":
                temperature += severity * progress * (2.0 + 0.55 * current)
            elif anomaly == "sensor_dropout" and (step - onset) % max(2, int(6 / severity)) == 0:
                temperature = None
                if (step - onset) % 4 == 0:
                    voltage = None
        temperatures.append(None if temperature is None else round(temperature, 5))
        voltages.append(None if voltage is None else round(voltage, 6))
        currents.append(round(current, 6))
        impedances.append(round(resistance, 7))
        if temperature is not None:
            previous_temperature = temperature
    return BatterySeries(f"B{index:05d}", cell_group, round(ambient, 4), tuple(temperatures), tuple(voltages),
                         tuple(currents), tuple(impedances), anomaly, onset)


def generate_partition(start: int, count: int, seed: int, anomaly_rate: float, shift: float = 0.0,
                       severity_range: tuple[float, float] = (0.65, 1.25)) -> list[BatterySeries]:
    if not 0 <= anomaly_rate <= 1:
        raise ValueError("anomaly_rate must be between zero and one")
    rng = Random(seed)
    series = []
    for offset in range(count):
        anomaly = rng.choice(ANOMALIES) if rng.random() < anomaly_rate else "clean"
        severity = rng.uniform(*severity_range) if anomaly != "clean" else 1.0
        group = f"G{start // 1000:02d}-{offset // 6:03d}"
        series.append(generate_series(start + offset, group, rng.randrange(1, 2**31), anomaly,
                                      shift=shift, severity=severity))
    return series


def _valid(values: Sequence[float | None]) -> list[float]:
    return [value for value in values if value is not None]


def _slope(values: Sequence[float | None]) -> float:
    points = [(index, value) for index, value in enumerate(values) if value is not None]
    if len(points) < 3:
        return 0.0
    center_x = mean(index for index, _ in points)
    center_y = mean(value for _, value in points)
    denominator = sum((index - center_x) ** 2 for index, _ in points)
    return sum((index - center_x) * (value - center_y) for index, value in points) / denominator if denominator else 0.0


def _std(values: Sequence[float | None]) -> float:
    valid = _valid(values)
    if not valid:
        return 0.0
    average = mean(valid)
    return sqrt(mean((value - average) ** 2 for value in valid))


def _correlation(left: Sequence[float | None], right: Sequence[float | None]) -> float:
    pairs = [(a, b) for a, b in zip(left, right) if a is not None and b is not None]
    if len(pairs) < 3:
        return 0.0
    mean_left = mean(a for a, _ in pairs)
    mean_right = mean(b for _, b in pairs)
    numerator = sum((a - mean_left) * (b - mean_right) for a, b in pairs)
    denominator = sqrt(sum((a - mean_left) ** 2 for a, _ in pairs) * sum((b - mean_right) ** 2 for _, b in pairs))
    return numerator / denominator if denominator else 0.0


FEATURE_NAMES = (
    "missing_fraction", "maximum_temperature_rise", "temperature_slope", "temperature_acceleration",
    "impedance_slope", "voltage_slope", "temperature_variability", "voltage_variability",
    "impedance_variability", "temperature_current_correlation", "voltage_current_correlation",
    "mean_impedance",
)


def feature_vector(series: BatterySeries, window: int = 24) -> tuple[float, ...]:
    temperature = series.temperature[-window:]
    voltage = series.voltage[-window:]
    current = series.current[-window:]
    impedance = series.impedance[-window:]
    valid_temperature = _valid(temperature)
    first_half = temperature[:window // 2]
    second_half = temperature[window // 2:]
    temperature_acceleration = _slope(second_half) - _slope(first_half)
    total_values = len(temperature) + len(voltage) + len(current) + len(impedance)
    present_values = sum(value is not None for channel in (temperature, voltage, current, impedance) for value in channel)
    return (
        1 - present_values / total_values,
        max(valid_temperature, default=series.ambient_temperature) - series.ambient_temperature,
        _slope(temperature),
        temperature_acceleration,
        _slope(impedance),
        _slope(voltage),
        _std(temperature),
        _std(voltage),
        _std(impedance),
        _correlation(temperature, current),
        _correlation(voltage, current),
        mean(_valid(impedance)) if _valid(impedance) else 0.0,
    )


def fit_model(clean_series: Sequence[BatterySeries]) -> RobustHealthModel:
    if not clean_series or any(item.label for item in clean_series):
        raise ValueError("fit requires clean series")
    vectors = [feature_vector(item.prefix(end)) for item in clean_series for end in range(48, len(item.temperature) + 1, 12)]
    centers = tuple(median(column) for column in zip(*vectors))
    scales = []
    for index, center in enumerate(centers):
        deviations = [abs(vector[index] - center) for vector in vectors]
        scales.append(max(1e-5, 1.4826 * median(deviations)))
    return RobustHealthModel(FEATURE_NAMES, centers, tuple(scales))


def prefix_scores(model: RobustHealthModel, series: BatterySeries) -> list[tuple[int, float]]:
    return [(end, model.score(series.prefix(end))) for end in range(48, len(series.temperature) + 1, 6)]


def temperature_score(series: BatterySeries) -> float:
    values = _valid(series.temperature)
    return max(values, default=series.ambient_temperature) - series.ambient_temperature


def _binary_metrics(labels: Sequence[int], predictions: Sequence[bool]) -> dict[str, float]:
    tp = sum(label and prediction for label, prediction in zip(labels, predictions))
    fp = sum(not label and prediction for label, prediction in zip(labels, predictions))
    tn = sum(not label and not prediction for label, prediction in zip(labels, predictions))
    fn = sum(label and not prediction for label, prediction in zip(labels, predictions))
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "false_positive_rate": fp / (fp + tn) if fp + tn else 0.0,
    }


def _tune_from_scores(labels: Sequence[int], scores: Sequence[float], max_fpr: float) -> float:
    best = None
    for threshold in sorted(set(scores)):
        metrics = _binary_metrics(labels, [score >= threshold for score in scores])
        if metrics["false_positive_rate"] <= max_fpr:
            key = (metrics["f1"], metrics["recall"], -threshold)
            if best is None or key > best[0]:
                best = (key, threshold)
    return best[1] if best else max(scores)


def tune_threshold(model: RobustHealthModel, calibration: Sequence[BatterySeries], max_fpr: float = 0.06) -> float:
    scores = [max(score for _, score in prefix_scores(model, item)) for item in calibration]
    return _tune_from_scores([item.label for item in calibration], scores, max_fpr)


def tune_temperature_threshold(calibration: Sequence[BatterySeries], max_fpr: float = 0.06) -> float:
    return _tune_from_scores([item.label for item in calibration], [temperature_score(item) for item in calibration], max_fpr)


def _average_precision(labels: Sequence[int], scores: Sequence[float]) -> float:
    positives = sum(labels)
    hits = 0
    total = 0.0
    for rank, (_, label) in enumerate(sorted(zip(scores, labels), reverse=True), 1):
        if label:
            hits += 1
            total += hits / rank
    return total / positives if positives else 0.0


def evaluate(model: RobustHealthModel, threshold: float, series: Sequence[BatterySeries],
             score_function: Callable[[BatterySeries], float] | None = None) -> dict[str, object]:
    if score_function is None:
        traces = [prefix_scores(model, item) for item in series]
        scores = [max(score for _, score in trace) for trace in traces]
        first_alerts = [next((end for end, score in trace if score >= threshold), None) for trace in traces]
    else:
        traces = [[(end, score_function(item.prefix(end))) for end in range(48, len(item.temperature) + 1, 6)]
                  for item in series]
        scores = [max(score for _, score in trace) for trace in traces]
        first_alerts = [next((end for end, score in trace if score >= threshold), None) for trace in traces]
    labels = [item.label for item in series]
    predictions = [score >= threshold for score in scores]
    metrics = _binary_metrics(labels, predictions)
    metrics["average_precision"] = _average_precision(labels, scores)
    metrics["false_alarms_per_100_series"] = 100 * sum(not label and prediction for label, prediction in zip(labels, predictions)) / max(1, sum(not label for label in labels))
    lead_steps = [len(item.temperature) - alert for item, alert, prediction in zip(series, first_alerts, predictions)
                  if item.label and prediction and alert is not None]
    metrics["median_warning_steps"] = median(lead_steps) if lead_steps else 0.0
    per_anomaly = {}
    for anomaly in ANOMALIES:
        subset = [prediction for item, prediction in zip(series, predictions) if item.anomaly == anomaly]
        per_anomaly[anomaly] = sum(subset) / len(subset) if subset else None
    return {"metrics": metrics, "per_anomaly_recall": per_anomaly}
