"""Leakage-resistant synthetic benchmark for civil active-fire review prioritization."""

from __future__ import annotations

import json
import math
import random
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Iterable, Sequence


@dataclass(frozen=True)
class FireObservation:
    observation_id: str
    day: int
    minute_utc: int
    latitude_deg: float
    longitude_deg: float
    brightness_k: float
    frp_mw: float
    confidence_pct: float
    source_kind: str
    review_label: bool
    evidence_label: str = "synthetic"


@dataclass(frozen=True)
class CriticalSite:
    site_id: str
    latitude_deg: float
    longitude_deg: float
    site_kind: str
    evidence_label: str = "synthetic"


FEATURE_NAMES = (
    "confidence",
    "brightness",
    "log_frp",
    "infrastructure_proximity",
    "recent_cluster_density",
    "historical_recurrence",
)


def haversine_km(lat_a: float, lon_a: float, lat_b: float, lon_b: float) -> float:
    radius_km = 6371.0
    phi_a, phi_b = math.radians(lat_a), math.radians(lat_b)
    delta_phi = phi_b - phi_a
    delta_lambda = math.radians(lon_b - lon_a)
    value = math.sin(delta_phi / 2) ** 2 + math.cos(phi_a) * math.cos(phi_b) * math.sin(delta_lambda / 2) ** 2
    return 2 * radius_km * math.asin(min(1.0, math.sqrt(value)))


def synthetic_sites() -> list[CriticalSite]:
    return [
        CriticalSite("SYN-HOSPITAL-01", 4.650, -74.080, "hospital"),
        CriticalSite("SYN-WATER-01", 4.715, -74.105, "water"),
        CriticalSite("SYN-SUBSTATION-01", 4.620, -74.145, "substation"),
    ]


def _observation(
    rng: random.Random,
    *,
    identifier: str,
    day: int,
    latitude: float,
    longitude: float,
    brightness: float,
    frp: float,
    confidence: float,
    source_kind: str,
    review_label: bool,
) -> FireObservation:
    return FireObservation(
        observation_id=identifier,
        day=day,
        minute_utc=rng.randrange(0, 24 * 60),
        latitude_deg=latitude,
        longitude_deg=longitude,
        brightness_k=max(280.0, brightness + rng.gauss(0.0, 3.0)),
        frp_mw=max(0.1, frp * rng.uniform(0.82, 1.18)),
        confidence_pct=min(100.0, max(0.0, confidence + rng.gauss(0.0, 4.0))),
        source_kind=source_kind,
        review_label=review_label,
    )


def generate_synthetic_observations(*, seed: int = 20261219, days: int = 90) -> list[FireObservation]:
    """Create a seeded benchmark with recurring hot spots, noise and review events."""

    if days < 80:
        raise ValueError("at least 80 days are required for the chronological benchmark")
    rng = random.Random(seed)
    observations: list[FireObservation] = []
    serial = 0
    industrial_sites = [(4.657, -74.087), (4.706, -74.112)]
    fire_events = [
        (8, 4.668, -74.073),
        (24, 4.704, -74.092),
        (42, 4.632, -74.136),
        (58, 4.666, -74.093),
        (74, 4.700, -74.101),
        (84, 4.629, -74.132),
    ]

    def add(**kwargs: Any) -> None:
        nonlocal serial
        serial += 1
        observations.append(_observation(rng, identifier=f"SYN-FIRE-{serial:05d}", **kwargs))

    for day in range(days):
        for site_index, (latitude, longitude) in enumerate(industrial_sites):
            if rng.random() < 0.86:
                add(
                    day=day,
                    latitude=latitude + rng.gauss(0.0, 0.0012),
                    longitude=longitude + rng.gauss(0.0, 0.0012),
                    brightness=337.0 + 2 * site_index,
                    frp=29.0 + 4 * site_index,
                    confidence=87.0,
                    source_kind="recurrent_industrial_hotspot",
                    review_label=False,
                )

        if day % 3 == 0:
            add(
                day=day,
                latitude=4.82 + rng.gauss(0.0, 0.008),
                longitude=-74.25 + rng.gauss(0.0, 0.008),
                brightness=345.0,
                frp=42.0,
                confidence=82.0,
                source_kind="distant_recurring_burn",
                review_label=False,
            )

        for _ in range(1 + int(rng.random() < 0.45)):
            add(
                day=day,
                latitude=rng.uniform(4.56, 4.78),
                longitude=rng.uniform(-74.22, -74.02),
                brightness=310.0,
                frp=8.0,
                confidence=43.0,
                source_kind="isolated_low_confidence",
                review_label=False,
            )

        for start_day, center_latitude, center_longitude in fire_events:
            if start_day <= day < start_day + 4:
                for _ in range(4):
                    add(
                        day=day,
                        latitude=center_latitude + rng.gauss(0.0, 0.004),
                        longitude=center_longitude + rng.gauss(0.0, 0.004),
                        brightness=365.0,
                        frp=72.0,
                        confidence=84.0,
                        source_kind="synthetic_review_event",
                        review_label=True,
                    )

    return sorted(observations, key=lambda item: (item.day, item.minute_utc, item.observation_id))


def validate_observation(observation: FireObservation) -> None:
    numeric = (
        observation.latitude_deg,
        observation.longitude_deg,
        observation.brightness_k,
        observation.frp_mw,
        observation.confidence_pct,
    )
    if not all(math.isfinite(value) for value in numeric):
        raise ValueError("observation values must be finite")
    if observation.evidence_label != "synthetic":
        raise ValueError("the committed benchmark accepts synthetic evidence only")
    if not -90 <= observation.latitude_deg <= 90 or not -180 <= observation.longitude_deg <= 180:
        raise ValueError("coordinates are outside valid ranges")
    if observation.day < 0 or not 0 <= observation.minute_utc < 1440:
        raise ValueError("invalid observation time")
    if observation.frp_mw < 0 or not 0 <= observation.confidence_pct <= 100:
        raise ValueError("invalid fire observation value")


def build_examples(
    observations: Sequence[FireObservation],
    sites: Sequence[CriticalSite],
) -> list[dict[str, Any]]:
    """Build temporal features using earlier observations only."""

    ordered = sorted(observations, key=lambda item: (item.day, item.minute_utc, item.observation_id))
    history: list[FireObservation] = []
    examples: list[dict[str, Any]] = []
    for observation in ordered:
        validate_observation(observation)
        distance_to_site = min(
            haversine_km(
                observation.latitude_deg,
                observation.longitude_deg,
                site.latitude_deg,
                site.longitude_deg,
            )
            for site in sites
        )
        recent_count = 0
        recurrent_count = 0
        for previous in reversed(history):
            age_days = observation.day - previous.day
            if age_days > 30:
                break
            separation = haversine_km(
                observation.latitude_deg,
                observation.longitude_deg,
                previous.latitude_deg,
                previous.longitude_deg,
            )
            if age_days <= 2 and separation <= 4.0:
                recent_count += 1
            if 3 <= age_days <= 30 and separation <= 1.5:
                recurrent_count += 1
        features = [
            observation.confidence_pct / 100.0,
            (observation.brightness_k - 280.0) / 120.0,
            math.log1p(observation.frp_mw) / 5.0,
            math.exp(-distance_to_site / 10.0),
            min(recent_count, 16) / 16.0,
            min(recurrent_count, 30) / 30.0,
        ]
        examples.append({
            "observation_id": observation.observation_id,
            "day": observation.day,
            "features": features,
            "label": observation.review_label,
            "distance_to_site_km": distance_to_site,
            "source_kind": observation.source_kind,
        })
        history.append(observation)
    return examples


class StandardScaler:
    def __init__(self) -> None:
        self.means: list[float] = []
        self.scales: list[float] = []

    def fit(self, rows: Sequence[Sequence[float]]) -> None:
        if not rows:
            raise ValueError("cannot fit an empty feature matrix")
        width = len(rows[0])
        self.means = [sum(row[index] for row in rows) / len(rows) for index in range(width)]
        self.scales = []
        for index, mean in enumerate(self.means):
            variance = sum((row[index] - mean) ** 2 for row in rows) / len(rows)
            self.scales.append(math.sqrt(variance) if variance > 1e-12 else 1.0)

    def transform(self, rows: Sequence[Sequence[float]]) -> list[list[float]]:
        if not self.means:
            raise ValueError("scaler is not fitted")
        return [
            [(value - self.means[index]) / self.scales[index] for index, value in enumerate(row)]
            for row in rows
        ]


class LogisticModel:
    def __init__(self, *, learning_rate: float = 0.08, iterations: int = 3500, l2: float = 0.01) -> None:
        self.learning_rate = learning_rate
        self.iterations = iterations
        self.l2 = l2
        self.weights: list[float] = []

    @staticmethod
    def _sigmoid(value: float) -> float:
        if value >= 0:
            exponential = math.exp(-value)
            return 1.0 / (1.0 + exponential)
        exponential = math.exp(value)
        return exponential / (1.0 + exponential)

    def fit(self, rows: Sequence[Sequence[float]], labels: Sequence[bool]) -> None:
        if not rows or len(rows) != len(labels):
            raise ValueError("features and labels must be non-empty and aligned")
        width = len(rows[0])
        self.weights = [0.0] * (width + 1)
        for _ in range(self.iterations):
            gradient = [0.0] * len(self.weights)
            for row, label in zip(rows, labels):
                score = self.weights[0] + sum(weight * value for weight, value in zip(self.weights[1:], row))
                error = self._sigmoid(score) - float(label)
                gradient[0] += error
                for index, value in enumerate(row, start=1):
                    gradient[index] += error * value
            size = float(len(rows))
            self.weights[0] -= self.learning_rate * gradient[0] / size
            for index in range(1, len(self.weights)):
                regularized = gradient[index] / size + self.l2 * self.weights[index]
                self.weights[index] -= self.learning_rate * regularized

    def predict_proba(self, rows: Sequence[Sequence[float]]) -> list[float]:
        if not self.weights:
            raise ValueError("model is not fitted")
        return [
            self._sigmoid(self.weights[0] + sum(weight * value for weight, value in zip(self.weights[1:], row)))
            for row in rows
        ]


def classification_metrics(labels: Sequence[bool], predictions: Sequence[bool], probabilities: Sequence[float]) -> dict[str, Any]:
    tp = sum(label and prediction for label, prediction in zip(labels, predictions))
    fp = sum(not label and prediction for label, prediction in zip(labels, predictions))
    tn = sum(not label and not prediction for label, prediction in zip(labels, predictions))
    fn = sum(label and not prediction for label, prediction in zip(labels, predictions))
    precision = tp / (tp + fp) if tp + fp else 1.0
    recall = tp / (tp + fn) if tp + fn else 1.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    brier = sum((probability - float(label)) ** 2 for label, probability in zip(labels, probabilities)) / len(labels)
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(precision, 6),
        "recall": round(recall, 6),
        "f1": round(f1, 6),
        "false_positive_rate": round(fp / (fp + tn), 6) if fp + tn else 0.0,
        "brier_score": round(brier, 6),
    }


def choose_threshold(labels: Sequence[bool], probabilities: Sequence[float]) -> float:
    candidates = [value / 100 for value in range(10, 91, 2)]
    scored = []
    for threshold in candidates:
        predictions = [value >= threshold for value in probabilities]
        metrics = classification_metrics(labels, predictions, probabilities)
        scored.append((metrics["f1"], metrics["precision"], -threshold, threshold))
    return max(scored)[3]


def _rows(examples: Sequence[dict[str, Any]]) -> list[list[float]]:
    return [list(item["features"]) for item in examples]


def _labels(examples: Sequence[dict[str, Any]]) -> list[bool]:
    return [bool(item["label"]) for item in examples]


def evaluate(*, seed: int = 20261219) -> dict[str, Any]:
    observations = generate_synthetic_observations(seed=seed)
    examples = build_examples(observations, synthetic_sites())
    train = [item for item in examples if item["day"] <= 53]
    validation = [item for item in examples if 54 <= item["day"] <= 71]
    test = [item for item in examples if item["day"] >= 72]

    scaler = StandardScaler()
    scaler.fit(_rows(train))
    train_rows = scaler.transform(_rows(train))
    validation_rows = scaler.transform(_rows(validation))
    test_rows = scaler.transform(_rows(test))

    model = LogisticModel()
    model.fit(train_rows, _labels(train))
    validation_probabilities = model.predict_proba(validation_rows)
    threshold = choose_threshold(_labels(validation), validation_probabilities)
    test_probabilities = model.predict_proba(test_rows)
    model_predictions = [probability >= threshold for probability in test_probabilities]

    baseline_predictions = [
        item["features"][0] >= 0.70 and item["distance_to_site_km"] <= 12.0
        for item in test
    ]
    baseline_probabilities = [1.0 if prediction else 0.0 for prediction in baseline_predictions]
    test_labels = _labels(test)
    coefficient_rows = [
        {"feature": name, "standardized_coefficient": round(weight, 6)}
        for name, weight in zip(FEATURE_NAMES, model.weights[1:])
    ]

    return {
        "project": "IGNIS",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "dataset": {
            "observations": len(observations),
            "positive_review_labels": sum(item.review_label for item in observations),
            "synthetic_sites": len(synthetic_sites()),
            "train": {"days": "0-53", "rows": len(train)},
            "validation": {"days": "54-71", "rows": len(validation)},
            "test": {"days": "72-89", "rows": len(test)},
        },
        "model": {
            "type": "L2-regularized logistic regression implemented with the Python standard library",
            "threshold_selected_on_validation": threshold,
            "features": list(FEATURE_NAMES),
            "coefficients": coefficient_rows,
        },
        "test_metrics": {
            "temporal_model": classification_metrics(test_labels, model_predictions, test_probabilities),
            "confidence_proximity_baseline": classification_metrics(test_labels, baseline_predictions, baseline_probabilities),
        },
        "data_contract": {
            "committed_benchmark": "synthetic only",
            "temporal_features": "past observations only",
            "external_fetch": False,
            "nasa_firms_adapter": "local authorized CSV normalization only; excluded from benchmark metrics",
        },
        "limitations": [
            "All benchmark observations, labels and infrastructure sites are synthetic.",
            "Active-fire observations are thermal-anomaly evidence and do not by themselves confirm a wildfire.",
            "The model is not calibrated or validated for operational alerting.",
            "The benchmark omits weather, fuels, terrain, cloud, sensor-specific uncertainty and incident verification.",
            "Human verification remains required before any protective action.",
        ],
    }


def observations_to_json(observations: Iterable[FireObservation], path: Path) -> None:
    path.write_text(json.dumps([asdict(item) for item in observations], indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    print(json.dumps(evaluate(), indent=2))
