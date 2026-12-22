"""Local-file normalization boundaries for public battery datasets."""

from __future__ import annotations

from typing import Mapping, Sequence


def normalize_nasa_measurements(rows: Sequence[Mapping[str, object]]) -> list[dict[str, float | None]]:
    """Normalize already-loaded NASA-style measurement rows.

    The adapter performs no network access and intentionally leaves dataset
    selection, download, citation, and licensing review to the operator.
    """
    normalized = []
    for row in rows:
        normalized.append({
            "time_seconds": _number(row.get("Time")),
            "temperature_c": _number(row.get("Temperature_measured")),
            "voltage_v": _number(row.get("Voltage_measured")),
            "current_a": _number(row.get("Current_measured")),
            "impedance_ohm": _number(row.get("Battery_impedance")),
        })
    return normalized


def _number(value: object) -> float | None:
    if value is None or value == "":
        return None
    return float(value)
