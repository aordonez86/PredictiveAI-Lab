"""Retrospective, anonymous scene-quality mask evaluation."""
import argparse
import json
import random
from pathlib import Path

# Conservative land/water observation policy. Other categories are excluded.
VALID = {4, 5, 6}
CLOUD = {3, 8, 9, 10}


def validate(grid):
    if not isinstance(grid, list) or not grid or not isinstance(grid[0], list) or not grid[0]:
        raise ValueError("Nonempty rectangular grid required")
    width = len(grid[0])
    if len(grid)*width > 1_000_000:
        raise ValueError("Grid exceeds size limit")
    if any(not isinstance(row, list) or len(row) != width or
           any(type(v) is not int or not 0 <= v <= 11 for v in row) for row in grid):
        raise ValueError("Expected integer SCL classes 0 through 11")


def valid_mask(grid, radius=0):
    validate(grid)
    if type(radius) is not int or not 0 <= radius <= 3:
        raise ValueError("Radius must be an integer from 0 to 3")
    h, w = len(grid), len(grid[0])
    mask = [[v in VALID for v in row] for row in grid]
    for y in range(h):
        for x in range(w):
            if grid[y][x] in CLOUD:
                for i in range(max(0, y-radius), min(h, y+radius+1)):
                    for j in range(max(0, x-radius), min(w, x+radius+1)):
                        if (i-y)**2+(j-x)**2 <= radius**2:
                            mask[i][j] = False
    return mask


def audit(grid, radius=1):
    mask = valid_mask(grid, radius)
    total = len(grid)*len(grid[0])
    usable = sum(sum(row) for row in mask)
    raw = sum(v in VALID for row in grid for v in row)
    return {"pixels": total, "usable": usable, "coverage": round(usable/total, 6),
            "unbuffered_coverage": round(raw/total, 6),
            "buffer_excluded": raw-usable,
            "no_data": sum(v == 0 for row in grid for v in row),
            "classes": {str(k): sum(v == k for row in grid for v in row) for k in range(12)}}


def scene(seed, regime):
    rng = random.Random(seed)
    h = w = 32
    grid = [[rng.choice([4, 5, 6]) for _ in range(w)] for _ in range(h)]
    truth = [[True]*w for _ in range(h)]
    clouds = [(rng.randrange(4, 28), rng.randrange(4, 28)) for _ in range(2 if regime == "sparse" else 8)]
    for y in range(h):
        for x in range(w):
            dist = min((x-a)**2+(y-b)**2 for a, b in clouds)
            if dist <= 4:
                grid[y][x] = 9
                truth[y][x] = False
            elif dist <= 9 and rng.random() < .8:
                truth[y][x] = False
            elif rng.random() < .02:
                grid[y][x] = 0
                truth[y][x] = False
    return grid, truth


def evaluate():
    rows = []
    for regime in ("sparse", "dense"):
        for radius in (0, 1, 2):
            kept = rejected_clean = contaminated = total = 0
            for seed in range(2000, 2060):
                grid, truth = scene(seed, regime)
                mask = valid_mask(grid, radius)
                for mrow, trow in zip(mask, truth):
                    for m, t in zip(mrow, trow):
                        kept += m
                        rejected_clean += not m and t
                        contaminated += m and not t
                        total += 1
            rows.append({"regime": regime, "radius": radius, "pixels": total, "kept": kept,
                         "contaminated_kept": contaminated, "clean_rejected": rejected_clean,
                         "contamination_fraction": round(contaminated/kept, 6) if kept else None})
    return {"evidence": "synthetic SCL-like scenes and stipulated contamination truth",
            "scenes": 120, "policies": rows}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--radius", type=int, default=1)
    args = parser.parse_args()
    if args.file:
        if args.file.stat().st_size > 5_000_000:
            parser.error("File exceeds 5 MB")
        print(json.dumps(audit(json.loads(args.file.read_text()), args.radius), indent=2))
    else:
        Path("results.json").write_text(json.dumps(evaluate(), indent=2) + "\n")


if __name__ == "__main__":
    main()
