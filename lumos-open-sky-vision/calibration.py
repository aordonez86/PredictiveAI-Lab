"""Offline confidence audit; the frozen classifier's decisions never change."""
from __future__ import annotations

from math import exp, log
from statistics import mean
from random import Random


def clipped(value):
    return min(1 - 1e-9, max(1e-9, value))


def temperature(value, t):
    p = clipped(value)
    return 1 / (1 + exp(-log(p / (1 - p)) / t))


def loss(rows, transform):
    return mean(-log(clipped(transform(p)) if y else 1 - clipped(transform(p))) for p, y in rows)


def fit_temperature(rows):
    return min((0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1., 1.5, 2., 3., 5.),
               key=lambda t: loss(rows, lambda p: temperature(p, t)))


def fit_isotonic(rows):
    """Weighted pool-adjacent-violators, pooling equal scores first."""
    blocks = []
    for p, y in sorted(rows):
        if blocks and blocks[-1][0] == p:
            blocks[-1][1] += y
            blocks[-1][2] += 1
        else:
            blocks.append([p, y, 1])
    pooled = []
    for block in blocks:
        pooled.append(block)
        while len(pooled) > 1 and pooled[-2][1] / pooled[-2][2] > pooled[-1][1] / pooled[-1][2]:
            right = pooled.pop()
            left = pooled.pop()
            pooled.append([right[0], left[1] + right[1], left[2] + right[2]])
    return tuple((upper, successes / count) for upper, successes, count in pooled)


def isotonic(value, blocks):
    return next((prob for upper, prob in blocks if value <= upper), blocks[-1][1])


def metrics(rows, transform=lambda p: p):
    predictions = [(transform(p), y) for p, y in rows]
    bins = []
    for index in range(10):
        members = [(p, y) for p, y in predictions if min(9, int(p * 10)) == index]
        if members:
            bins.append({'bin': index, 'count': len(members), 'confidence': mean(p for p, _ in members),
                         'accuracy': mean(y for _, y in members)})
    return {'accuracy': mean(y for _, y in rows), 'brier': mean((p-y)**2 for p,y in predictions),
            'log_loss': loss(rows, transform),
            'ece': sum(b['count'] * abs(b['confidence']-b['accuracy']) for b in bins) / len(rows),
            'reliability': bins}


def risk_coverage(rows, transform):
    result = []
    for threshold in (0.5, 0.7, 0.8, 0.9, 0.95):
        selected = [y for p, y in rows if transform(p) >= threshold]
        result.append({'threshold': threshold, 'coverage': len(selected)/len(rows),
                       'error_rate': 1-mean(selected) if selected else None})
    return result


def bootstrap_delta(groups, transform, seed=94, repeats=400):
    """Paired session bootstrap of binary Brier-score difference."""
    rng = Random(seed)
    deltas = []
    for _ in range(repeats):
        sample = [row for _ in groups for row in rng.choice(groups)]
        deltas.append(mean((transform(p)-y)**2-(p-y)**2 for p,y in sample))
    deltas.sort()
    return [deltas[int(.025*repeats)], deltas[min(repeats-1, int(.975*repeats))]]
