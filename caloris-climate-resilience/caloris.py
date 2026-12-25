"""Historical temperature screening, with past-only climatology."""
import argparse
import datetime as dt
import json
import hashlib
import math
import random
from collections import defaultdict
from pathlib import Path


def parse_power(payload):
    values = payload["properties"]["parameter"]["T2M_MAX"]
    unit = payload.get("parameters", {}).get("T2M_MAX", {}).get("units")
    if unit not in ("C", "degC", "°C"):
        raise ValueError("Expected explicit Celsius metadata")
    return {dt.datetime.strptime(key, "%Y%m%d").date(): value
            for key, value in values.items()}


def usable(value):
    return type(value) in (int, float) and math.isfinite(value) and -90 <= value <= 60


def quantile(values, p):
    values = sorted(values)
    pos = (len(values)-1)*p
    lo = int(pos)
    return values[lo]+(values[min(lo+1,len(values)-1)]-values[lo])*(pos-lo)


def audit(series, cutoff):
    groups = defaultdict(list)
    for day, value in sorted(series.items()):
        if day < cutoff and usable(value):
            groups[day.month].append(value)
    baseline = {month: quantile(values, .95) for month, values in groups.items() if len(values) >= 60}
    if not series or cutoff > max(series):
        raise ValueError("Missing evaluation period")
    day = cutoff
    rows = []
    missing = unscored = 0
    global_values = [v for group in groups.values() for v in group]
    global_threshold = quantile(global_values, .95) if len(global_values) >= 60 else None
    while day <= max(series):
        value = series.get(day)
        if not usable(value):
            missing += 1
        elif day.month not in baseline:
            unscored += 1
        else:
            rows.append({"date": day.isoformat(), "value": value,
                         "monthly_flag": value > baseline[day.month],
                         "global_flag": value > global_threshold})
        day += dt.timedelta(days=1)
    return {"cutoff": cutoff.isoformat(), "reference_counts": {str(k): len(v) for k,v in sorted(groups.items())},
            "threshold_c": {str(k): round(v, 4) for k,v in sorted(baseline.items())},
            "missing_or_invalid": missing, "insufficient_reference": unscored, "scored": len(rows),
            "monthly_flags": sum(r["monthly_flag"] for r in rows),
            "global_flags": sum(r["global_flag"] for r in rows), "rows": rows}


def synthetic(seed):
    rng = random.Random(seed)
    start = dt.date(2010, 1, 1)
    end = dt.date(2025,12,31)
    cutoff = dt.date(2023,1,1)
    series, labels = {}, {}
    day = start
    while day <= end:
        injected = day >= cutoff and rng.random() < .04
        value = 25+7*math.sin(2*math.pi*(day.timetuple().tm_yday-80)/365.25)+rng.gauss(0,1.5)+6*injected
        if rng.random() < .02:
            value = -999
        series[day] = round(value,3)
        labels[day.isoformat()] = injected
        day += dt.timedelta(days=1)
    return series, labels, cutoff


def evaluate():
    counts = {p:dict(tp=0, fp=0, fn=0, tn=0) for p in ("monthly", "global")}
    missing = scored = 0
    for seed in range(3000, 3010):
        series, labels, cutoff = synthetic(seed)
        result = audit(series, cutoff)
        missing += result["missing_or_invalid"]
        scored += result["scored"]
        for row in result["rows"]:
            for p, values in counts.items():
                predicted, truth = row[p+"_flag"], labels[row["date"]]
                key = "tp" if predicted and truth else "fp" if predicted else "fn" if truth else "tn"
                values[key] += 1
    for v in counts.values():
        v["recall"] = round(v["tp"]/(v["tp"]+v["fn"]),6)
        v["false_positive_rate"] = round(v["fp"]/(v["fp"]+v["tn"]),6)
    historical = []
    for path in sorted((Path(__file__).parent / "data").glob("*.json")):
        raw = path.read_bytes()
        payload = json.loads(raw)
        series = parse_power(payload)
        result = audit(series, dt.date(2023,1,1))
        result.pop("rows")
        historical.append({"city_grid_sample": path.stem, "records": len(series),
                           "sha256": hashlib.sha256(raw).hexdigest(),
                           "source_url": payload["source_url"], **result})
    return {"evidence":"synthetic seasonal temperature series with injected warm anomalies",
            "series":10,"scored_days":scored,"missing_or_invalid_days":missing,"policies":counts,
            "historical_evidence": "NASA POWER MERRA-2 city-region grid samples, no event labels",
            "historical": historical}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("file", nargs="?", type=Path)
    parser.add_argument("--cutoff", type=dt.date.fromisoformat, default=dt.date(2023,1,1))
    args = parser.parse_args()
    if args.file:
        if args.file.stat().st_size > 5_000_000:
            parser.error("File exceeds 5 MB")
        result = audit(parse_power(json.loads(args.file.read_text())), args.cutoff)
        result.pop("rows")
        print(json.dumps(result,indent=2))
    else:
        Path("results.json").write_text(json.dumps(evaluate(),indent=2)+"\n")


if __name__ == "__main__":
    main()
