"""Strict normalization for a user-supplied NASA FIRMS CSV export."""

from __future__ import annotations

import csv
import datetime as dt
import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class FirmsRecord:
    latitude_deg: float
    longitude_deg: float
    acquired_at_utc: str
    brightness_k: float
    frp_mw: float
    confidence_raw: str
    confidence_category: str | None
    confidence_pct: float | None
    satellite: str
    instrument: str
    evidence_label: str = "public_nasa_firms"


def _confidence(value: str) -> tuple[str, str | None, float | None]:
    normalized = value.strip().lower()
    categories = {"l": "low", "n": "nominal", "h": "high", "low": "low", "nominal": "nominal", "high": "high"}
    if normalized in categories:
        return value.strip(), categories[normalized], None
    numeric = float(normalized)
    if not 0 <= numeric <= 100:
        raise ValueError("confidence must be between 0 and 100")
    return value.strip(), None, numeric


def _brightness(row: dict[str, str]) -> float:
    for name in ("bright_ti4", "brightness", "bright_t31"):
        if row.get(name, "").strip():
            return float(row[name])
    raise ValueError("FIRMS row has no supported brightness field")


def _acquired_at(date_value: str, time_value: str) -> str:
    cleaned_time = time_value.strip().zfill(4)
    moment = dt.datetime.strptime(f"{date_value.strip()} {cleaned_time}", "%Y-%m-%d %H%M")
    return moment.replace(tzinfo=dt.timezone.utc).isoformat().replace("+00:00", "Z")


def load_firms_csv(path: Path) -> list[FirmsRecord]:
    """Read a local export without network access or persistence side effects."""

    required = {"latitude", "longitude", "acq_date", "acq_time", "confidence", "frp", "satellite", "instrument"}
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not required.issubset(reader.fieldnames):
            missing = sorted(required - set(reader.fieldnames or []))
            raise ValueError(f"missing FIRMS columns: {', '.join(missing)}")
        records: list[FirmsRecord] = []
        for line_number, row in enumerate(reader, start=2):
            try:
                latitude = float(row["latitude"])
                longitude = float(row["longitude"])
                brightness = _brightness(row)
                frp = float(row["frp"])
                confidence_raw, confidence_category, confidence_pct = _confidence(row["confidence"])
                finite_values = [latitude, longitude, brightness, frp]
                if confidence_pct is not None:
                    finite_values.append(confidence_pct)
                if not all(math.isfinite(value) for value in finite_values):
                    raise ValueError("numeric values must be finite")
                if not -90 <= latitude <= 90 or not -180 <= longitude <= 180 or frp < 0:
                    raise ValueError("coordinate or FRP value is outside its valid range")
                records.append(FirmsRecord(
                    latitude_deg=latitude,
                    longitude_deg=longitude,
                    acquired_at_utc=_acquired_at(row["acq_date"], row["acq_time"]),
                    brightness_k=brightness,
                    frp_mw=frp,
                    confidence_raw=confidence_raw,
                    confidence_category=confidence_category,
                    confidence_pct=confidence_pct,
                    satellite=row["satellite"].strip(),
                    instrument=row["instrument"].strip(),
                ))
            except (TypeError, ValueError) as error:
                raise ValueError(f"invalid FIRMS row {line_number}: {error}") from error
    return records
