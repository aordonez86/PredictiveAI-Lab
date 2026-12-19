"""Cross-project integrity checks for the civil defensive sensing track."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping


ROOT = Path(__file__).resolve().parents[1]
PROJECTS = {
    "SPECTRA": "spectra-radar-benchmark",
    "AERIS": "aeris-radar-classification",
    "SONORA": "sonora-acoustic-detection",
    "CIRRUS": "cirrus-uncertainty-lab",
    "VIGIA": "vigia-sensor-fusion",
    "PULSEGUARD": "pulseguard-sensor-health",
}
PROHIBITED_SCHEMA_FIELDS = {
    "latitude",
    "longitude",
    "lat",
    "lon",
    "person_id",
    "target_id",
    "trajectory",
    "identity",
}


def load_json(path: Path) -> object:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def _assert_probability(value: object, name: str) -> None:
    if not isinstance(value, (int, float)) or not 0.0 <= float(value) <= 1.0:
        raise ValueError(f"{name} must be a probability")


def _assert_distinct_seeds(payload: Mapping[str, object], project: str) -> None:
    seeds = payload.get("seeds")
    if not isinstance(seeds, Mapping):
        raise ValueError(f"{project} has no structured seed register")
    values = list(seeds.values())
    if len(values) != len(set(values)):
        raise ValueError(f"{project} reuses a master seed across partitions")


def validate_new_project_metrics(name: str, payload: Mapping[str, object]) -> None:
    _assert_distinct_seeds(payload, name)
    if name == "AERIS":
        metrics = payload["policies"]["open_set_aeris"]
        for field in (
            "known_balanced_accuracy",
            "bird_to_drone_false_alert_rate",
            "unknown_rejection_rate",
            "known_coverage",
        ):
            _assert_probability(metrics[field], f"AERIS.{field}")
        if len(payload["held_out_seed_stability"]["test_seeds"]) < 3:
            raise ValueError("AERIS stability audit requires at least three test seeds")
    elif name == "SONORA":
        primary = payload["group_disjoint_split"]
        _assert_probability(primary["balanced_accuracy"], "SONORA.balanced_accuracy")
        _assert_probability(
            primary["temporal_consolidation"]["drone_group_detection_rate"],
            "SONORA.drone_group_detection_rate",
        )
        if primary["groups_shared_between_partitions"] != 0:
            raise ValueError("SONORA source groups leak across partitions")
        if payload["leaky_random_window_split"]["valid_for_model_selection"] is not False:
            raise ValueError("SONORA must mark the random-window split invalid")
    elif name == "CIRRUS":
        if len(payload["review_frontier"]) < 3:
            raise ValueError("CIRRUS review frontier is incomplete")
        for policy in payload["policies"].values():
            for domain in policy["by_domain"].values():
                _assert_probability(domain["automated_coverage"], "CIRRUS.automated_coverage")
                _assert_probability(domain["error_rate_on_automated"], "CIRRUS.error_rate")


def schema_field_names(value: object) -> set[str]:
    fields: set[str] = set()
    if isinstance(value, Mapping):
        properties = value.get("properties")
        if isinstance(properties, Mapping):
            fields.update(str(name).lower() for name in properties)
        for nested in value.values():
            fields.update(schema_field_names(nested))
    elif isinstance(value, list):
        for nested in value:
            fields.update(schema_field_names(nested))
    return fields


def run_validation(root: Path = ROOT) -> dict[str, object]:
    projects = []
    for name, directory in PROJECTS.items():
        result_path = root / directory / "results.json"
        dashboard_path = root / directory / "index.html"
        if not result_path.is_file() or not dashboard_path.is_file():
            raise FileNotFoundError(f"{name} is missing results.json or index.html")
        payload = load_json(result_path)
        if not isinstance(payload, Mapping):
            raise ValueError(f"{name} results must be a JSON object")
        evidence = str(payload.get("evidence", "")).lower()
        if "synthetic" not in evidence:
            raise ValueError(f"{name} does not identify its committed evidence as synthetic")
        if name in {"AERIS", "SONORA", "CIRRUS"}:
            validate_new_project_metrics(name, payload)
        projects.append(
            {
                "project": name,
                "directory": directory,
                "version": payload.get("version", payload.get("schema_version", "legacy")),
                "evidence": payload["evidence"],
                "results_bytes": result_path.stat().st_size,
                "dashboard_bytes": dashboard_path.stat().st_size,
                "status": "verified",
            }
        )

    schema = load_json(root / "cirrus-uncertainty-lab" / "schema" / "event.schema.json")
    prohibited = sorted(schema_field_names(schema) & PROHIBITED_SCHEMA_FIELDS)
    if prohibited:
        raise ValueError(f"CIRRUS event schema contains prohibited fields: {prohibited}")
    return {
        "suite": "civil-defensive-sensing",
        "version": "1.0.0",
        "projects_verified": len(projects),
        "projects": projects,
        "contracts": {
            "synthetic_evidence_labels": "verified",
            "new_project_seed_separation": "verified",
            "sonora_group_separation": "verified",
            "cirrus_anonymous_schema": "verified",
        },
        "boundary": "civil preventive detection, robustness, reliability and accountable human review",
    }

