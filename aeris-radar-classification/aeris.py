"""AERIS synthetic radar classification and open-set rejection benchmark.

The committed benchmark contains anonymous, synthetic IQ windows only. It has
no coordinates, trajectories, identities, intent inference, or response logic.
"""

from __future__ import annotations

from dataclasses import dataclass
import cmath
import math
import random
from typing import Iterable, Sequence


KNOWN_LABELS = ("bird", "drone")
ALL_LABELS = ("bird", "drone", "unknown")
CONDITIONS = ("nominal", "low_snr", "clutter_shift")


@dataclass(frozen=True)
class RadarSample:
    sample_id: str
    label: str
    condition: str
    iq: tuple[complex, ...]


@dataclass(frozen=True)
class PrototypeModel:
    feature_means: tuple[float, ...]
    feature_scales: tuple[float, ...]
    centroids: dict[str, tuple[float, ...]]

    def distances(self, sample: RadarSample) -> dict[str, float]:
        row = standardize(extract_features(sample.iq), self.feature_means, self.feature_scales)
        return {
            label: euclidean(row, centroid)
            for label, centroid in self.centroids.items()
        }


def _noise(rng: random.Random, scale: float) -> complex:
    return complex(rng.gauss(0.0, scale), rng.gauss(0.0, scale))


def generate_iq(
    label: str,
    condition: str,
    rng: random.Random,
    *,
    length: int = 96,
) -> tuple[complex, ...]:
    """Create one controlled synthetic IQ window.

    The waveforms are pedagogical fixtures. They do not emulate a particular
    radar, airframe, site, or operational environment.
    """

    if label not in ALL_LABELS:
        raise ValueError(f"unsupported label: {label}")
    if condition not in CONDITIONS:
        raise ValueError(f"unsupported condition: {condition}")
    if length < 48:
        raise ValueError("length must be at least 48")

    carrier = rng.uniform(0.075, 0.16)
    phase = rng.uniform(0.0, 2.0 * math.pi)
    snr_scale = 0.34 if condition == "nominal" else 0.64
    clutter = 0.0 if condition != "clutter_shift" else rng.uniform(0.18, 0.34)
    unknown_frequencies = (rng.uniform(0.02, 0.07), rng.uniform(0.25, 0.42))
    output: list[complex] = []

    for index in range(length):
        time = index / length
        if label == "drone":
            modulation = 0.21 * math.sin(2.0 * math.pi * 7.0 * time)
            signal = cmath.exp(1j * (2.0 * math.pi * carrier * index + phase + modulation))
            signal += 0.42 * cmath.exp(1j * (2.0 * math.pi * (carrier + 0.115) * index + phase))
        elif label == "bird":
            wing = math.sin(2.0 * math.pi * (2.1 + rng.uniform(-0.08, 0.08)) * time)
            instantaneous = carrier + 0.045 * wing
            envelope = 0.72 + 0.36 * max(0.0, wing)
            signal = envelope * cmath.exp(1j * (2.0 * math.pi * instantaneous * index + phase))
        else:
            # A deliberately broad, intermittent fixture for testing rejection.
            # It represents no particular object or waveform family.
            cycle = (index + int(phase * 3.0)) % 19
            burst = 1.9 if cycle < 4 else 0.10
            first = cmath.exp(1j * (2.0 * math.pi * unknown_frequencies[0] * index + phase))
            second = cmath.exp(1j * (2.0 * math.pi * unknown_frequencies[1] * index - phase))
            signal = burst * (0.62 * first + 0.62 * second)

        clutter_component = clutter * cmath.exp(1j * 2.0 * math.pi * 0.025 * index)
        output.append(signal + clutter_component + _noise(rng, snr_scale))
    return tuple(output)


def generate_dataset(
    seed: int,
    *,
    samples_per_class_condition: int = 70,
) -> list[RadarSample]:
    if samples_per_class_condition <= 0:
        raise ValueError("samples_per_class_condition must be positive")
    rng = random.Random(seed)
    samples: list[RadarSample] = []
    for condition in CONDITIONS:
        for label in ALL_LABELS:
            for index in range(samples_per_class_condition):
                sample_seed = rng.randrange(1, 2**31)
                sample_rng = random.Random(sample_seed)
                samples.append(
                    RadarSample(
                        sample_id=f"synthetic-{seed}-{condition}-{label}-{index:04d}",
                        label=label,
                        condition=condition,
                        iq=generate_iq(label, condition, sample_rng),
                    )
                )
    rng.shuffle(samples)
    return samples


def extract_features(iq: Sequence[complex]) -> tuple[float, ...]:
    """Extract interpretable temporal and spectral summary features."""

    if len(iq) < 16:
        raise ValueError("IQ window is too short")
    amplitudes = [abs(value) for value in iq]
    mean_amplitude = sum(amplitudes) / len(amplitudes)
    amplitude_variance = sum((value - mean_amplitude) ** 2 for value in amplitudes) / len(amplitudes)
    amplitude_cv = math.sqrt(amplitude_variance) / max(mean_amplitude, 1e-9)

    bins = min(32, len(iq) // 2)
    powers: list[float] = []
    for frequency in range(1, bins + 1):
        coefficient = sum(
            value * cmath.exp(-2j * math.pi * frequency * index / len(iq))
            for index, value in enumerate(iq)
        )
        powers.append(abs(coefficient) ** 2)
    total_power = max(sum(powers), 1e-12)
    normalized = [power / total_power for power in powers]
    centroid = sum((index + 1) * power for index, power in enumerate(normalized)) / bins
    bandwidth = math.sqrt(
        sum((((index + 1) / bins) - centroid) ** 2 * power for index, power in enumerate(normalized))
    )
    entropy = -sum(power * math.log(max(power, 1e-12)) for power in normalized) / math.log(bins)
    peak_ratio = max(normalized)
    ordered = sorted(normalized, reverse=True)
    top_three = sum(ordered[:3])

    autocorrelations = []
    centered = [value - mean_amplitude for value in amplitudes]
    denominator = max(sum(value * value for value in centered), 1e-12)
    for lag in (4, 8, 12):
        autocorrelations.append(
            sum(centered[index] * centered[index - lag] for index in range(lag, len(centered)))
            / denominator
        )
    adjacent_change = sum(
        abs(amplitudes[index] - amplitudes[index - 1])
        for index in range(1, len(amplitudes))
    ) / ((len(amplitudes) - 1) * max(mean_amplitude, 1e-9))
    return (
        mean_amplitude,
        amplitude_cv,
        centroid,
        bandwidth,
        entropy,
        peak_ratio,
        top_three,
        adjacent_change,
        *autocorrelations,
    )


def standardize(
    row: Sequence[float],
    means: Sequence[float],
    scales: Sequence[float],
) -> tuple[float, ...]:
    return tuple((value - mean) / scale for value, mean, scale in zip(row, means, scales))


def euclidean(left: Sequence[float], right: Sequence[float]) -> float:
    return math.sqrt(sum((a - b) ** 2 for a, b in zip(left, right)))


def fit_model(samples: Sequence[RadarSample]) -> PrototypeModel:
    known = [sample for sample in samples if sample.label in KNOWN_LABELS]
    if len(known) < 20 or {sample.label for sample in known} != set(KNOWN_LABELS):
        raise ValueError("training data must contain both known labels")
    rows = [extract_features(sample.iq) for sample in known]
    means = tuple(sum(row[column] for row in rows) / len(rows) for column in range(len(rows[0])))
    scales = []
    for column, mean in enumerate(means):
        variance = sum((row[column] - mean) ** 2 for row in rows) / len(rows)
        scales.append(max(math.sqrt(variance), 1e-6))
    standardized = [standardize(row, means, scales) for row in rows]
    centroids = {}
    for label in KNOWN_LABELS:
        label_rows = [row for row, sample in zip(standardized, known) if sample.label == label]
        centroids[label] = tuple(
            sum(row[column] for row in label_rows) / len(label_rows)
            for column in range(len(label_rows[0]))
        )
    return PrototypeModel(means, tuple(scales), centroids)


def drone_probability(distances: dict[str, float], temperature: float = 1.0) -> float:
    bird_logit = -distances["bird"] / temperature
    drone_logit = -distances["drone"] / temperature
    maximum = max(bird_logit, drone_logit)
    bird_score = math.exp(bird_logit - maximum)
    drone_score = math.exp(drone_logit - maximum)
    return drone_score / (bird_score + drone_score)


def log_loss(model: PrototypeModel, samples: Sequence[RadarSample], temperature: float) -> float:
    known = [sample for sample in samples if sample.label in KNOWN_LABELS]
    losses = []
    for sample in known:
        probability = min(max(drone_probability(model.distances(sample), temperature), 1e-6), 1 - 1e-6)
        truth = int(sample.label == "drone")
        losses.append(-(truth * math.log(probability) + (1 - truth) * math.log(1 - probability)))
    return sum(losses) / len(losses)


def calibrate_temperature(model: PrototypeModel, samples: Sequence[RadarSample]) -> float:
    candidates = [0.25 + 0.05 * index for index in range(36)]
    return min(candidates, key=lambda value: (log_loss(model, samples, value), value))


def calibrate_rejection_threshold(model: PrototypeModel, samples: Sequence[RadarSample]) -> float:
    """Choose a threshold on held-out known and synthetic-unknown samples."""

    distances = [(min(model.distances(sample).values()), sample.label) for sample in samples]
    candidate_values = sorted({value for value, _ in distances})
    best: tuple[float, float] | None = None
    for threshold in candidate_values:
        known_rejections = sum(value > threshold and label in KNOWN_LABELS for value, label in distances)
        unknown_accepts = sum(value <= threshold and label == "unknown" for value, label in distances)
        known_count = sum(label in KNOWN_LABELS for _, label in distances)
        unknown_count = sum(label == "unknown" for _, label in distances)
        cost = 2.0 * known_rejections / known_count + unknown_accepts / unknown_count
        candidate = (cost, threshold)
        if best is None or candidate < best:
            best = candidate
    if best is None:
        raise ValueError("calibration samples cannot be empty")
    return best[1]


def predict(
    model: PrototypeModel,
    sample: RadarSample,
    *,
    rejection_threshold: float | None,
    temperature: float,
) -> tuple[str, float, float]:
    distances = model.distances(sample)
    closest_label, minimum_distance = min(distances.items(), key=lambda item: (item[1], item[0]))
    probability = drone_probability(distances, temperature)
    if rejection_threshold is not None and minimum_distance > rejection_threshold:
        return "unknown", probability, minimum_distance
    return closest_label, probability, minimum_distance


def expected_calibration_error(probabilities: Sequence[float], truths: Sequence[int], bins: int = 10) -> float:
    if len(probabilities) != len(truths) or not probabilities:
        raise ValueError("probabilities and truths must have equal non-zero length")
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


def wilson_interval(successes: int, trials: int, z_value: float = 1.959964) -> list[float]:
    if trials <= 0 or not 0 <= successes <= trials:
        raise ValueError("successes and trials are inconsistent")
    proportion = successes / trials
    denominator = 1.0 + z_value**2 / trials
    center = (proportion + z_value**2 / (2.0 * trials)) / denominator
    radius = z_value * math.sqrt(
        proportion * (1.0 - proportion) / trials + z_value**2 / (4.0 * trials**2)
    ) / denominator
    return [round(max(0.0, center - radius), 6), round(min(1.0, center + radius), 6)]


def evaluate_policy(
    model: PrototypeModel,
    samples: Sequence[RadarSample],
    *,
    rejection_threshold: float | None,
    temperature: float,
) -> dict[str, object]:
    predictions = [
        predict(
            model,
            sample,
            rejection_threshold=rejection_threshold,
            temperature=temperature,
        )
        for sample in samples
    ]
    known_indices = [index for index, sample in enumerate(samples) if sample.label in KNOWN_LABELS]
    bird_indices = [index for index, sample in enumerate(samples) if sample.label == "bird"]
    unknown_indices = [index for index, sample in enumerate(samples) if sample.label == "unknown"]
    known_correct = sum(predictions[index][0] == samples[index].label for index in known_indices)
    bird_false_alerts = sum(predictions[index][0] == "drone" for index in bird_indices)
    unknown_rejections = sum(predictions[index][0] == "unknown" for index in unknown_indices)
    known_accepted = sum(predictions[index][0] != "unknown" for index in known_indices)
    drone_predictions = [index for index, value in enumerate(predictions) if value[0] == "drone"]
    true_drone_predictions = sum(samples[index].label == "drone" for index in drone_predictions)
    known_probabilities = [predictions[index][1] for index in known_indices]
    known_truths = [int(samples[index].label == "drone") for index in known_indices]

    by_condition = {}
    for condition in CONDITIONS:
        indices = [index for index, sample in enumerate(samples) if sample.condition == condition]
        correct = sum(predictions[index][0] == samples[index].label for index in indices)
        by_condition[condition] = {
            "samples": len(indices),
            "three_way_accuracy": round(correct / len(indices), 6),
        }

    return {
        "samples": len(samples),
        "known_balanced_accuracy": round(known_correct / len(known_indices), 6),
        "known_balanced_accuracy_ci_95": wilson_interval(known_correct, len(known_indices)),
        "bird_to_drone_false_alert_rate": round(bird_false_alerts / len(bird_indices), 6),
        "bird_to_drone_false_alert_rate_ci_95": wilson_interval(bird_false_alerts, len(bird_indices)),
        "unknown_rejection_rate": round(unknown_rejections / len(unknown_indices), 6),
        "known_coverage": round(known_accepted / len(known_indices), 6),
        "drone_precision": round(true_drone_predictions / max(1, len(drone_predictions)), 6),
        "ece_known": round(expected_calibration_error(known_probabilities, known_truths), 6),
        "by_condition": by_condition,
    }


def _stability_summary(values: Sequence[float]) -> dict[str, float]:
    mean = sum(values) / len(values)
    standard_deviation = math.sqrt(
        sum((value - mean) ** 2 for value in values) / len(values)
    )
    return {
        "mean": round(mean, 6),
        "standard_deviation": round(standard_deviation, 6),
        "minimum": round(min(values), 6),
        "maximum": round(max(values), 6),
    }


def run_benchmark(
    *,
    train_seed: int = 9101,
    calibration_seed: int = 9102,
    test_seed: int = 9103,
    samples_per_class_condition: int = 70,
    stability_test_seeds: int = 5,
) -> dict[str, object]:
    if stability_test_seeds <= 0:
        raise ValueError("stability_test_seeds must be positive")
    train = generate_dataset(train_seed, samples_per_class_condition=samples_per_class_condition)
    calibration = generate_dataset(calibration_seed, samples_per_class_condition=samples_per_class_condition)
    test = generate_dataset(test_seed, samples_per_class_condition=samples_per_class_condition)
    model = fit_model(train)
    temperature = calibrate_temperature(model, calibration)
    threshold = calibrate_rejection_threshold(model, calibration)
    closed_metrics = evaluate_policy(
        model,
        test,
        rejection_threshold=None,
        temperature=temperature,
    )
    open_metrics = evaluate_policy(
        model,
        test,
        rejection_threshold=threshold,
        temperature=temperature,
    )
    stability_metrics = [open_metrics]
    for offset in range(1, stability_test_seeds):
        replicate = generate_dataset(
            test_seed + offset,
            samples_per_class_condition=samples_per_class_condition,
        )
        stability_metrics.append(
            evaluate_policy(
                model,
                replicate,
                rejection_threshold=threshold,
                temperature=temperature,
            )
        )
    stability_fields = (
        "known_balanced_accuracy",
        "bird_to_drone_false_alert_rate",
        "unknown_rejection_rate",
        "known_coverage",
    )
    return {
        "project": "AERIS",
        "version": "1.1.0",
        "evidence": "seeded synthetic IQ fixtures",
        "scope": "anonymous civil defensive sensing research",
        "seeds": {"train": train_seed, "calibration": calibration_seed, "test": test_seed},
        "sample_counts": {
            "train": len(train),
            "calibration": len(calibration),
            "test": len(test),
        },
        "calibration": {
            "temperature": round(temperature, 6),
            "open_set_distance_threshold": round(threshold, 6),
        },
        "policies": {
            "closed_set_prototype": closed_metrics,
            "open_set_aeris": open_metrics,
        },
        "held_out_seed_stability": {
            "test_seeds": [test_seed + offset for offset in range(stability_test_seeds)],
            "fixed_training_and_calibration": True,
            "metrics": {
                field: _stability_summary(
                    [float(metrics[field]) for metrics in stability_metrics]
                )
                for field in stability_fields
            },
        },
        "limitations": [
            "All committed measurements use synthetic IQ windows.",
            "The benchmark does not establish field accuracy or deployment readiness.",
            "Human-labelled records in the referenced KTH dataset are excluded by design.",
            "Open-set behavior is evaluated against a controlled synthetic unknown class.",
        ],
    }

