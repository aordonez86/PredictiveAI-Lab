"""Download the optional KTH archive from the canonical Zenodo record."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import urllib.request

from kth_adapter import EXPECTED_FILENAME, verify_archive


RECORD_API = "https://zenodo.org/api/records/5896641"


def download(destination: Path) -> Path:
    destination.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(RECORD_API, timeout=30) as response:
        metadata = json.load(response)
    candidates = [item for item in metadata["files"] if item["key"] == EXPECTED_FILENAME]
    if len(candidates) != 1:
        raise RuntimeError(f"canonical record does not contain exactly one {EXPECTED_FILENAME}")
    target = destination / EXPECTED_FILENAME
    partial = target.with_suffix(target.suffix + ".part")
    with urllib.request.urlopen(candidates[0]["links"]["self"], timeout=60) as response, partial.open("wb") as output:
        while chunk := response.read(1024 * 1024):
            output.write(chunk)
    partial.replace(target)
    verify_archive(target)
    return target


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=Path("data/kth"))
    args = parser.parse_args()
    path = download(args.destination)
    print(f"verified {path}")


if __name__ == "__main__":
    main()

