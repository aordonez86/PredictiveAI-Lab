"""Safety and provenance checks for an optional local KTH radar archive."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Iterable, Mapping


EXPECTED_FILENAME = "data_SAAB_SIRS_77GHz_FMCW.npy"
EXPECTED_MD5 = "01d66ba7b1ccc04477a9e69b2813f251"
ALLOWED_LABELS = frozenset({"bird", "drone"})
EXCLUDED_LABELS = frozenset({"human", "person", "pedestrian"})


def md5_digest(path: Path, chunk_size: int = 1024 * 1024) -> str:
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        while chunk := stream.read(chunk_size):
            digest.update(chunk)
    return digest.hexdigest()


def verify_archive(path: Path) -> None:
    if path.name != EXPECTED_FILENAME:
        raise ValueError(f"expected {EXPECTED_FILENAME}, received {path.name}")
    observed = md5_digest(path)
    if observed != EXPECTED_MD5:
        raise ValueError(f"MD5 mismatch: expected {EXPECTED_MD5}, observed {observed}")


def filter_civil_classes(
    records: Iterable[Mapping[str, object]],
    *,
    label_key: str = "label",
) -> list[Mapping[str, object]]:
    """Return bird/drone records and fail closed on missing or human labels."""

    filtered: list[Mapping[str, object]] = []
    for record in records:
        if label_key not in record:
            raise ValueError(f"record has no {label_key!r} field")
        label = str(record[label_key]).strip().lower()
        if label in EXCLUDED_LABELS:
            continue
        if label in ALLOWED_LABELS:
            filtered.append(record)
    return filtered


def inspect_numpy_archive(path: Path) -> dict[str, object]:
    """Inspect safe numeric NPY files without enabling pickle deserialization."""

    verify_archive(path)
    try:
        import numpy as np
    except ImportError as error:
        raise RuntimeError("install requirements-real.txt to inspect the archive") from error
    try:
        array = np.load(path, mmap_mode="r", allow_pickle=False)
    except ValueError as error:
        raise ValueError(
            "archive requires an object-aware conversion; do not enable pickle on an untrusted file. "
            "Follow docs/REAL_DATA_PROTOCOL.md in an isolated environment."
        ) from error
    return {"shape": list(array.shape), "dtype": str(array.dtype), "bytes": int(array.nbytes)}

