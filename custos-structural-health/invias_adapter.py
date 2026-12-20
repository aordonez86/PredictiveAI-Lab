"""Strict local adapter for public INVÍAS bridge-inventory CSV exports."""

from __future__ import annotations

import csv
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class BridgeRecord:
    name: str
    road: str
    administrator: str
    material_code: int | None
    total_span_m: float | None
    inspection_date_raw: str | None
    evidence_label: str = "public_invias_inventory"


def _optional_float(value: str) -> float | None:
    cleaned = value.strip()
    if not cleaned:
        return None
    parsed = float(cleaned)
    if not math.isfinite(parsed) or parsed < 0:
        raise ValueError("numeric bridge value must be finite and non-negative")
    return parsed


def _optional_int(value: str) -> int | None:
    parsed = _optional_float(value)
    if parsed is None:
        return None
    if not parsed.is_integer():
        raise ValueError("material code must be an integer")
    return int(parsed)


def load_invias_csv(path: Path) -> list[BridgeRecord]:
    required = {
        "nombre", "carretera", "administrador", "material",
        "luz_total", "fecha_de_inspecci_n",
    }
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        fields = set(reader.fieldnames or [])
        if not required.issubset(fields):
            missing = sorted(required - fields)
            raise ValueError(f"missing INVÍAS columns: {', '.join(missing)}")
        records: list[BridgeRecord] = []
        for line_number, row in enumerate(reader, start=2):
            name = row["nombre"].strip()
            if not name:
                raise ValueError(f"empty bridge name on line {line_number}")
            try:
                records.append(BridgeRecord(
                    name=name,
                    road=row["carretera"].strip(),
                    administrator=row["administrador"].strip(),
                    material_code=_optional_int(row["material"]),
                    total_span_m=_optional_float(row["luz_total"]),
                    inspection_date_raw=row["fecha_de_inspecci_n"].strip() or None,
                ))
            except ValueError as error:
                raise ValueError(f"invalid INVÍAS row {line_number}: {error}") from error
    return records
