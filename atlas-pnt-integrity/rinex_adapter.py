"""Local RINEX observation-file metadata and availability checks."""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class RinexSummary:
    version: float
    file_type: str
    marker_name: str | None
    interval_s: float | None
    epochs: int
    maximum_satellites: int
    evidence_label: str = "public_local_file"


def summarize_rinex(path: Path) -> RinexSummary:
    """Read RINEX 3+ headers and epoch counts without deriving a navigation solution."""

    lines = path.read_text(encoding="ascii", errors="strict").splitlines()
    if not lines:
        raise ValueError("empty RINEX file")
    try:
        version = float(lines[0][:9].strip())
    except ValueError as error:
        raise ValueError("invalid RINEX version") from error
    if version < 3.0:
        raise ValueError("the bounded adapter supports RINEX 3 or newer")
    file_type = lines[0][20:21].strip()
    if file_type != "O":
        raise ValueError("RINEX file is not an observation file")

    marker_name: str | None = None
    interval_s: float | None = None
    header_end: int | None = None
    for index, line in enumerate(lines):
        label = line[60:].strip() if len(line) >= 60 else ""
        if label == "MARKER NAME":
            marker_name = line[:60].strip() or None
        elif label == "INTERVAL":
            try:
                interval_s = float(line[:10].strip())
            except ValueError as error:
                raise ValueError("invalid RINEX interval") from error
        elif label == "END OF HEADER":
            header_end = index
            break
    if header_end is None:
        raise ValueError("RINEX END OF HEADER was not found")

    epochs = 0
    maximum_satellites = 0
    for line_number, line in enumerate(lines[header_end + 1:], start=header_end + 2):
        if not line.startswith(">"):
            continue
        fields = line.split()
        if len(fields) < 9:
            raise ValueError(f"invalid epoch line {line_number}")
        try:
            satellites = int(fields[8])
        except ValueError as error:
            raise ValueError(f"invalid satellite count on line {line_number}") from error
        if satellites < 0:
            raise ValueError(f"negative satellite count on line {line_number}")
        epochs += 1
        maximum_satellites = max(maximum_satellites, satellites)
    if interval_s is not None and (not math.isfinite(interval_s) or interval_s <= 0):
        raise ValueError("RINEX interval must be finite and positive")
    return RinexSummary(version, file_type, marker_name, interval_s, epochs, maximum_satellites)
