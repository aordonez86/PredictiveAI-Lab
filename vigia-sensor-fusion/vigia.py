"""Calibrated fusion of anonymous synthetic sensor alerts.

VIGIA works on event-level scores.  It contains no coordinates, identities,
continuous trajectories, intent inference, or automated response actions.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Iterable, Sequence


SENSOR_NAMES = ("radar", "acoustic", "optical")


@dataclass(frozen=True)
class Event:
    event_id: str
    truth: int
    condition: str
    scores: tuple[float | None, float | None, float | None]


@dataclass(frozen=True)
class LogisticModel:
    means: tuple[float, ...]
    scales: tuple[float, ...]
    weights: tuple[float, ...]
    bias: float

    def predict(self, event: Event) -> float:
        raw = event_features(event)
        standardized = [
            (value - mean) / scale
            for value, mean, scale in zip(raw, self.means, self.scales)
        ]
        logit = self.bias + sum(
            weight * value for weight, value in zip(self.weights, standardized)
        )
        return sigmoid(logit)


def sigmoid(value: float) -> float:
    if value >= 0:
        exponential = math.exp(-value)
        return 1.0 / (1.0 + exponential)
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)


def clipped_logit(probability: float) -> float:
    clipped = min(max(probability, 1e-5), 1.0 - 1e-5)
    return math.log(clipped / (1.0 - clipped))


def _condition(rng: random.Random) -> str:
    value = rng.random()
    if value < 0.58:
        return "clear"
    if value < 0.80:
        return "rain"
    return "low_light"


def generate_events(
    count: int,
    seed: int,
    *,
    event_rate: float = 0.08,
) -> list[Event]:
    """Generate a fixed stream of independent anonymous event windows."""

    if count <= 0:
        raise ValueError("count must be positive")
    if not 0.0 < event_rate < 1.0:
        raise ValueError("event_rate must be between zero and one")

    rng = random.Random(seed)
    events: list[Event] = []
    for index in range(count):
        truth = int(rng.random() < event_rate)
        condition = _condition(rng)
        shared_noise = rng.gauss(0.0, 0.55)

        radar_logit = (-2.15 if not truth else 1.35) + shared_noise + rng.gauss(0.0, 0.95)
        acoustic_logit = (-1.75 if not truth else 0.90) + shared_noise + rng.gauss(0.0, 1.15)
        optical_logit = (-2.30 if not truth else 1.65) + shared_noise + rng.gauss(0.0, 0.90)

        if condition == "rain":
            acoustic_logit += rng.gauss(0.0, 0.75)
            optical_logit -= 0.65 if truth else 0.15
        elif condition == "low_light":
            optical_logit -= 1.00 if truth else 0.20

        missing_probabilities = {
            "clear": (0.01, 0.02, 0.02),
            "rain": (0.02, 0.09, 0.12),
            "low_light": (0.01, 0.03, 0.18),
        }[condition]
        logits = (radar_logit, acoustic_logit, optical_logit)
        scores = tuple(
            None if rng.random() < missing else sigmoid(logit)
            for logit, missing in zip(logits, missing_probabilities)
        )
        events.append(
            Event(
                event_id=f"synthetic-{seed}-{index:05d}",
                truth=truth,
                condition=condition,
                scores=scores,
            )
        )
    return events


def event_features(event: Event) -> tuple[float, ...]:
    imputed_logits = tuple(
        0.0 if score is None else clipped_logit(score) for score in event.scores
    )
    missing = tuple(1.0 if score is None else 0.0 for score in event.scores)
    return imputed_logits + missing


def _feature_statistics(rows: Sequence[tuple[float, ...]]) -> tuple[tuple[float, ...], tuple[float, ...]]:
    means = tuple(sum(row[column] for row in rows) / len(rows) for column in range(len(rows[0])))
    scales = []
    for column, mean in enumerate(means):
        variance = sum((row[column] - mean) ** 2 for row in rows) / len(rows)
        scales.append(max(math.sqrt(variance), 1e-6))
    return means, tuple(scales)


def fit_logistic_model(
    events: Sequence[Event],
    *,
    iterations: int = 500,
    learning_rate: float = 0.08,
    regularization: float = 0.002,
) -> LogisticModel:
    """Fit deterministic L2-regularized logistic regression."""

    if len(events) < 20:
        raise ValueError("at least 20 events are required")
    rows = [event_features(event) for event in events]
    means, scales = _feature_statistics(rows)
    standardized = [
        tuple((value - mean) / scale for value, mean, scale in zip(row, means, scales))
        for row in rows
    ]
    weights = [0.0] * len(rows[0])
    positive_rate = sum(event.truth for event in events) / len(events)
    bias = clipped_logit(positive_rate)

    for _ in range(iterations):
        weight_gradients = [0.0] * len(weights)
        bias_gradient = 0.0
        for row, event in zip(standardized, events):
            prediction = sigmoid(bias + sum(w * value for w, value in zip(weights, row)))
            error = prediction - event.truth
            bias_gradient += error
            for index, value in enumerate(row):
                weight_gradients[index] += error * value
        sample_count = len(events)
        bias -= learning_rate * bias_gradient / sample_count
        for index in range(len(weights)):
            gradient = weight_gradients[index] / sample_count + regularization * weights[index]
            weights[index] -= learning_rate * gradient

    return LogisticModel(means, scales, tuple(weights), bias)


def choose_review_thresholds(
    probabilities: Sequence[float],
    truths: Sequence[int],
    *,
    maximum_review_rate: float = 0.20,
) -> tuple[float, float]:
    """Select clear and alert thresholds using a declared asymmetric cost."""

    if len(probabilities) != len(truths) or not probabilities:
        raise ValueError("probabilities and truths must have equal non-zero length")
    best: tuple[float, float, float] | None = None
    for lower_step in range(5, 51, 5):
        lower = lower_step / 100.0
        for upper_step in range(max(55, lower_step + 5), 96, 5):
            upper = upper_step / 100.0
            reviews = false_alerts = misses = 0
            for probability, truth in zip(probabilities, truths):
                if probability <= lower:
                    misses += truth
                elif probability >= upper:
                    false_alerts += 1 - truth
                else:
                    reviews += 1
            review_rate = reviews / len(truths)
            if review_rate > maximum_review_rate:
                continue
            normalized_cost = (5.0 * misses + false_alerts + 0.20 * reviews) / len(truths)
            candidate = (normalized_cost, lower, upper)
            if best is None or candidate < best:
                best = candidate
    if best is None:
        raise RuntimeError("no threshold pair satisfies the review-rate constraint")
    return best[1], best[2]


def fusion_decision(probability: float, lower: float, upper: float) -> str:
    if probability <= lower:
        return "clear"
    if probability >= upper:
        return "alert"
    return "review"


def radar_decision(event: Event) -> str:
    score = event.scores[0]
    return "alert" if score is not None and score >= 0.5 else "clear"


def majority_decision(event: Event) -> str:
    positive_votes = sum(score is not None and score >= 0.5 for score in event.scores)
    available_votes = sum(score is not None for score in event.scores)
    if available_votes < 2:
        return "review"
    return "alert" if positive_votes >= 2 else "clear"


def brier_score(probabilities: Sequence[float], truths: Sequence[int]) -> float:
    return sum((probability - truth) ** 2 for probability, truth in zip(probabilities, truths)) / len(truths)


def expected_calibration_error(
    probabilities: Sequence[float],
    truths: Sequence[int],
    *,
    bins: int = 10,
) -> float:
    error = 0.0
    for bin_index in range(bins):
        lower = bin_index / bins
        upper = (bin_index + 1) / bins
        indices = [
            index
            for index, probability in enumerate(probabilities)
            if lower <= probability < upper or (bin_index == bins - 1 and probability == 1.0)
        ]
        if not indices:
            continue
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
    radius = (
        z_value
        * math.sqrt(
            proportion * (1.0 - proportion) / trials
            + z_value**2 / (4.0 * trials**2)
        )
        / denominator
    )
    return [round(max(0.0, center - radius), 6), round(min(1.0, center + radius), 6)]


def decision_metrics(events: Sequence[Event], decisions: Sequence[str]) -> dict[str, float | int]:
    false_alerts = sum(
        decision == "alert" and not event.truth
        for event, decision in zip(events, decisions)
    )
    misses = sum(
        decision == "clear" and event.truth
        for event, decision in zip(events, decisions)
    )
    reviews = sum(decision == "review" for decision in decisions)
    alerts = sum(decision == "alert" for decision in decisions)
    true_alerts = sum(
        decision == "alert" and event.truth
        for event, decision in zip(events, decisions)
    )
    scale = 1000.0 / len(events)
    return {
        "events": len(events),
        "automated_false_alerts": false_alerts,
        "automated_false_alerts_per_1000": round(false_alerts * scale, 3),
        "automated_false_alert_rate_wilson_95": wilson_interval(false_alerts, len(events)),
        "automated_misses": misses,
        "automated_misses_per_1000": round(misses * scale, 3),
        "automated_miss_rate_wilson_95": wilson_interval(misses, len(events)),
        "human_reviews": reviews,
        "review_rate": round(reviews / len(events), 6),
        "automated_coverage": round(1.0 - reviews / len(events), 6),
        "alert_precision": round(true_alerts / alerts, 6) if alerts else 0.0,
    }


def run_benchmark(
    *,
    training_seed: int = 8701,
    calibration_seed: int = 8702,
    test_seed: int = 8703,
    training_events: int = 4000,
    calibration_events: int = 2000,
    test_events: int = 5000,
) -> dict[str, object]:
    training = generate_events(training_events, training_seed)
    calibration = generate_events(calibration_events, calibration_seed)
    test = generate_events(test_events, test_seed)
    model = fit_logistic_model(training)

    calibration_probabilities = [model.predict(event) for event in calibration]
    lower, upper = choose_review_thresholds(
        calibration_probabilities,
        [event.truth for event in calibration],
    )
    test_probabilities = [model.predict(event) for event in test]
    fusion_decisions = [fusion_decision(value, lower, upper) for value in test_probabilities]
    majority_decisions = [majority_decision(event) for event in test]
    radar_decisions = [radar_decision(event) for event in test]

    policies = []
    for name, decisions in (
        ("radar-only", radar_decisions),
        ("majority-vote", majority_decisions),
        ("calibrated-fusion", fusion_decisions),
    ):
        row: dict[str, object] = {"policy": name, **decision_metrics(test, decisions)}
        if name == "calibrated-fusion":
            truths = [event.truth for event in test]
            row["brier_score"] = round(brier_score(test_probabilities, truths), 6)
            row["expected_calibration_error"] = round(
                expected_calibration_error(test_probabilities, truths),
                6,
            )
        policies.append(row)

    return {
        "schema_version": 1,
        "evidence": "fully synthetic anonymous event windows",
        "training_seed": training_seed,
        "calibration_seed": calibration_seed,
        "test_seed": test_seed,
        "training_events": training_events,
        "calibration_events": calibration_events,
        "test_events": test_events,
        "synthetic_test_event_rate": round(sum(event.truth for event in test) / len(test), 6),
        "review_thresholds": {"clear_at_or_below": lower, "alert_at_or_above": upper},
        "threshold_cost_assumptions": {
            "automated_miss": 5.0,
            "automated_false_alert": 1.0,
            "human_review": 0.20,
            "maximum_review_rate": 0.20,
        },
        "policies": policies,
    }
