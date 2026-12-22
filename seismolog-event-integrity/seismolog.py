"""Probabilistic linkage for civil seismic bulletin integrity."""

from __future__ import annotations

from dataclasses import dataclass, replace
from math import asin, cos, exp, radians, sin, sqrt
from random import Random
from statistics import median
from typing import Sequence


@dataclass(frozen=True)
class Event:
    source: str
    event_id: str
    time_seconds: float
    latitude: float
    longitude: float
    depth_km: float
    magnitude: float
    revision: int = 1
    updated_seconds: float = 0.0
    truth_id: str | None = None


@dataclass(frozen=True)
class Link:
    left_index: int
    right_index: int
    score: float


def haversine_km(left: Event, right: Event) -> float:
    lat1, lon1, lat2, lon2 = map(radians, (left.latitude, left.longitude, right.latitude, right.longitude))
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    value = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    return 2 * 6371.0088 * asin(min(1.0, sqrt(value)))


def similarity(left: Event, right: Event) -> float:
    time_term = abs(left.time_seconds - right.time_seconds) / 18.0
    distance_term = haversine_km(left, right) / 18.0
    magnitude_term = abs(left.magnitude - right.magnitude) / 0.45
    depth_term = abs(left.depth_km - right.depth_km) / 18.0
    return exp(-0.5 * (time_term**2 + distance_term**2 + magnitude_term**2 + depth_term**2))


def generate_catalog_pair(seed: int, count: int = 160, shift: float = 0.0) -> tuple[list[Event], list[Event]]:
    rng = Random(seed)
    left: list[Event] = []
    right: list[Event] = []
    base_time = 1_700_000_000 + seed * 10_000
    for index in range(count):
        truth_id = f"T{seed}-{index:04d}"
        clustered = index > 0 and index % 7 == 0
        time_value = base_time + index * 240 + rng.uniform(-55, 55)
        latitude = rng.uniform(-2.5, 11.5)
        longitude = rng.uniform(-78.5, -70.0)
        if clustered:
            previous = left[-1] if left else None
            if previous:
                time_value = previous.time_seconds + rng.uniform(2, 16)
                latitude = previous.latitude + rng.uniform(-0.055, 0.055)
                longitude = previous.longitude + rng.uniform(-0.055, 0.055)
        depth = rng.uniform(3, 180)
        magnitude = rng.uniform(1.2, 5.8)
        if rng.random() > 0.05:
            left.append(Event("SGC-like", f"A{index:04d}", time_value + rng.gauss(0, 2.3 + shift * 2.0),
                              latitude + rng.gauss(0, 0.016 + shift * 0.005),
                              longitude + rng.gauss(0, 0.016 + shift * 0.005),
                              max(0, depth + rng.gauss(0, 3.0 + shift)), magnitude + rng.gauss(0, 0.075 + shift * 0.01),
                              updated_seconds=time_value + 300, truth_id=truth_id))
        if rng.random() > 0.09:
            right.append(Event("USGS-like", f"B{index:04d}", time_value + rng.gauss(0, 3.2 + shift * 2.5),
                               latitude + rng.gauss(0, 0.022 + shift * 0.006),
                               longitude + rng.gauss(0, 0.022 + shift * 0.006),
                               max(0, depth + rng.gauss(0, 4.5 + shift * 1.3)), magnitude + rng.gauss(0, 0.105 + shift * 0.015),
                               updated_seconds=time_value + 420, truth_id=truth_id))
        if right and rng.random() < 0.035:
            original = right[-1]
            right.append(replace(original, event_id=f"{original.event_id}-D",
                                 time_seconds=original.time_seconds + rng.uniform(4, 20),
                                 latitude=original.latitude + rng.uniform(-0.05, 0.05),
                                 longitude=original.longitude + rng.uniform(-0.05, 0.05)))
        if rng.random() < 0.06:
            right.append(Event("USGS-like", f"C{index:04d}", time_value + rng.gauss(0, 5),
                               latitude + rng.gauss(0, 0.035), longitude + rng.gauss(0, 0.035),
                               max(0, depth + rng.gauss(0, 7)), magnitude + rng.gauss(0, 0.15),
                               updated_seconds=time_value + 450, truth_id=f"CONF-{seed}-{index:04d}"))
    rng.shuffle(left)
    rng.shuffle(right)
    return left, right


def link_catalogs(left: Sequence[Event], right: Sequence[Event], threshold: float, ambiguity_margin: float) -> tuple[list[Link], set[int]]:
    candidate_edges: list[Link] = []
    abstained: set[int] = set()
    for left_index, left_event in enumerate(left):
        scored = sorted(((similarity(left_event, event), right_index) for right_index, event in enumerate(right)), reverse=True)
        if not scored or scored[0][0] < threshold:
            continue
        if len(scored) > 1 and scored[0][0] - scored[1][0] < ambiguity_margin:
            abstained.add(left_index)
            continue
        candidate_edges.append(Link(left_index, scored[0][1], scored[0][0]))
    links: list[Link] = []
    used_left: set[int] = set()
    used_right: set[int] = set()
    for edge in sorted(candidate_edges, key=lambda item: item.score, reverse=True):
        if edge.left_index in used_left or edge.right_index in used_right:
            continue
        used_left.add(edge.left_index)
        used_right.add(edge.right_index)
        links.append(edge)
    return links, abstained


def evaluate_links(left: Sequence[Event], right: Sequence[Event], links: Sequence[Link], abstained: set[int]) -> dict[str, float]:
    matchable = {event.truth_id for event in left if event.truth_id} & {event.truth_id for event in right if event.truth_id}
    correct_truth = set()
    correct = 0
    time_errors = []
    distance_errors = []
    for link in links:
        left_event = left[link.left_index]
        right_event = right[link.right_index]
        if left_event.truth_id == right_event.truth_id and left_event.truth_id is not None:
            correct += 1
            correct_truth.add(left_event.truth_id)
            time_errors.append(abs(left_event.time_seconds - right_event.time_seconds))
            distance_errors.append(haversine_km(left_event, right_event))
    precision = correct / len(links) if links else 0.0
    recall = len(correct_truth) / len(matchable) if matchable else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "f1": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "false_link_rate": (len(links) - correct) / len(links) if links else 0.0,
        "abstention_rate": len(abstained) / max(1, len(left)),
        "median_time_error_seconds": median(time_errors) if time_errors else 0.0,
        "median_distance_error_km": median(distance_errors) if distance_errors else 0.0,
        "predicted_links": float(len(links)),
        "matchable_events": float(len(matchable)),
    }


def tune_linker(left: Sequence[Event], right: Sequence[Event]) -> tuple[float, float, dict[str, float]]:
    best = None
    for threshold in (0.25, 0.35, 0.45, 0.55, 0.65, 0.75):
        for margin in (0.0, 0.03, 0.06, 0.1):
            links, abstained = link_catalogs(left, right, threshold, margin)
            metrics = evaluate_links(left, right, links, abstained)
            objective = metrics["f1"] - 2.0 * metrics["false_link_rate"] - 0.02 * metrics["abstention_rate"]
            key = (objective, metrics["precision"], metrics["recall"], -threshold)
            if best is None or key > best[0]:
                best = (key, threshold, margin, metrics)
    assert best is not None
    return best[1], best[2], best[3]


def audit_revisions(events: Sequence[Event]) -> list[str]:
    issues: list[str] = []
    groups: dict[tuple[str, str], list[Event]] = {}
    for event in events:
        groups.setdefault((event.source, event.event_id), []).append(event)
    for key, versions in groups.items():
        ordered = sorted(versions, key=lambda item: item.revision)
        for previous, current in zip(ordered, ordered[1:]):
            if current.revision != previous.revision + 1:
                issues.append(f"{key[0]}/{key[1]} revision gap")
            if current.updated_seconds <= previous.updated_seconds:
                issues.append(f"{key[0]}/{key[1]} non-monotone update time")
    return issues

