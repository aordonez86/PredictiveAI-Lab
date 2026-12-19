"""Partition validation for the optional ITU ARIS acoustic corpus."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Sequence


CANONICAL_DATASET = "imm61/itu-aris-lab-acoustic-drone-dataset"
CANONICAL_DOI = "10.5281/zenodo.22682339"


def load_json(path: Path) -> object:
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def validate_group_partitions(partitions: Mapping[str, Sequence[str]]) -> dict[str, int]:
    """Assert that train, calibration and test contain disjoint source groups."""

    required = ("train", "calibration", "test")
    missing = [name for name in required if name not in partitions]
    if missing:
        raise ValueError(f"missing partitions: {', '.join(missing)}")
    normalized = {name: {str(value) for value in partitions[name]} for name in required}
    if any(not normalized[name] for name in required):
        raise ValueError("every partition must contain at least one source group")
    overlaps = {
        f"{left}-{right}": sorted(normalized[left] & normalized[right])
        for left, right in (("train", "calibration"), ("train", "test"), ("calibration", "test"))
    }
    leaking = {name: values for name, values in overlaps.items() if values}
    if leaking:
        raise ValueError(f"source-group leakage detected: {leaking}")
    return {name: len(normalized[name]) for name in required}


def validate_segment_assignment(
    segment_to_group: Mapping[str, str],
    partition_segments: Mapping[str, Sequence[str]],
) -> dict[str, int]:
    groups: dict[str, list[str]] = {}
    for partition, segments in partition_segments.items():
        partition_groups = []
        for segment in segments:
            if segment not in segment_to_group:
                raise ValueError(f"segment {segment!r} has no source-group mapping")
            partition_groups.append(segment_to_group[segment])
        groups[partition] = partition_groups
    return validate_group_partitions(groups)

