"""Download the optional ITU ARIS dataset through the Hugging Face client."""

from __future__ import annotations

import argparse
from pathlib import Path

from itu_adapter import CANONICAL_DATASET


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--destination", type=Path, default=Path("data/itu-aris"))
    args = parser.parse_args()
    try:
        from huggingface_hub import snapshot_download
    except ImportError as error:
        raise SystemExit("install requirements-real.txt before downloading") from error
    path = snapshot_download(
        repo_id=CANONICAL_DATASET,
        repo_type="dataset",
        local_dir=args.destination,
    )
    print(f"downloaded snapshot to {path}; validate groups and canonical splits before evaluation")


if __name__ == "__main__":
    main()

