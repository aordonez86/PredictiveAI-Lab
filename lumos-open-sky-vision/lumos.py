"""Privacy-bounded open-sky candidate classification benchmark.

The module generates anonymous synthetic image candidates and classifies each
frame independently. It deliberately contains no identity, trajectory,
geolocation, targeting, or response logic.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import cos, exp, log, pi, sin, sqrt
from random import Random
from statistics import mean
from typing import Sequence


KNOWN_CLASSES = ("drone", "bird", "aircraft")
ALL_CLASSES = KNOWN_CLASSES + ("unknown",)


@dataclass(frozen=True)
class SkyFrame:
    frame_id: str
    session_id: str
    pixels: tuple[tuple[float, ...], ...]
    label: str


@dataclass(frozen=True)
class OpenSetModel:
    feature_names: tuple[str, ...]
    centers: dict[str, tuple[float, ...]]
    scales: tuple[float, ...]
    temperature: float = 1.0
    distance_threshold: float = 3.0
    confidence_threshold: float = 0.45

    def distances(self, frame: SkyFrame) -> dict[str, float]:
        vector = feature_vector(frame.pixels)
        return {
            label: sqrt(sum(((value - center) / scale) ** 2
                            for value, center, scale in zip(vector, centroid, self.scales)) / len(vector))
            for label, centroid in self.centers.items()
        }

    def known_probabilities(self, frame: SkyFrame) -> dict[str, float]:
        return self.probabilities_from_distances(self.distances(frame))

    def probabilities_from_distances(self, distances: dict[str, float]) -> dict[str, float]:
        logits = {label: -distance / self.temperature for label, distance in distances.items()}
        maximum = max(logits.values())
        weights = {label: exp(value - maximum) for label, value in logits.items()}
        total = sum(weights.values())
        return {label: value / total for label, value in weights.items()}

    def predict(self, frame: SkyFrame) -> tuple[str, dict[str, float]]:
        distances = self.distances(frame)
        return self.predict_from_distances(distances)

    def predict_from_distances(self, distances: dict[str, float]) -> tuple[str, dict[str, float]]:
        known = self.probabilities_from_distances(distances)
        best_label = max(known, key=known.get)
        best_probability = known[best_label]
        minimum_distance = distances[best_label]
        rejected = minimum_distance > self.distance_threshold or best_probability < self.confidence_threshold
        distance_signal = _sigmoid((minimum_distance - self.distance_threshold) / 0.45)
        raw_unknown_probability = max(1.0 - best_probability, distance_signal)
        unknown_probability = (max(0.55, raw_unknown_probability) if rejected
                               else min(0.18, 0.30 * raw_unknown_probability))
        probabilities = {label: value * (1.0 - unknown_probability) for label, value in known.items()}
        probabilities["unknown"] = unknown_probability
        normalizer = sum(probabilities.values())
        probabilities = {label: value / normalizer for label, value in probabilities.items()}
        return ("unknown" if rejected else best_label), probabilities


def _sigmoid(value: float) -> float:
    value = max(-40.0, min(40.0, value))
    return 1.0 / (1.0 + exp(-value))


def _shape_value(label: str, x: float, y: float, variant: float) -> float:
    """Return a simple silhouette intensity at centered normalized coordinates."""
    if label == "drone":
        body = abs(x) < 0.13 and abs(y) < 0.10
        arms = (abs(y - 0.58 * x) < 0.055 or abs(y + 0.58 * x) < 0.055) and abs(x) < 0.48
        rotors = any((x - sx) ** 2 + (y - sy) ** 2 < (0.105 + 0.015 * variant) ** 2
                     for sx in (-0.42, 0.42) for sy in (-0.25, 0.25))
        return 1.0 if body or arms or rotors else 0.0
    if label == "bird":
        wing_curve = 0.16 + (0.42 + 0.08 * variant) * abs(x)
        wings = abs(abs(y) - wing_curve) < 0.065 and abs(x) < 0.58
        body = abs(x) < 0.08 and abs(y) < 0.22
        return 1.0 if wings or body else 0.0
    if label == "aircraft":
        fuselage = abs(x) < 0.07 and -0.58 < y < 0.58
        wings = abs(y + 0.02) < 0.07 and abs(x) < 0.52
        tail = 0.30 < y < 0.50 and abs(x) < 0.24
        return 1.0 if fuselage or wings or tail else 0.0
    shape = int(abs(variant) * 10) % 3
    if shape == 0:
        radius = sqrt(x * x + y * y)
        return 1.0 if 0.24 < radius < 0.39 else 0.0
    if shape == 1:
        return 1.0 if abs(x) + abs(y) < 0.43 else 0.0
    return 1.0 if (x + 0.3) ** 2 + y**2 < 0.12 or (x - 0.25) ** 2 + (y - 0.15) ** 2 < 0.08 else 0.0


def _blur(grid: list[list[float]], strength: float) -> list[list[float]]:
    if strength <= 0:
        return grid
    size = len(grid)
    result = [[0.0] * size for _ in range(size)]
    for row in range(size):
        for column in range(size):
            neighbors = [grid[y][x] for y in range(max(0, row - 1), min(size, row + 2))
                         for x in range(max(0, column - 1), min(size, column + 2))]
            result[row][column] = (1 - strength) * grid[row][column] + strength * mean(neighbors)
    return result


def generate_frame(index: int, session_id: str, seed: int, label: str, size: int = 24,
                   shift: float = 0.0) -> SkyFrame:
    if label not in ALL_CLASSES:
        raise ValueError(f"unsupported class {label}")
    if size < 16:
        raise ValueError("size must be at least 16")
    rng = Random(seed)
    session_rng = Random(f"{session_id}-style")
    angle = rng.uniform(-0.42, 0.42) + session_rng.uniform(-0.08, 0.08)
    scale = rng.uniform(0.72, 1.0 - min(0.15, shift * 0.04))
    cx = rng.uniform(-0.12, 0.12)
    cy = rng.uniform(-0.12, 0.12)
    variant = rng.uniform(-1.0, 1.0)
    contrast = session_rng.uniform(0.62, 0.93) - 0.04 * shift
    noise = session_rng.uniform(0.025, 0.06) + 0.015 * shift
    gradient = session_rng.uniform(-0.06, 0.06)
    pixels = []
    for row in range(size):
        output_row = []
        for column in range(size):
            px = 2 * column / (size - 1) - 1 - cx
            py = 2 * row / (size - 1) - 1 - cy
            rotated_x = (cos(angle) * px + sin(angle) * py) / scale
            rotated_y = (-sin(angle) * px + cos(angle) * py) / scale
            silhouette = _shape_value(label, rotated_x, rotated_y, variant)
            background = 0.10 + gradient * py + 0.025 * sin(3 * px + session_rng.random())
            output_row.append(max(0.0, min(1.0, background + contrast * silhouette + rng.gauss(0, noise))))
        pixels.append(output_row)
    pixels = _blur(pixels, min(0.65, session_rng.uniform(0.05, 0.28) + 0.09 * shift))
    return SkyFrame(f"F{index:06d}", session_id,
                    tuple(tuple(round(value, 5) for value in row) for row in pixels), label)


def generate_partition(session_start: int, sessions: int, frames_per_session: int, seed: int,
                       shift: float = 0.0) -> list[SkyFrame]:
    if sessions < 1 or frames_per_session < 1:
        raise ValueError("sessions and frames_per_session must be positive")
    rng = Random(seed)
    frames = []
    for session_offset in range(sessions):
        session_id = f"S{session_start + session_offset:04d}"
        labels = [ALL_CLASSES[(frame_index + session_offset) % len(ALL_CLASSES)]
                  for frame_index in range(frames_per_session)]
        rng.shuffle(labels)
        for frame_index, label in enumerate(labels):
            absolute = (session_start + session_offset) * frames_per_session + frame_index
            frames.append(generate_frame(absolute, session_id, rng.randrange(1, 2**31), label, shift=shift))
    return frames


def _mask(pixels: Sequence[Sequence[float]]) -> list[list[int]]:
    values = [value for row in pixels for value in row]
    average = mean(values)
    deviation = sqrt(mean((value - average) ** 2 for value in values))
    threshold = average + 1.2 * deviation
    return [[int(value >= threshold) for value in row] for row in pixels]


FEATURE_NAMES = (
    "log_aspect", "density", "area_fraction", "horizontal_symmetry", "vertical_symmetry",
    "center_fraction", "edge_fraction", "moment_x", "moment_y", "moment_xy",
    "top_fraction", "right_fraction", "row_peak_count", "column_peak_count",
)


def feature_vector(pixels: Sequence[Sequence[float]]) -> tuple[float, ...]:
    mask = _mask(pixels)
    size = len(mask)
    active = [(x, y) for y, row in enumerate(mask) for x, value in enumerate(row) if value]
    if not active:
        return (0.0,) * len(FEATURE_NAMES)
    min_x, max_x = min(x for x, _ in active), max(x for x, _ in active)
    min_y, max_y = min(y for _, y in active), max(y for _, y in active)
    width, height = max_x - min_x + 1, max_y - min_y + 1
    active_set = set(active)
    count = len(active)
    center_x = mean(x for x, _ in active)
    center_y = mean(y for _, y in active)
    horizontal_matches = sum(((min_x + max_x - x, y) in active_set) for x, y in active) / count
    vertical_matches = sum(((x, min_y + max_y - y) in active_set) for x, y in active) / count
    center_fraction = sum(abs(x - center_x) <= width * 0.18 and abs(y - center_y) <= height * 0.18
                          for x, y in active) / count
    edge_fraction = sum(x in (min_x, max_x) or y in (min_y, max_y) for x, y in active) / count
    moment_x = mean(((x - center_x) / width) ** 2 for x, _ in active)
    moment_y = mean(((y - center_y) / height) ** 2 for _, y in active)
    moment_xy = mean(((x - center_x) / width) * ((y - center_y) / height) for x, y in active)
    top_fraction = sum(y < center_y for _, y in active) / count
    right_fraction = sum(x > center_x for x, _ in active) / count
    row_counts = [sum(row) for row in mask]
    column_counts = [sum(mask[y][x] for y in range(size)) for x in range(size)]
    row_peaks = sum(row_counts[i] > row_counts[i - 1] and row_counts[i] >= row_counts[i + 1]
                    for i in range(1, size - 1)) / size
    column_peaks = sum(column_counts[i] > column_counts[i - 1] and column_counts[i] >= column_counts[i + 1]
                       for i in range(1, size - 1)) / size
    return (
        log(width / height), count / (width * height), count / (size * size),
        horizontal_matches, vertical_matches, center_fraction, edge_fraction,
        moment_x, moment_y, moment_xy, top_fraction, right_fraction, row_peaks, column_peaks,
    )


def fit_model(frames: Sequence[SkyFrame]) -> OpenSetModel:
    known = [frame for frame in frames if frame.label in KNOWN_CLASSES]
    if not known:
        raise ValueError("training requires known-class frames")
    vectors = [(frame.label, feature_vector(frame.pixels)) for frame in known]
    centers = {
        label: tuple(mean(vector[index] for item_label, vector in vectors if item_label == label)
                     for index in range(len(FEATURE_NAMES)))
        for label in KNOWN_CLASSES
    }
    scales = []
    for index in range(len(FEATURE_NAMES)):
        values = [vector[index] for _, vector in vectors]
        average = mean(values)
        scales.append(max(0.015, sqrt(mean((value - average) ** 2 for value in values))))
    return OpenSetModel(FEATURE_NAMES, centers, tuple(scales))


def _macro_f1(labels: Sequence[str], predictions: Sequence[str]) -> float:
    scores = []
    for label in ALL_CLASSES:
        tp = sum(truth == label and prediction == label for truth, prediction in zip(labels, predictions))
        fp = sum(truth != label and prediction == label for truth, prediction in zip(labels, predictions))
        fn = sum(truth == label and prediction != label for truth, prediction in zip(labels, predictions))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        scores.append(2 * precision * recall / (precision + recall) if precision + recall else 0.0)
    return mean(scores)


def tune_open_set(model: OpenSetModel, calibration: Sequence[SkyFrame]) -> OpenSetModel:
    best = None
    labels = [frame.label for frame in calibration]
    cached_distances = [model.distances(frame) for frame in calibration]
    for temperature in (0.35, 0.55, 0.8, 1.1, 1.5):
        for distance_threshold in (1.0, 1.35, 1.7, 2.1, 2.6, 3.2, 4.0):
            for confidence_threshold in (0.34, 0.40, 0.47, 0.55, 0.63):
                candidate = OpenSetModel(model.feature_names, model.centers, model.scales, temperature,
                                         distance_threshold, confidence_threshold)
                outputs = [candidate.predict_from_distances(distances) for distances in cached_distances]
                predictions = [output[0] for output in outputs]
                bird_false_alarm = sum(truth == "bird" and prediction == "drone"
                                       for truth, prediction in zip(labels, predictions)) / max(1, labels.count("bird"))
                brier = mean(sum((output[1][label] - int(truth == label)) ** 2 for label in ALL_CLASSES)
                             for truth, output in zip(labels, outputs)) / len(ALL_CLASSES)
                objective = _macro_f1(labels, predictions) - 0.75 * bird_false_alarm - 0.2 * brier
                key = (objective, -bird_false_alarm, -distance_threshold)
                if best is None or key > best[0]:
                    best = (key, candidate)
    assert best is not None
    return best[1]


def _average_precision(labels: Sequence[int], scores: Sequence[float]) -> float:
    positives = sum(labels)
    if not positives:
        return 0.0
    hits = 0
    total = 0.0
    for rank, (_, label) in enumerate(sorted(zip(scores, labels), reverse=True), 1):
        if label:
            hits += 1
            total += hits / rank
    return total / positives


def evaluate(model: OpenSetModel, frames: Sequence[SkyFrame]) -> dict[str, object]:
    labels = [frame.label for frame in frames]
    outputs = [model.predict(frame) for frame in frames]
    predictions = [output[0] for output in outputs]
    probabilities = [output[1] for output in outputs]
    per_class = {}
    for label in ALL_CLASSES:
        tp = sum(truth == label and prediction == label for truth, prediction in zip(labels, predictions))
        fp = sum(truth != label and prediction == label for truth, prediction in zip(labels, predictions))
        fn = sum(truth == label and prediction != label for truth, prediction in zip(labels, predictions))
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        per_class[label] = {
            "precision": precision,
            "recall": recall,
            "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        }
    accuracy = sum(truth == prediction for truth, prediction in zip(labels, predictions)) / len(labels)
    brier = mean(sum((probability[label] - int(truth == label)) ** 2 for label in ALL_CLASSES)
                 for truth, probability in zip(labels, probabilities)) / len(ALL_CLASSES)
    ece = 0.0
    for lower in (0.0, 0.2, 0.4, 0.6, 0.8):
        indices = [index for index, (prediction, probability) in enumerate(zip(predictions, probabilities))
                   if lower <= probability[prediction] < lower + 0.2 or (lower == 0.8 and probability[prediction] == 1.0)]
        if indices:
            confidence = mean(probabilities[index][predictions[index]] for index in indices)
            correctness = mean(labels[index] == predictions[index] for index in indices)
            ece += len(indices) / len(labels) * abs(confidence - correctness)
    bird_count = max(1, labels.count("bird"))
    return {
        "metrics": {
            "accuracy": accuracy,
            "macro_f1": mean(item["f1"] for item in per_class.values()),
            "drone_average_precision": _average_precision([int(label == "drone") for label in labels],
                                                           [item["drone"] for item in probabilities]),
            "bird_to_drone_rate": sum(truth == "bird" and prediction == "drone"
                                       for truth, prediction in zip(labels, predictions)) / bird_count,
            "brier": brier,
            "ece": ece,
        },
        "per_class": per_class,
        "confusion": {truth: {prediction: sum(a == truth and b == prediction for a, b in zip(labels, predictions))
                               for prediction in ALL_CLASSES} for truth in ALL_CLASSES},
    }
