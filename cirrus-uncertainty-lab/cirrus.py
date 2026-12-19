"""CIRRUS synthetic multimodal uncertainty and abstention benchmark.

Inputs are anonymous event-level confidence scores. The module contains no
coordinates, trajectories, identities, intent inference, or response actions.
"""

from __future__ import annotations

from dataclasses import dataclass
import math
import random
from typing import Sequence


DOMAINS = ("nominal", "radar_clutter", "acoustic_noise", "sensor_dropout", "correlated_shift")


@dataclass(frozen=True)
class Event:
    event_id: str
    truth: int
    domain: str
    radar_score: float | None
    acoustic_score: float | None


@dataclass(frozen=True)
class LogisticModel:
    means: tuple[float, ...]
    scales: tuple[float, ...]
    weights: tuple[float, ...]
    bias: float

    def raw_logit(self, event: Event) -> float:
        row = event_features(event)
        standardized = [
            (value - mean) / scale
            for value, mean, scale in zip(row, self.means, self.scales)
        ]
        return self.bias + sum(weight * value for weight, value in zip(self.weights, standardized))

    def probability(self, event: Event, temperature: float = 1.0) -> float:
        return sigmoid(self.raw_logit(event) / temperature)


def sigmoid(value: float) -> float:
    if value >= 0.0:
        exponential = math.exp(-value)
        return 1.0 / (1.0 + exponential)
    exponential = math.exp(value)
    return exponential / (1.0 + exponential)


def clipped_logit(probability: float) -> float:
    clipped = min(max(probability, 1e-5), 1.0 - 1e-5)
    return math.log(clipped / (1.0 - clipped))


def generate_events(
    count: int,
    seed: int,
    *,
    domain: str = "nominal",
    event_rate: float = 0.12,
) -> list[Event]:
    if count <= 0:
        raise ValueError("count must be positive")
    if domain not in DOMAINS:
        raise ValueError(f"unsupported domain: {domain}")
    if not 0.0 < event_rate < 1.0:
        raise ValueError("event_rate must be between zero and one")
    rng = random.Random(seed)
    output: list[Event] = []
    for index in range(count):
        truth = int(rng.random() < event_rate)
        shared = rng.gauss(0.0, 0.52)
        radar_logit = (-2.55 if not truth else 1.85) + shared + rng.gauss(0.0, 0.92)
        acoustic_logit = (-2.20 if not truth else 1.55) + shared + rng.gauss(0.0, 1.05)

        if domain == "radar_clutter":
            radar_logit += (1.55 if not truth else -0.25) + rng.gauss(0.0, 0.85)
        elif domain == "acoustic_noise":
            acoustic_logit += (1.45 if not truth else -0.45) + rng.gauss(0.0, 1.00)
        elif domain == "correlated_shift":
            shift = rng.gauss(0.85 if not truth else -0.35, 0.70)
            radar_logit += shift
            acoustic_logit += shift

        radar: float | None = sigmoid(radar_logit)
        acoustic: float | None = sigmoid(acoustic_logit)
        if domain == "sensor_dropout":
            draw = rng.random()
            if draw < 0.32:
                radar = None
            elif draw < 0.64:
                acoustic = None
            elif draw < 0.72:
                radar = None
                acoustic = None
        output.append(Event(f"synthetic-{seed}-{domain}-{index:05d}", truth, domain, radar, acoustic))
    return output


def event_features(event: Event) -> tuple[float, ...]:
    radar_logit = 0.0 if event.radar_score is None else clipped_logit(event.radar_score)
    acoustic_logit = 0.0 if event.acoustic_score is None else clipped_logit(event.acoustic_score)
    radar_missing = float(event.radar_score is None)
    acoustic_missing = float(event.acoustic_score is None)
    disagreement = (
        0.0
        if event.radar_score is None or event.acoustic_score is None
        else abs(event.radar_score - event.acoustic_score)
    )
    return radar_logit, acoustic_logit, radar_missing, acoustic_missing, disagreement


def fit_logistic(
    events: Sequence[Event],
    *,
    iterations: int = 600,
    learning_rate: float = 0.075,
    regularization: float = 0.003,
) -> LogisticModel:
    if len(events) < 50 or len({event.truth for event in events}) != 2:
        raise ValueError("training requires at least 50 events from both classes")
    rows = [event_features(event) for event in events]
    means = tuple(sum(row[column] for row in rows) / len(rows) for column in range(len(rows[0])))
    scales = []
    for column, mean in enumerate(means):
        variance = sum((row[column] - mean) ** 2 for row in rows) / len(rows)
        scales.append(max(math.sqrt(variance), 1e-6))
    standardized = [
        tuple((value - mean) / scale for value, mean, scale in zip(row, means, scales))
        for row in rows
    ]
    positive_rate = sum(event.truth for event in events) / len(events)
    bias = clipped_logit(positive_rate)
    weights = [0.0] * len(rows[0])
    for _ in range(iterations):
        gradients = [0.0] * len(weights)
        bias_gradient = 0.0
        for row, event in zip(standardized, events):
            prediction = sigmoid(bias + sum(weight * value for weight, value in zip(weights, row)))
            error = prediction - event.truth
            bias_gradient += error
            for index, value in enumerate(row):
                gradients[index] += error * value
        bias -= learning_rate * bias_gradient / len(events)
        for index in range(len(weights)):
            gradient = gradients[index] / len(events) + regularization * weights[index]
            weights[index] -= learning_rate * gradient
    return LogisticModel(means, tuple(scales), tuple(weights), bias)


def log_loss(model: LogisticModel, events: Sequence[Event], temperature: float) -> float:
    losses = []
    for event in events:
        probability = min(max(model.probability(event, temperature), 1e-6), 1.0 - 1e-6)
        losses.append(-(event.truth * math.log(probability) + (1 - event.truth) * math.log(1 - probability)))
    return sum(losses) / len(losses)


def calibrate_temperature(model: LogisticModel, events: Sequence[Event]) -> float:
    candidates = [0.35 + 0.05 * index for index in range(34)]
    return min(candidates, key=lambda value: (log_loss(model, events, value), value))


def quantile(values: Sequence[float], probability: float) -> float:
    if not values:
        raise ValueError("values cannot be empty")
    ordered = sorted(values)
    index = min(len(ordered) - 1, max(0, math.ceil(probability * len(ordered)) - 1))
    return ordered[index]


def conformal_threshold(probabilities: Sequence[float], truths: Sequence[int], alpha: float = 0.10) -> float:
    """Return the finite-sample split-conformal nonconformity quantile."""

    if len(probabilities) != len(truths) or not probabilities:
        raise ValueError("probabilities and truths must have equal non-zero length")
    scores = [1.0 - (probability if truth else 1.0 - probability) for probability, truth in zip(probabilities, truths)]
    level = min(1.0, math.ceil((len(scores) + 1) * (1.0 - alpha)) / len(scores))
    return quantile(scores, level)


def conformal_set(probability: float, threshold: float) -> tuple[int, ...]:
    included = []
    if probability <= threshold:
        included.append(0)
    if 1.0 - probability <= threshold:
        included.append(1)
    return tuple(included)


def naive_probability(event: Event) -> float:
    available = [score for score in (event.radar_score, event.acoustic_score) if score is not None]
    return sum(available) / len(available) if available else 0.5


def disagreement(event: Event) -> float:
    if event.radar_score is None or event.acoustic_score is None:
        return 1.0
    return abs(event.radar_score - event.acoustic_score)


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


def evaluate_automatic(events: Sequence[Event], probabilities: Sequence[float]) -> dict[str, float | int]:
    decisions = [int(probability >= 0.5) for probability in probabilities]
    false_alerts = sum(decision and not event.truth for decision, event in zip(decisions, events))
    misses = sum(not decision and event.truth for decision, event in zip(decisions, events))
    errors = false_alerts + misses
    truths = [event.truth for event in events]
    return {
        "events": len(events),
        "automated_coverage": 1.0,
        "error_rate_on_automated": round(errors / len(events), 6),
        "false_alerts_per_1000": round(1000.0 * false_alerts / len(events), 6),
        "misses_per_1000": round(1000.0 * misses / len(events), 6),
        "review_rate": 0.0,
        "ece": round(expected_calibration_error(probabilities, truths), 6),
    }


def evaluate_selective(
    events: Sequence[Event],
    probabilities: Sequence[float],
    *,
    conformal_q: float,
    disagreement_threshold: float,
) -> dict[str, float | int]:
    decisions: list[int | None] = []
    sets = []
    for event, probability in zip(events, probabilities):
        prediction_set = conformal_set(probability, conformal_q)
        sets.append(prediction_set)
        should_review = len(prediction_set) != 1 or disagreement(event) > disagreement_threshold
        decisions.append(None if should_review else prediction_set[0])
    automated_indices = [index for index, decision in enumerate(decisions) if decision is not None]
    errors = sum(decisions[index] != events[index].truth for index in automated_indices)
    false_alerts = sum(decisions[index] == 1 and not events[index].truth for index in automated_indices)
    misses = sum(decisions[index] == 0 and events[index].truth for index in automated_indices)
    label_coverage = sum(event.truth in prediction_set for event, prediction_set in zip(events, sets)) / len(events)
    probabilities_auto = [probabilities[index] for index in automated_indices]
    truths_auto = [events[index].truth for index in automated_indices]
    return {
        "events": len(events),
        "automated_events": len(automated_indices),
        "automated_coverage": round(len(automated_indices) / len(events), 6),
        "error_rate_on_automated": round(errors / max(1, len(automated_indices)), 6),
        "false_alerts_per_1000": round(1000.0 * false_alerts / len(events), 6),
        "misses_per_1000": round(1000.0 * misses / len(events), 6),
        "review_rate": round(1.0 - len(automated_indices) / len(events), 6),
        "conformal_label_coverage": round(label_coverage, 6),
        "average_set_size": round(sum(len(value) for value in sets) / len(sets), 6),
        "ece_on_automated": round(expected_calibration_error(probabilities_auto, truths_auto), 6) if probabilities_auto else None,
    }


def risk_coverage_curve(events: Sequence[Event], probabilities: Sequence[float]) -> list[dict[str, float]]:
    ranked = sorted(
        zip(events, probabilities),
        key=lambda item: abs(item[1] - 0.5),
        reverse=True,
    )
    output = []
    for step in range(1, 21):
        coverage = step / 20.0
        count = max(1, round(len(ranked) * coverage))
        selected = ranked[:count]
        errors = sum(int(probability >= 0.5) != event.truth for event, probability in selected)
        output.append({"coverage": coverage, "risk": round(errors / count, 6)})
    return output


def area_under_risk_coverage(curve: Sequence[dict[str, float]]) -> float:
    """Approximate AURC with a trapezoidal rule including the zero origin."""

    if not curve:
        raise ValueError("risk-coverage curve cannot be empty")
    area = 0.0
    previous_coverage = 0.0
    previous_risk = 0.0
    for point in curve:
        coverage = float(point["coverage"])
        risk = float(point["risk"])
        if coverage <= previous_coverage:
            raise ValueError("coverage values must be strictly increasing")
        area += (coverage - previous_coverage) * (risk + previous_risk) / 2.0
        previous_coverage = coverage
        previous_risk = risk
    return round(area, 6)


def summarize_policy(domain_metrics: dict[str, dict[str, float | int]]) -> dict[str, float]:
    return {
        "worst_domain_error_rate_on_automated": max(float(metrics["error_rate_on_automated"]) for metrics in domain_metrics.values()),
        "mean_review_rate": round(sum(float(metrics["review_rate"]) for metrics in domain_metrics.values()) / len(domain_metrics), 6),
        "worst_domain_false_alerts_per_1000": max(float(metrics["false_alerts_per_1000"]) for metrics in domain_metrics.values()),
    }


def run_benchmark(
    *,
    train_seed: int = 9301,
    calibration_seed: int = 9302,
    test_seed: int = 9303,
    train_events: int = 3000,
    calibration_events: int = 1400,
    test_events_per_domain: int = 1000,
) -> dict[str, object]:
    train = generate_events(train_events, train_seed)
    calibration = generate_events(calibration_events, calibration_seed)
    model = fit_logistic(train)
    temperature = calibrate_temperature(model, calibration)
    calibration_probabilities = [model.probability(event, temperature) for event in calibration]
    calibration_truths = [event.truth for event in calibration]
    conformal_q = conformal_threshold(calibration_probabilities, calibration_truths, alpha=0.10)
    disagreement_threshold = quantile([disagreement(event) for event in calibration], 0.95)

    domain_events = {
        domain: generate_events(test_events_per_domain, test_seed + index, domain=domain)
        for index, domain in enumerate(DOMAINS)
    }
    policy_results: dict[str, dict[str, dict[str, float | int]]] = {
        "naive_mean": {},
        "calibrated_fusion": {},
        "cirrus_selective": {},
    }
    risk_curves = {}
    for domain, events in domain_events.items():
        naive = [naive_probability(event) for event in events]
        calibrated = [model.probability(event, temperature) for event in events]
        policy_results["naive_mean"][domain] = evaluate_automatic(events, naive)
        policy_results["calibrated_fusion"][domain] = evaluate_automatic(events, calibrated)
        policy_results["cirrus_selective"][domain] = evaluate_selective(
            events,
            calibrated,
            conformal_q=conformal_q,
            disagreement_threshold=disagreement_threshold,
        )
        risk_curves[domain] = risk_coverage_curve(events, calibrated)

    return {
        "project": "CIRRUS",
        "version": "1.1.0",
        "evidence": "seeded synthetic event-score streams",
        "seeds": {"train": train_seed, "calibration": calibration_seed, "test_base": test_seed},
        "sample_counts": {
            "train": train_events,
            "calibration": calibration_events,
            "test_per_domain": test_events_per_domain,
            "test_total": test_events_per_domain * len(DOMAINS),
        },
        "calibration": {
            "temperature": round(temperature, 6),
            "conformal_alpha_nominal": 0.10,
            "conformal_nonconformity_threshold": round(conformal_q, 6),
            "disagreement_threshold_nominal_95th_percentile": round(disagreement_threshold, 6),
        },
        "policies": {
            name: {"by_domain": metrics, "summary": summarize_policy(metrics)}
            for name, metrics in policy_results.items()
        },
        "risk_coverage_calibrated_fusion": risk_curves,
        "aurc_calibrated_fusion_by_domain": {
            domain: area_under_risk_coverage(curve)
            for domain, curve in risk_curves.items()
        },
        "review_frontier": _review_frontier(
            calibration_probabilities,
            calibration_truths,
            disagreement_threshold,
            domain_events,
            model,
            temperature,
        ),
        "limitations": [
            "All inputs are synthetic anonymous event scores.",
            "Nominal conformal coverage does not guarantee coverage under domain shift.",
            "The disagreement guard is a fixed synthetic stress policy, not a deployment threshold.",
            "No physical sensors, locations, people or infrastructure sites were evaluated.",
        ],
    }


def _review_frontier(
    calibration_probabilities: Sequence[float],
    calibration_truths: Sequence[int],
    disagreement_threshold: float,
    domain_events: dict[str, Sequence[Event]],
    model: LogisticModel,
    temperature: float,
) -> list[dict[str, object]]:
    """Audit the coverage-risk trade-off across three declared alpha values."""

    frontier = []
    for alpha in (0.05, 0.10, 0.20):
        threshold = conformal_threshold(
            calibration_probabilities,
            calibration_truths,
            alpha=alpha,
        )
        by_domain = {}
        for domain, events in domain_events.items():
            probabilities = [model.probability(event, temperature) for event in events]
            by_domain[domain] = evaluate_selective(
                events,
                probabilities,
                conformal_q=threshold,
                disagreement_threshold=disagreement_threshold,
            )
        summary = summarize_policy(by_domain)
        frontier.append(
            {
                "alpha": alpha,
                "nonconformity_threshold": round(threshold, 6),
                "nominal_automated_coverage": by_domain["nominal"]["automated_coverage"],
                "nominal_automated_error": by_domain["nominal"]["error_rate_on_automated"],
                **summary,
            }
        )
    return frontier

