"""Synthetic geospatial change-review benchmark for civil disaster response."""

from __future__ import annotations

from dataclasses import dataclass
from random import Random
from typing import Sequence


Grid = tuple[tuple[float, ...], ...]
Mask = tuple[tuple[int, ...], ...]


@dataclass(frozen=True)
class Scene:
    scene_id: str
    before: Grid
    after: Grid
    damage_mask: Mask
    true_shift: tuple[int, int]


def shift_grid(grid: Grid, dx: int, dy: int, fill: float = 0.0) -> Grid:
    size = len(grid)
    output = [[fill for _ in range(size)] for _ in range(size)]
    for y in range(size):
        for x in range(size):
            nx, ny = x + dx, y + dy
            if 0 <= nx < size and 0 <= ny < size:
                output[ny][nx] = grid[y][x]
    return tuple(tuple(row) for row in output)


def generate_scene(scene_index: int, seed: int, size: int = 24, noise: float = 1.4) -> Scene:
    if size < 16:
        raise ValueError("size must be at least 16")
    rng = Random(seed)
    base = [[20 + 0.35 * x + 0.2 * y + rng.gauss(0, noise) for x in range(size)] for y in range(size)]
    for _ in range(rng.randint(5, 9)):
        x0, y0 = rng.randint(1, size - 7), rng.randint(1, size - 7)
        width, height = rng.randint(2, 6), rng.randint(2, 6)
        value = rng.uniform(35, 70)
        for y in range(y0, min(size, y0 + height)):
            for x in range(x0, min(size, x0 + width)):
                base[y][x] = value + rng.gauss(0, noise)
    mask = [[0 for _ in range(size)] for _ in range(size)]
    after = [row[:] for row in base]
    for _ in range(rng.randint(1, 3)):
        x0, y0 = rng.randint(2, size - 7), rng.randint(2, size - 7)
        width, height = rng.randint(2, 5), rng.randint(2, 5)
        delta = rng.choice((-1, 1)) * rng.uniform(19, 38)
        for y in range(y0, min(size, y0 + height)):
            for x in range(x0, min(size, x0 + width)):
                mask[y][x] = 1
                after[y][x] += delta + rng.gauss(0, noise)
    for y in range(size):
        for x in range(size):
            after[y][x] += rng.gauss(0, noise)
    dx, dy = rng.randint(-2, 2), rng.randint(-2, 2)
    before_grid = tuple(tuple(round(value, 4) for value in row) for row in base)
    after_grid = shift_grid(tuple(tuple(round(value, 4) for value in row) for row in after), dx, dy)
    return Scene(f"S{scene_index:05d}", before_grid, after_grid,
                 tuple(tuple(row) for row in mask), (dx, dy))


def generate_partition(start: int, count: int, seed: int, noise: float = 1.4) -> list[Scene]:
    rng = Random(seed)
    return [generate_scene(start + offset, rng.randrange(1, 2**31), noise=noise) for offset in range(count)]


def registration_score(before: Grid, after: Grid, dx: int, dy: int) -> float:
    differences = []
    size = len(before)
    for y in range(size):
        for x in range(size):
            ax, ay = x + dx, y + dy
            if 0 <= ax < size and 0 <= ay < size:
                differences.append(abs(before[y][x] - after[ay][ax]))
    if not differences:
        return float("inf")
    cutoff = max(1, int(len(differences) * 0.75))
    return sum(sorted(differences)[:cutoff]) / cutoff


def register(scene: Scene, radius: int = 2) -> tuple[int, int]:
    candidates = []
    for dx in range(-radius, radius + 1):
        for dy in range(-radius, radius + 1):
            candidates.append((registration_score(scene.before, scene.after, dx, dy), abs(dx) + abs(dy), dx, dy))
    _, _, dx, dy = min(candidates)
    return dx, dy


def difference_grid(scene: Scene, shift: tuple[int, int]) -> tuple[tuple[float | None, ...], ...]:
    dx, dy = shift
    size = len(scene.before)
    output = []
    for y in range(size):
        row = []
        for x in range(size):
            ax, ay = x + dx, y + dy
            row.append(abs(scene.before[y][x] - scene.after[ay][ax]) if 0 <= ax < size and 0 <= ay < size else None)
        output.append(tuple(row))
    return tuple(output)


def segmentation_metrics(scenes: Sequence[Scene], threshold: float, register_images: bool = True,
                         uncertainty_fraction: float = 0.18) -> dict[str, float]:
    tp = fp = tn = fn = review = valid = registration_hits = 0
    for scene in scenes:
        shift = register(scene) if register_images else (0, 0)
        registration_hits += int(shift == scene.true_shift)
        differences = difference_grid(scene, shift)
        lower = threshold * (1 - uncertainty_fraction)
        upper = threshold * (1 + uncertainty_fraction)
        for y, row in enumerate(differences):
            for x, value in enumerate(row):
                if x < 2 or y < 2 or x >= len(row) - 2 or y >= len(differences) - 2:
                    continue
                if value is None:
                    continue
                valid += 1
                truth = bool(scene.damage_mask[y][x])
                prediction = value >= threshold
                review += int(lower <= value <= upper)
                tp += int(truth and prediction)
                fp += int(not truth and prediction)
                tn += int(not truth and not prediction)
                fn += int(truth and not prediction)
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    iou = tp / (tp + fp + fn) if tp + fp + fn else 0.0
    return {
        "precision": precision,
        "recall": recall,
        "dice": 2 * precision * recall / (precision + recall) if precision + recall else 0.0,
        "iou": iou,
        "false_positive_rate": fp / (fp + tn) if fp + tn else 0.0,
        "review_fraction": review / max(1, valid),
        "registration_accuracy": registration_hits / max(1, len(scenes)),
        "evaluated_cells": float(valid),
    }


def tune_threshold(calibration: Sequence[Scene]) -> tuple[float, dict[str, float]]:
    best = None
    for step in range(8, 61):
        threshold = step / 2
        metrics = segmentation_metrics(calibration, threshold, register_images=True)
        objective = metrics["dice"] - 0.25 * metrics["false_positive_rate"]
        key = (objective, metrics["recall"], -threshold)
        if best is None or key > best[0]:
            best = (key, threshold, metrics)
    assert best is not None
    return best[1], best[2]

