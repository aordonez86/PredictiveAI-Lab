"""SONORA leakage-aware synthetic acoustic detection benchmark.

The benchmark operates on anonymous acoustic windows. It does not record,
localize, transcribe, identify, or track people.
"""

from __future__ import annotations

from dataclasses import dataclass
import cmath
import math
import random
from typing import Sequence


LABELS = ("background", "drone")


@dataclass(frozen=True)
class AcousticWindow:
    window_id: str
    group_id: str
    label: str
    segment_index: int
    features: tuple[float, ...]


@dataclass(frozen=True)
class KNNModel:
    means: tuple[float, ...]
    scales: tuple[float, ...]
    rows: tuple[tuple[float, ...], ...]
    labels: tuple[int, ...]
    neighbors: int = 7

    def probability(self, sample: AcousticWindow) -> float:
        row = standardize(sample.features, self.means, self.scales)
        distances = sorted(
            (
                sum((left - right) ** 2 for left, right in zip(row, train_row)),
                label,
            )
            for train_row, label in zip(self.rows, self.labels)
        )[: self.neighbors]
        weighted_positive = 0.0
        weight_sum = 0.0
        for squared_distance, label in distances:
            weight = 1.0 / (math.sqrt(squared_distance) + 0.08)
            weighted_positive += weight * label
            weight_sum += weight
        return weighted_positive / weight_sum


def _fft(values: Sequence[complex]) -> list[complex]:
    length = len(values)
    if length == 1:
        return [values[0]]
    if length % 2:
        raise ValueError("FFT input length must be a power of two")
    even = _fft(values[0::2])
    odd = _fft(values[1::2])
    output = [0j] * length
    for index in range(length // 2):
        factor = cmath.exp(-2j * math.pi * index / length) * odd[index]
        output[index] = even[index] + factor
        output[index + length // 2] = even[index] - factor
    return output


def extract_features(window: Sequence[float]) -> tuple[float, ...]:
    if len(window) < 64 or len(window) & (len(window) - 1):
        raise ValueError("window length must be a power of two of at least 64")
    mean = sum(window) / len(window)
    centered = [value - mean for value in window]
    energy = sum(value * value for value in centered) / len(centered)
    rms = math.sqrt(energy)
    zero_crossing = sum(
        (centered[index] >= 0.0) != (centered[index - 1] >= 0.0)
        for index in range(1, len(centered))
    ) / (len(centered) - 1)

    spectrum = _fft([complex(value, 0.0) for value in centered])[: len(centered) // 2]
    powers = [abs(value) ** 2 for value in spectrum[1:]]
    total = max(sum(powers), 1e-12)
    normalized = [value / total for value in powers]
    centroid = sum((index + 1) * value for index, value in enumerate(normalized)) / len(normalized)
    entropy = -sum(value * math.log(max(value, 1e-12)) for value in normalized) / math.log(len(normalized))
    band_count = 12
    band_powers = []
    for band in range(band_count):
        start = band * len(normalized) // band_count
        end = (band + 1) * len(normalized) // band_count
        band_powers.append(sum(normalized[start:end]))

    denominator = max(sum(value * value for value in centered), 1e-12)
    autocorrelation = []
    for lag in (8, 16, 32):
        autocorrelation.append(
            sum(centered[index] * centered[index - lag] for index in range(lag, len(centered)))
            / denominator
        )
    return (rms, zero_crossing, centroid, entropy, *autocorrelation, *band_powers)


def _source_signal(
    rng: random.Random,
    label: str,
    *,
    group_index: int,
    length: int,
) -> list[float]:
    fingerprint_frequency = rng.uniform(0.025, 0.44)
    fingerprint_phase = rng.uniform(0.0, 2.0 * math.pi)
    class_phase = rng.uniform(0.0, 2.0 * math.pi)
    signal: list[float] = []
    colored = 0.0
    for index in range(length):
        colored = 0.78 * colored + rng.gauss(0.0, 0.38)
        fingerprint = 1.05 * math.sin(
            2.0 * math.pi * fingerprint_frequency * index + fingerprint_phase
        )
        if label == "drone":
            class_component = 0.36 * math.sin(2.0 * math.pi * 0.083 * index + class_phase)
            class_component += 0.20 * math.sin(2.0 * math.pi * 0.166 * index + class_phase / 2.0)
            background = rng.gauss(0.0, 0.46)
        elif label == "background":
            class_component = 0.16 * colored
            background = rng.gauss(0.0, 0.58)
        else:
            raise ValueError(f"unsupported label: {label}")
        slow_gain = 0.90 + 0.14 * math.sin(2.0 * math.pi * index / (620 + group_index * 3))
        signal.append(slow_gain * (fingerprint + class_component) + background)
    return signal


def generate_dataset(
    seed: int,
    *,
    groups_per_class: int = 20,
    windows_per_group: int = 18,
    window_length: int = 256,
    overlap: float = 0.5,
) -> list[AcousticWindow]:
    """Generate overlapping windows with explicit source-group identifiers."""

    if groups_per_class < 5 or windows_per_group < 3:
        raise ValueError("dataset requires at least five groups and three windows per group")
    if overlap != 0.5:
        raise ValueError("the frozen synthetic fixture uses exactly 50% overlap")
    step = int(window_length * (1.0 - overlap))
    rng = random.Random(seed)
    output: list[AcousticWindow] = []
    for label in LABELS:
        for group_index in range(groups_per_class):
            group_id = f"{label[:2]}-{group_index:03d}"
            source_rng = random.Random(rng.randrange(1, 2**31))
            source_length = window_length + (windows_per_group - 1) * step
            source = _source_signal(
                source_rng,
                label,
                group_index=group_index,
                length=source_length,
            )
            for segment_index in range(windows_per_group):
                start = segment_index * step
                values = source[start : start + window_length]
                output.append(
                    AcousticWindow(
                        window_id=f"synthetic-{seed}-{group_id}-{segment_index:03d}",
                        group_id=group_id,
                        label=label,
                        segment_index=segment_index,
                        features=extract_features(values),
                    )
                )
    rng.shuffle(output)
    return output


def standardize(
    row: Sequence[float],
    means: Sequence[float],
    scales: Sequence[float],
) -> tuple[float, ...]:
    return tuple((value - mean) / scale for value, mean, scale in zip(row, means, scales))


def fit_knn(samples: Sequence[AcousticWindow], *, neighbors: int = 7) -> KNNModel:
    if len(samples) < neighbors or {sample.label for sample in samples} != set(LABELS):
        raise ValueError("training data must contain both labels and enough rows")
    raw_rows = [sample.features for sample in samples]
    means = tuple(
        sum(row[column] for row in raw_rows) / len(raw_rows)
        for column in range(len(raw_rows[0]))
    )
    scales = []
    for column, mean in enumerate(means):
        variance = sum((row[column] - mean) ** 2 for row in raw_rows) / len(raw_rows)
        scales.append(max(math.sqrt(variance), 1e-6))
    rows = tuple(standardize(row, means, scales) for row in raw_rows)
    labels = tuple(int(sample.label == "drone") for sample in samples)
    return KNNModel(means, tuple(scales), rows, labels, neighbors)


def random_window_split(
    samples: Sequence[AcousticWindow],
    seed: int,
    *,
    train_fraction: float = 0.70,
) -> tuple[list[AcousticWindow], list[AcousticWindow]]:
    rows = list(samples)
    random.Random(seed).shuffle(rows)
    split = round(len(rows) * train_fraction)
    return rows[:split], rows[split:]


def group_disjoint_split(
    samples: Sequence[AcousticWindow],
    seed: int,
) -> tuple[list[AcousticWindow], list[AcousticWindow], list[AcousticWindow]]:
    """Create label-stratified 70/15/15 source-group partitions."""

    rng = random.Random(seed)
    partitions: dict[str, set[str]] = {"train": set(), "calibration": set(), "test": set()}
    for label in LABELS:
        groups = sorted({sample.group_id for sample in samples if sample.label == label})
        rng.shuffle(groups)
        train_end = max(1, round(0.70 * len(groups)))
        calibration_end = max(train_end + 1, round(0.85 * len(groups)))
        partitions["train"].update(groups[:train_end])
        partitions["calibration"].update(groups[train_end:calibration_end])
        partitions["test"].update(groups[calibration_end:])
    if any(partitions[left] & partitions[right] for left, right in (("train", "calibration"), ("train", "test"), ("calibration", "test"))):
        raise RuntimeError("group split leaked source intervals")
    return tuple(
        [sample for sample in samples if sample.group_id in partitions[name]]
        for name in ("train", "calibration", "test")
    )


def choose_threshold(probabilities: Sequence[float], truths: Sequence[int]) -> float:
    if len(probabilities) != len(truths) or not probabilities:
        raise ValueError("probabilities and truths must have equal non-zero length")
    candidates = [0.20 + 0.02 * index for index in range(31)]
    def cost(threshold: float) -> float:
        false_positives = sum(probability >= threshold and not truth for probability, truth in zip(probabilities, truths))
        false_negatives = sum(probability < threshold and truth for probability, truth in zip(probabilities, truths))
        negatives = sum(1 - truth for truth in truths)
        positives = sum(truths)
        return false_positives / negatives + false_negatives / positives
    return min(candidates, key=lambda threshold: (cost(threshold), threshold))


def average_precision(probabilities: Sequence[float], truths: Sequence[int]) -> float:
    positives = sum(truths)
    if positives == 0:
        raise ValueError("average precision requires a positive example")
    ranked = sorted(zip(probabilities, truths), key=lambda item: item[0], reverse=True)
    true_positives = 0
    accumulated = 0.0
    for rank, (_, truth) in enumerate(ranked, start=1):
        if truth:
            true_positives += 1
            accumulated += true_positives / rank
    return accumulated / positives


def expected_calibration_error(probabilities: Sequence[float], truths: Sequence[int], bins: int = 10) -> float:
    error = 0.0
    for bin_index in range(bins):
        lower = bin_index / bins
        upper = (bin_index + 1) / bins
        indices = [
            index for index, probability in enumerate(probabilities)
            if lower <= probability < upper or (bin_index == bins - 1 and probability == 1.0)
        ]
        if indices:
            confidence = sum(probabilities[index] for index in indices) / len(indices)
            observed = sum(truths[index] for index in indices) / len(indices)
            error += len(indices) / len(truths) * abs(confidence - observed)
    return error


def evaluate(
    model: KNNModel,
    samples: Sequence[AcousticWindow],
    *,
    threshold: float,
    windows_per_minute: int = 120,
) -> dict[str, float | int]:
    probabilities = [model.probability(sample) for sample in samples]
    truths = [int(sample.label == "drone") for sample in samples]
    predictions = [int(probability >= threshold) for probability in probabilities]
    positives = sum(truths)
    negatives = len(truths) - positives
    true_positives = sum(prediction and truth for prediction, truth in zip(predictions, truths))
    true_negatives = sum(not prediction and not truth for prediction, truth in zip(predictions, truths))
    false_positives = negatives - true_negatives
    recall = true_positives / positives
    specificity = true_negatives / negatives
    return {
        "windows": len(samples),
        "groups": len({sample.group_id for sample in samples}),
        "threshold": round(threshold, 6),
        "balanced_accuracy": round((recall + specificity) / 2.0, 6),
        "average_precision": round(average_precision(probabilities, truths), 6),
        "false_positive_rate": round(false_positives / negatives, 6),
        "false_alerts_per_minute": round(false_positives / negatives * windows_per_minute, 6),
        "recall": round(recall, 6),
        "ece": round(expected_calibration_error(probabilities, truths), 6),
    }


def evaluate_temporal_consolidation(
    model: KNNModel,
    samples: Sequence[AcousticWindow],
    *,
    threshold: float,
    required_consecutive: int = 3,
    cooldown_windows: int = 6,
) -> dict[str, float | int]:
    """Consolidate persistent window decisions into auditable alert events."""

    if required_consecutive <= 0 or cooldown_windows < 0:
        raise ValueError("persistence must be positive and cooldown non-negative")
    grouped: dict[str, list[tuple[AcousticWindow, float]]] = {}
    for sample in samples:
        grouped.setdefault(sample.group_id, []).append((sample, model.probability(sample)))

    alert_events = 0
    false_alert_events = 0
    background_windows = 0
    background_positive_windows = 0
    drone_groups = 0
    detected_drone_groups = 0
    for rows in grouped.values():
        rows.sort(key=lambda item: item[0].segment_index)
        label = rows[0][0].label
        if label == "drone":
            drone_groups += 1
        else:
            background_windows += len(rows)
        consecutive = 0
        cooldown = 0
        group_alerted = False
        previous_segment: int | None = None
        for sample, probability in rows:
            if label == "background" and probability >= threshold:
                background_positive_windows += 1
            if previous_segment is not None and sample.segment_index != previous_segment + 1:
                consecutive = 0
            previous_segment = sample.segment_index
            if cooldown:
                cooldown -= 1
                continue
            consecutive = consecutive + 1 if probability >= threshold else 0
            if consecutive >= required_consecutive:
                alert_events += 1
                group_alerted = True
                if label == "background":
                    false_alert_events += 1
                consecutive = 0
                cooldown = cooldown_windows
        if label == "drone" and group_alerted:
            detected_drone_groups += 1
    return {
        "required_consecutive_windows": required_consecutive,
        "cooldown_windows": cooldown_windows,
        "alert_events": alert_events,
        "false_alert_events": false_alert_events,
        "background_positive_windows_before_consolidation": background_positive_windows,
        "false_alert_events_per_1000_background_windows": round(
            1000.0 * false_alert_events / max(1, background_windows), 6
        ),
        "drone_groups": drone_groups,
        "detected_drone_groups": detected_drone_groups,
        "drone_group_detection_rate": round(
            detected_drone_groups / max(1, drone_groups), 6
        ),
        "background_alert_reduction": round(
            1.0 - false_alert_events / max(1, background_positive_windows), 6
        ),
    }


def perturb(samples: Sequence[AcousticWindow], seed: int, scale: float = 0.28) -> list[AcousticWindow]:
    rng = random.Random(seed)
    return [
        AcousticWindow(
            sample.window_id + "-stress",
            sample.group_id,
            sample.label,
            sample.segment_index,
            tuple(value + rng.gauss(0.0, scale) for value in sample.features),
        )
        for sample in samples
    ]


def run_benchmark(
    *,
    dataset_seed: int = 9201,
    split_seed: int = 9202,
    stress_seed: int = 9203,
    groups_per_class: int = 20,
    windows_per_group: int = 18,
) -> dict[str, object]:
    samples = generate_dataset(
        dataset_seed,
        groups_per_class=groups_per_class,
        windows_per_group=windows_per_group,
    )
    random_train, random_test = random_window_split(samples, split_seed)
    random_model = fit_knn(random_train)
    random_truths = [int(sample.label == "drone") for sample in random_test]
    random_probabilities = [random_model.probability(sample) for sample in random_test]
    random_threshold = choose_threshold(random_probabilities, random_truths)

    train, calibration, test = group_disjoint_split(samples, split_seed)
    group_model = fit_knn(train)
    calibration_probabilities = [group_model.probability(sample) for sample in calibration]
    calibration_truths = [int(sample.label == "drone") for sample in calibration]
    group_threshold = choose_threshold(calibration_probabilities, calibration_truths)
    stressed_test = perturb(test, stress_seed)
    group_metrics = evaluate(group_model, test, threshold=group_threshold)
    group_consolidation = evaluate_temporal_consolidation(
        group_model,
        test,
        threshold=group_threshold,
    )
    stress_metrics = evaluate(group_model, stressed_test, threshold=group_threshold)
    stress_consolidation = evaluate_temporal_consolidation(
        group_model,
        stressed_test,
        threshold=group_threshold,
    )

    random_train_groups = {sample.group_id for sample in random_train}
    random_test_groups = {sample.group_id for sample in random_test}
    return {
        "project": "SONORA",
        "version": "1.1.0",
        "evidence": "seeded synthetic overlapping acoustic windows",
        "seeds": {"dataset": dataset_seed, "split": split_seed, "stress": stress_seed},
        "dataset": {
            "windows": len(samples),
            "source_groups": len({sample.group_id for sample in samples}),
            "window_overlap": 0.5,
            "window_duration_assumption_seconds": 1.0,
        },
        "leaky_random_window_split": {
            **evaluate(random_model, random_test, threshold=random_threshold),
            "groups_shared_between_train_and_test": len(random_train_groups & random_test_groups),
            "valid_for_model_selection": False,
        },
        "group_disjoint_split": {
            **group_metrics,
            "train_groups": len({sample.group_id for sample in train}),
            "calibration_groups": len({sample.group_id for sample in calibration}),
            "test_groups": len({sample.group_id for sample in test}),
            "groups_shared_between_partitions": 0,
            "valid_for_model_selection": True,
            "temporal_consolidation": group_consolidation,
        },
        "group_disjoint_feature_noise_stress": {
            **stress_metrics,
            "temporal_consolidation": stress_consolidation,
        },
        "limitations": [
            "All committed audio-derived features come from synthetic waveforms.",
            "The public ITU ARIS corpus has not been executed for committed results.",
            "False alerts per minute assume consecutive one-second windows with 50 percent overlap.",
            "Feature-noise stress is a controlled perturbation, not a recording environment.",
        ],
    }

