"""Convert UCI 10-minute appliance Wh readings into complete hourly days."""
import argparse
import csv
import datetime as dt
import hashlib
import json
import zipfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def convert(path: Path) -> dict:
    hours = defaultdict(list)
    seen = set()
    with zipfile.ZipFile(path) as archive, archive.open("energydata_complete.csv") as raw:
        import io
        for row in csv.DictReader(io.TextIOWrapper(raw, encoding="utf-8")):
            stamp = dt.datetime.fromisoformat(row["date"])
            if stamp in seen or stamp.minute % 10 or stamp.second:
                raise ValueError("Invalid or duplicate timestamp")
            seen.add(stamp)
            value = int(row["Appliances"])
            if value < 0:
                raise ValueError("Negative energy")
            hours[stamp.replace(minute=0)].append(value)
    days = defaultdict(dict)
    for stamp, samples in sorted(hours.items()):
        if len(samples) == 6:
            days[stamp.date()][stamp.hour] = sum(samples)
    complete = [(str(d), [h[i] for i in range(24)]) for d, h in sorted(days.items()) if len(h) == 24]
    return {"source": "UCI Appliances Energy Prediction (2016)", "unit": "Wh per hour",
            "raw_rows": len(seen), "complete_days": len(complete),
            "archive_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "days": [{"date": d, "wh": x} for d, x in complete]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("zip", type=Path)
    args = parser.parse_args()
    data = convert(args.zip)
    # Compact, one day per line.
    out = ROOT / "data" / "hourly.json"
    head = {k: v for k, v in data.items() if k != "days"}
    out.write_text(json.dumps(head)[:-1] + ', "days": [\n' +
                   ',\n'.join(json.dumps(x, separators=(",", ":")) for x in data["days"]) +
                   '\n]}\n')
    print(head)
