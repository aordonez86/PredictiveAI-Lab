"""Privacy-bounded integrity checks for synthetic Remote ID-like messages."""

from __future__ import annotations

import argparse
import json
import math
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence


SCENARIOS = {
    "normal",
    "missing_field",
    "stale_time",
    "replay",
    "impossible_motion",
    "altitude_rate",
    "low_signal",
}
REQUIRED_FIELDS = {
    "scenario",
    "session_id",
    "sequence",
    "received_at_s",
    "time_mark_s",
    "latitude_deg",
    "longitude_deg",
    "altitude_m",
    "speed_mps",
    "heading_deg",
    "emergency_status",
    "signal_quality_dbm",
    "fault_kind",
    "fault_active",
    "evidence_label",
}


@dataclass(frozen=True)
class IntegrityDecision:
    decision: str
    issues: tuple[str, ...]
    session_id: str | None
    retention_state_count: int
    implied_speed_mps: float | None = None
    vertical_rate_mps: float | None = None


def _finite_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def validate_frame(frame: dict[str, Any]) -> list[str]:
    issues: list[str] = []
    missing = REQUIRED_FIELDS - frame.keys()
    if missing:
        return ["missing_field"]
    if frame["scenario"] not in SCENARIOS:
        issues.append("unsupported_scenario")
    if frame["evidence_label"] != "synthetic":
        issues.append("unsupported_evidence")
    if not isinstance(frame["session_id"], str) or not frame["session_id"]:
        issues.append("invalid_session")
    if not isinstance(frame["sequence"], int) or frame["sequence"] < 0:
        issues.append("invalid_sequence")
    numeric_fields = (
        "received_at_s", "time_mark_s", "latitude_deg", "longitude_deg",
        "altitude_m", "speed_mps", "heading_deg", "signal_quality_dbm",
    )
    if any(not _finite_number(frame[field]) for field in numeric_fields):
        issues.append("invalid_numeric_field")
        return issues
    if not -90 <= frame["latitude_deg"] <= 90 or not -180 <= frame["longitude_deg"] <= 180:
        issues.append("location_out_of_range")
    if not -500 <= frame["altitude_m"] <= 20_000:
        issues.append("altitude_out_of_range")
    if not 0 <= frame["speed_mps"] <= 200:
        issues.append("speed_out_of_range")
    if not 0 <= frame["heading_deg"] < 360:
        issues.append("heading_out_of_range")
    if frame["emergency_status"] not in {"none", "declared"}:
        issues.append("invalid_emergency_status")
    return issues


def haversine_m(left: dict[str, Any], right: dict[str, Any]) -> float:
    radius = 6_371_000.0
    lat1 = math.radians(left["latitude_deg"])
    lat2 = math.radians(right["latitude_deg"])
    delta_lat = lat2 - lat1
    delta_lon = math.radians(right["longitude_deg"] - left["longitude_deg"])
    value = math.sin(delta_lat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(delta_lon / 2) ** 2
    return 2 * radius * math.asin(min(1.0, math.sqrt(value)))


class RemoteIdIntegrityMonitor:
    """Keep one prior frame per ephemeral session and evict it after a short TTL."""

    def __init__(
        self,
        *,
        retention_s: float = 15.0,
        stale_limit_s: float = 3.0,
        signal_floor_dbm: float = -92.0,
        horizontal_speed_limit_mps: float = 55.0,
        vertical_rate_limit_mps: float = 18.0,
        acceleration_limit_mps2: float = 15.0,
    ) -> None:
        self.retention_s = retention_s
        self.stale_limit_s = stale_limit_s
        self.signal_floor_dbm = signal_floor_dbm
        self.horizontal_speed_limit_mps = horizontal_speed_limit_mps
        self.vertical_rate_limit_mps = vertical_rate_limit_mps
        self.acceleration_limit_mps2 = acceleration_limit_mps2
        self._latest: dict[str, dict[str, Any]] = {}

    @property
    def retained_sessions(self) -> int:
        return len(self._latest)

    def _evict(self, received_at_s: float) -> None:
        expired = [
            session_id
            for session_id, previous in self._latest.items()
            if received_at_s - previous["received_at_s"] > self.retention_s
        ]
        for session_id in expired:
            del self._latest[session_id]

    def update(self, frame: dict[str, Any]) -> IntegrityDecision:
        structural = validate_frame(frame)
        received = frame.get("received_at_s")
        if _finite_number(received):
            self._evict(float(received))
        session_id = frame.get("session_id") if isinstance(frame.get("session_id"), str) else None
        if structural:
            return IntegrityDecision("review", tuple(structural), session_id, self.retained_sessions)

        if frame["signal_quality_dbm"] < self.signal_floor_dbm:
            return IntegrityDecision(
                "unknown", ("insufficient_signal_quality",), session_id, self.retained_sessions
            )

        issues: list[str] = []
        implied_speed: float | None = None
        vertical_rate: float | None = None
        if abs(frame["received_at_s"] - frame["time_mark_s"]) > self.stale_limit_s:
            issues.append("stale_time_mark")

        previous = self._latest.get(frame["session_id"])
        if previous is not None:
            delta_time = frame["time_mark_s"] - previous["time_mark_s"]
            if frame["sequence"] <= previous["sequence"] or delta_time <= 0:
                issues.append("replay_or_reorder")
            else:
                implied_speed = haversine_m(previous, frame) / delta_time
                vertical_rate = abs(frame["altitude_m"] - previous["altitude_m"]) / delta_time
                acceleration = abs(frame["speed_mps"] - previous["speed_mps"]) / delta_time
                if implied_speed > self.horizontal_speed_limit_mps:
                    issues.append("impossible_horizontal_motion")
                if vertical_rate > self.vertical_rate_limit_mps:
                    issues.append("impossible_vertical_rate")
                if acceleration > self.acceleration_limit_mps2:
                    issues.append("impossible_acceleration")

        # A rejected observation must not become the reference for the next one.
        # This prevents a single corrupt frame from creating a cascade of alerts.
        if not issues:
            self._latest[frame["session_id"]] = dict(frame)
        return IntegrityDecision(
            "review" if issues else "accept",
            tuple(dict.fromkeys(issues)),
            session_id,
            self.retained_sessions,
            implied_speed,
            vertical_rate,
        )


def schema_baseline(frame: dict[str, Any]) -> str:
    return "review" if validate_frame(frame) else "accept"


def generate_session(
    scenario: str,
    *,
    seed: int,
    session_number: int,
    frames: int = 38,
    fault_start: int = 15,
    fault_length: int = 8,
    start_time_s: float = 0.0,
) -> list[dict[str, Any]]:
    if scenario not in SCENARIOS:
        raise ValueError(f"unsupported scenario: {scenario}")
    rng = random.Random(seed)
    session_id = f"synthetic-{scenario}-{session_number:03d}"
    base_latitude = 4.60 + session_number * 0.0003
    base_longitude = -74.12 + session_number * 0.0002
    generated: list[dict[str, Any]] = []
    for index in range(frames):
        active = fault_start <= index < fault_start + fault_length and scenario != "normal"
        frame: dict[str, Any] = {
            "scenario": scenario,
            "session_id": session_id,
            "sequence": index,
            "received_at_s": start_time_s + float(index) + 0.2,
            "time_mark_s": start_time_s + float(index),
            "latitude_deg": base_latitude + index * 7.2e-5 + rng.gauss(0.0, 1e-7),
            "longitude_deg": base_longitude + rng.gauss(0.0, 1e-7),
            "altitude_m": 85.0 + 0.15 * index + rng.gauss(0.0, 0.03),
            "speed_mps": 8.0 + rng.gauss(0.0, 0.05),
            "heading_deg": 0.0,
            "emergency_status": "none",
            "signal_quality_dbm": -68.0 + rng.gauss(0.0, 1.0),
            "fault_kind": "none",
            "fault_active": active,
            "evidence_label": "synthetic",
        }
        if active and scenario == "missing_field":
            frame["fault_kind"] = "missing_field"
            del frame["speed_mps"]
        elif active and scenario == "stale_time":
            frame["fault_kind"] = "stale_time_mark"
            frame["time_mark_s"] -= 9.0
        elif active and scenario == "replay":
            frame["fault_kind"] = "replay_or_reorder"
            frame["sequence"] -= 10
            frame["time_mark_s"] -= 10.0
        elif active and scenario == "impossible_motion":
            frame["fault_kind"] = "impossible_horizontal_motion"
            frame["latitude_deg"] += 0.025 if index % 2 == 0 else -0.025
        elif active and scenario == "altitude_rate":
            frame["fault_kind"] = "impossible_vertical_rate"
            frame["altitude_m"] += 45.0 * (index - fault_start + 1)
        elif active and scenario == "low_signal":
            frame["fault_kind"] = "insufficient_signal_quality"
            frame["signal_quality_dbm"] = -105.0
        generated.append(frame)
    return generated


def generate_dataset(*, seed: int = 20261219, sessions_per_scenario: int = 8) -> list[dict[str, Any]]:
    dataset: list[dict[str, Any]] = []
    dataset_session_index = 0
    for scenario_index, scenario in enumerate(sorted(SCENARIOS)):
        for session in range(sessions_per_scenario):
            dataset.extend(
                generate_session(
                    scenario,
                    seed=seed + scenario_index * 1000 + session,
                    session_number=scenario_index * 100 + session,
                    start_time_s=dataset_session_index * 100.0,
                )
            )
            dataset_session_index += 1
    return dataset


def _metrics(truth: Sequence[bool], predictions: Sequence[bool]) -> dict[str, float | int]:
    tp = sum(a and p for a, p in zip(truth, predictions))
    fp = sum(not a and p for a, p in zip(truth, predictions))
    tn = sum(not a and not p for a, p in zip(truth, predictions))
    fn = sum(a and not p for a, p in zip(truth, predictions))
    return {
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision": round(tp / (tp + fp), 6) if tp + fp else 1.0,
        "recall": round(tp / (tp + fn), 6) if tp + fn else 1.0,
        "false_positive_rate": round(fp / (fp + tn), 6) if fp + tn else 0.0,
    }


def evaluate_dataset(frames: Sequence[dict[str, Any]]) -> dict[str, Any]:
    monitor = RemoteIdIntegrityMonitor()
    decisions = [monitor.update(frame) for frame in frames]
    baseline = [schema_baseline(frame) for frame in frames]
    integrity_truth = [
        bool(frame.get("fault_active")) and frame.get("scenario") != "low_signal"
        for frame in frames
    ]
    monitor_review = [decision.decision == "review" for decision in decisions]
    baseline_review = [decision == "review" for decision in baseline]
    low_signal_pairs = [
        decision.decision == "unknown"
        for frame, decision in zip(frames, decisions)
        if frame.get("scenario") == "low_signal" and frame.get("fault_active")
    ]

    scenario_results: list[dict[str, Any]] = []
    for scenario in sorted(SCENARIOS):
        indexes = [index for index, frame in enumerate(frames) if frame.get("scenario") == scenario]
        scenario_truth = [integrity_truth[index] for index in indexes]
        scenario_pred = [monitor_review[index] for index in indexes]
        scenario_results.append({
            "scenario": scenario,
            "frames": len(indexes),
            "fault_frames": sum(frame.get("fault_active", False) for frame in (frames[index] for index in indexes)),
            "review_frames": sum(scenario_pred),
            "unknown_frames": sum(decisions[index].decision == "unknown" for index in indexes),
            "integrity_metrics": _metrics(scenario_truth, scenario_pred),
        })

    return {
        "project": "ORBITA",
        "version": "1.0.0",
        "evidence_label": "synthetic",
        "summary": {
            "frames": len(frames),
            "sessions": len({frame.get("session_id") for frame in frames}),
            "monitor": _metrics(integrity_truth, monitor_review),
            "schema_baseline": _metrics(integrity_truth, baseline_review),
            "low_signal_unknown_rate": round(sum(low_signal_pairs) / len(low_signal_pairs), 6),
            "retained_sessions_at_end": monitor.retained_sessions,
        },
        "scenario_results": scenario_results,
        "privacy_contract": {
            "retention": "one latest frame per ephemeral synthetic session",
            "ttl_seconds": monitor.retention_s,
            "persistent_trajectory": False,
            "control_station_location_collected": False,
        },
        "limitations": [
            "The message contract is a minimized research envelope and is not a legal conformance test.",
            "All identifiers, positions and faults are synthetic.",
            "Thresholds illustrate integrity checks and require aircraft-specific validation.",
            "The project does not receive radio signals, locate operators or retain trajectories.",
        ],
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate synthetic Remote ID-like message integrity.")
    parser.add_argument("--input", type=Path)
    parser.add_argument("--output", type=Path, default=Path("orbita-report.json"))
    args = parser.parse_args()
    frames = json.loads(args.input.read_text(encoding="utf-8")) if args.input else generate_dataset()
    result = evaluate_dataset(frames)
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {args.output} with {result['summary']['frames']} frames")


if __name__ == "__main__":
    main()
