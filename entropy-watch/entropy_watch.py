"""Streaming entropy-source health tests and explicitly separate diagnostics."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from dataclasses import asdict, dataclass
from functools import lru_cache
from pathlib import Path
from typing import Iterable, Sequence


@dataclass(frozen=True)
class HealthConfig:
    min_entropy_per_sample: float = 0.80
    alpha: float = 2 ** -20
    apt_window_size: int = 1024
    autocorrelation_lags: int = 16
    autocorrelation_threshold: float = 0.20

    def validate(self) -> None:
        if not 0 < self.min_entropy_per_sample <= 1:
            raise ValueError("min_entropy_per_sample must be within (0, 1]")
        if not 0 < self.alpha < 1:
            raise ValueError("alpha must be within (0, 1)")
        if self.apt_window_size < 16:
            raise ValueError("apt_window_size must be at least 16")
        if self.autocorrelation_lags < 1:
            raise ValueError("autocorrelation_lags must be positive")


def repetition_count_cutoff(min_entropy_per_sample: float, alpha: float) -> int:
    if not 0 < min_entropy_per_sample <= 1 or not 0 < alpha < 1:
        raise ValueError("invalid cutoff parameters")
    return 1 + math.ceil(-math.log2(alpha) / min_entropy_per_sample)


def _binomial_tail(n: int, probability: float, cutoff: int) -> float:
    return sum(
        math.comb(n, count)
        * probability ** count
        * (1 - probability) ** (n - count)
        for count in range(cutoff, n + 1)
    )


@lru_cache(maxsize=64)
def adaptive_proportion_cutoff(window_size: int, min_entropy_per_sample: float, alpha: float) -> int:
    """Return the first count whose conservative binomial tail is at most alpha."""

    if window_size < 2 or not 0 < min_entropy_per_sample <= 1 or not 0 < alpha < 1:
        raise ValueError("invalid cutoff parameters")
    maximum_symbol_probability = 2 ** (-min_entropy_per_sample)
    start = math.ceil(window_size * maximum_symbol_probability)
    for cutoff in range(start, window_size + 1):
        if _binomial_tail(window_size, maximum_symbol_probability, cutoff) <= alpha:
            return cutoff
    return window_size + 1


class BinaryHealthMonitor:
    """Online RCT and non-overlapping-window APT for binary samples."""

    def __init__(self, config: HealthConfig = HealthConfig()) -> None:
        config.validate()
        self.config = config
        self.rct_cutoff = repetition_count_cutoff(config.min_entropy_per_sample, config.alpha)
        self.apt_cutoff = adaptive_proportion_cutoff(
            config.apt_window_size, config.min_entropy_per_sample, config.alpha
        )
        self.index = -1
        self.previous: int | None = None
        self.run_length = 0
        self.rct_alerted = False
        self.window_counts = [0, 0]
        self.window_position = 0
        self.apt_alerted = False

    def update(self, sample: int) -> list[dict[str, int | str]]:
        if sample not in (0, 1):
            raise ValueError("binary monitor accepts only 0 or 1")
        self.index += 1
        alerts: list[dict[str, int | str]] = []

        if sample == self.previous:
            self.run_length += 1
        else:
            self.previous = sample
            self.run_length = 1
            self.rct_alerted = False
        if self.run_length >= self.rct_cutoff and not self.rct_alerted:
            alerts.append({
                "test": "repetition_count",
                "index": self.index,
                "observed": self.run_length,
                "cutoff": self.rct_cutoff,
            })
            self.rct_alerted = True

        self.window_counts[sample] += 1
        self.window_position += 1
        largest_count = max(self.window_counts)
        if largest_count >= self.apt_cutoff and not self.apt_alerted:
            alerts.append({
                "test": "adaptive_proportion",
                "index": self.index,
                "observed": largest_count,
                "cutoff": self.apt_cutoff,
            })
            self.apt_alerted = True
        if self.window_position == self.config.apt_window_size:
            self.window_position = 0
            self.window_counts = [0, 0]
            self.apt_alerted = False
        return alerts


def mcv_min_entropy(bits: Sequence[int], *, confidence_z: float = 2.576) -> dict[str, float]:
    """Conservative binary most-common-value diagnostic with a normal bound."""

    if not bits:
        raise ValueError("bits must be non-empty")
    if any(bit not in (0, 1) for bit in bits):
        raise ValueError("bits must be binary")
    observed = max(sum(bits), len(bits) - sum(bits)) / len(bits)
    standard_error = math.sqrt(observed * (1 - observed) / len(bits))
    upper_probability = min(1.0, observed + confidence_z * standard_error)
    return {
        "observed_max_probability": round(observed, 6),
        "upper_max_probability": round(upper_probability, 6),
        "min_entropy_lower_bound": round(-math.log2(upper_probability), 6) if upper_probability else 0.0,
    }


def lag_autocorrelations(bits: Sequence[int], max_lag: int) -> list[float]:
    if len(bits) <= max_lag:
        raise ValueError("stream must be longer than max_lag")
    mean = sum(bits) / len(bits)
    variance = sum((bit - mean) ** 2 for bit in bits)
    if variance == 0:
        return [1.0] * max_lag
    correlations: list[float] = []
    for lag in range(1, max_lag + 1):
        covariance = sum((bits[index] - mean) * (bits[index + lag] - mean) for index in range(len(bits) - lag))
        correlations.append(covariance / variance)
    return correlations


def restart_prefix_audit(streams: Sequence[Sequence[int]], prefix_length: int = 256) -> dict[str, object]:
    if prefix_length < 16:
        raise ValueError("prefix_length must be at least 16")
    digests: list[str] = []
    for stream in streams:
        if len(stream) < prefix_length:
            raise ValueError("every restart stream must contain the full prefix")
        if any(bit not in (0, 1) for bit in stream):
            raise ValueError("restart streams must be binary")
        packed = "".join(str(bit) for bit in stream[:prefix_length]).encode("ascii")
        digests.append(hashlib.sha256(packed).hexdigest())
    unique = len(set(digests))
    return {
        "streams": len(streams),
        "prefix_length": prefix_length,
        "duplicate_prefixes": len(streams) - unique,
        "pass": unique == len(streams),
        "scope": "experimental exact-prefix diagnostic; not an SP 800-90B restart assessment",
    }


def analyze_stream(name: str, bits: Sequence[int], config: HealthConfig = HealthConfig()) -> dict[str, object]:
    monitor = BinaryHealthMonitor(config)
    alerts: list[dict[str, int | str]] = []
    for bit in bits:
        alerts.extend(monitor.update(bit))
    correlations = lag_autocorrelations(bits, min(config.autocorrelation_lags, len(bits) - 1))
    max_index = max(range(len(correlations)), key=lambda index: abs(correlations[index]))
    max_correlation = correlations[max_index]
    return {
        "scenario": name,
        "samples": len(bits),
        "configured_min_entropy": config.min_entropy_per_sample,
        "rct_cutoff": monitor.rct_cutoff,
        "apt_cutoff": monitor.apt_cutoff,
        "health_test_alerts": alerts,
        "health_test_failure": bool(alerts),
        "first_health_alert_index": alerts[0]["index"] if alerts else None,
        "mcv_diagnostic": mcv_min_entropy(bits),
        "autocorrelation_diagnostic": {
            "max_absolute_correlation": round(abs(max_correlation), 6),
            "signed_correlation": round(max_correlation, 6),
            "lag": max_index + 1,
            "threshold": config.autocorrelation_threshold,
            "flag": abs(max_correlation) >= config.autocorrelation_threshold,
            "scope": "experimental dependence diagnostic; not an SP 800-90B validation claim",
        },
    }


def generate_scenarios(*, seed: int = 20261219, samples: int = 8_192) -> dict[str, list[int]]:
    if samples < 1024:
        raise ValueError("samples must be at least 1024")
    healthy_rng = random.Random(seed)
    biased_rng = random.Random(seed + 1)
    stuck_rng = random.Random(seed + 2)
    healthy = [healthy_rng.getrandbits(1) for _ in range(samples)]
    biased = [1 if biased_rng.random() < 0.82 else 0 for _ in range(samples)]
    stuck = [stuck_rng.getrandbits(1) for _ in range(samples)]
    start = samples // 3
    stuck[start:start + 192] = [1] * 192
    pattern = [0, 0, 1, 1]
    periodic = [pattern[index % len(pattern)] for index in range(samples)]
    return {"healthy": healthy, "biased": biased, "stuck_run": stuck, "periodic": periodic}


def build_report(*, seed: int = 20261219, samples: int = 8_192) -> dict[str, object]:
    config = HealthConfig()
    scenarios = generate_scenarios(seed=seed, samples=samples)
    analyses = [analyze_stream(name, bits, config) for name, bits in scenarios.items()]

    restart_rngs = [random.Random(seed + 100 + index) for index in range(3)]
    restart_streams = [[rng.getrandbits(1) for _ in range(512)] for rng in restart_rngs]
    restart_streams.append(list(restart_streams[0]))
    return {
        "project": "ENTROPY WATCH",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "seed": seed,
        "config": asdict(config),
        "scenario_results": analyses,
        "restart_prefix_audit": restart_prefix_audit(restart_streams),
        "summary": {
            "scenarios": len(analyses),
            "health_failures": sum(bool(item["health_test_failure"]) for item in analyses),
            "experimental_dependence_flags": sum(
                bool(item["autocorrelation_diagnostic"]["flag"]) for item in analyses
            ),
            "healthy_health_alerts": len(analyses[0]["health_test_alerts"]),
        },
        "limitations": [
            "The experiment uses binary synthetic streams and does not validate a physical entropy source.",
            "RCT and APT are continuous health tests, not a complete SP 800-90B validation campaign.",
            "MCV and autocorrelation outputs are bounded diagnostics and do not establish independent entropy.",
            "Cutoffs depend on the declared min-entropy assumption, binary alphabet, window size and alpha.",
        ],
    }


def parse_bit_file(path: Path) -> list[int]:
    text = path.read_text(encoding="utf-8")
    invalid = {character for character in text if character not in "01 \t\r\n"}
    if invalid:
        raise ValueError("input contains non-binary, non-whitespace characters")
    bits = [int(character) for character in text if character in "01"]
    if not bits:
        raise ValueError("input contains no binary samples")
    return bits


def main() -> None:
    parser = argparse.ArgumentParser(description="Run local binary entropy-source health diagnostics.")
    parser.add_argument("bits", type=Path, help="text file containing 0 and 1 samples")
    parser.add_argument("--output", type=Path, default=Path("entropy-report.json"))
    args = parser.parse_args()
    result = analyze_stream(args.bits.stem, parse_bit_file(args.bits))
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output} for {result['samples']} samples")


if __name__ == "__main__":
    main()
