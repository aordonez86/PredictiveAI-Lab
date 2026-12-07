"""Day-ahead load forecasts and a hypothetical flexible-load schedule."""
from __future__ import annotations

import datetime as dt
import itertools
import json
import math
from pathlib import Path

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parents[1]
JOBS = ((0.6, 2), (0.4, 3))  # kW, consecutive hours
BASELINE = (17, 18)
LIMIT = 2.0  # hypothetical kW
PRICE = np.array([550] * 7 + [780] * 10 + [1100] * 5 + [550] * 2)


def load_data():
    data = json.loads((ROOT / "data/hourly.json").read_text())
    dates = [dt.date.fromisoformat(r["date"]) for r in data["days"]]
    y = np.array([r["wh"] for r in data["days"]], dtype=float) / 1000
    if y.shape != (len(dates), 24) or not np.isfinite(y).all() or (y < 0).any():
        raise ValueError("Invalid hourly energy")
    if any((b - a).days != 1 for a, b in zip(dates, dates[1:])):
        raise ValueError("Expected consecutive complete days")
    return data, dates, y


def features(dates, y, day):
    if day < 7:
        raise ValueError("Seven historical days required")
    return np.array([[math.sin(h * math.tau / 24), math.cos(h * math.tau / 24),
                      dates[day].weekday(), y[day-1, h], y[day-7, h],
                      y[day-7:day, h].mean(), y[day-1].mean()]
                     for h in range(24)])


def score(actual, predicted):
    actual, predicted = np.asarray(actual), np.asarray(predicted)
    if actual.shape != predicted.shape or actual.size == 0 or not np.isfinite(actual).all() or not np.isfinite(predicted).all():
        raise ValueError("Invalid forecast comparison")
    error = actual - predicted
    return {"mae_kwh": float(np.abs(error).mean()),
            "rmse_kwh": float(np.sqrt(np.mean(error**2))),
            "wape_pct": float(100 * np.abs(error).sum() / np.sum(actual)) if np.sum(actual) > 0 else None}


def job_load(starts):
    load = np.zeros(24)
    for start, (power, duration) in zip(starts, JOBS, strict=True):
        if type(start) is not int or not 7 <= start <= 24-duration:
            raise ValueError("Job outside allowed operating window")
        load[start:start+duration] += power
    return load


def optimize(base, price=PRICE, limit=LIMIT):
    """Exact enumeration of all feasible contiguous schedules."""
    base = np.asarray(base)
    price = np.asarray(price)
    if base.shape != (24,) or price.shape != (24,) or not np.isfinite(base).all() or not np.isfinite(price).all() or (base < 0).any():
        raise ValueError("Invalid hourly inputs")
    options = []
    for starts in itertools.product(*(range(7, 25-duration) for _, duration in JOBS)):
        load = job_load(starts)
        if np.max(base + load) <= limit + 1e-9:
            options.append((float(price @ load), starts))
    return min(options)[1] if options else None


def rounded(value):
    if isinstance(value, float):
        return round(value, 6)
    if isinstance(value, dict):
        return {k: rounded(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [rounded(v) for v in value]
    return value


def run(include_calibration=False):
    meta, dates, y = load_data()
    n = len(y)
    train_end, calibration_end = int(n*.6), int(n*.8)
    X = np.vstack([features(dates, y, d) for d in range(7, train_end)])
    target = y[7:train_end].ravel()
    models = {"ridge": make_pipeline(StandardScaler(), Ridge(alpha=10)),
              "boosting": HistGradientBoostingRegressor(max_iter=100, max_leaf_nodes=15, random_state=42)}
    for model in models.values():
        model.fit(X, target)
    def predictions(start, end):
        result = {"daily_naive": y[start-1:end-1], "weekly_naive": y[start-7:end-7]}
        for name, model in models.items():
            result[name] = np.maximum(0, np.vstack([model.predict(features(dates, y, d)) for d in range(start, end)]))
        return result
    cal = predictions(train_end, calibration_end)
    cal_scores = {k: score(y[train_end:calibration_end], v) for k,v in cal.items()}
    winner = min(cal_scores, key=lambda k: cal_scores[k]["mae_kwh"])
    width = float(np.quantile(np.abs(y[train_end:calibration_end]-cal[winner]), .9, method="higher"))
    test = predictions(calibration_end, n)
    actual = y[calibration_end:]
    predicted = test[winner]
    lower, upper = np.maximum(0, predicted-width), predicted+width
    results = {k: score(actual, v) for k,v in test.items()}
    rows = []
    for d, observed, forecast, bound in zip(dates[calibration_end:], actual, predicted, upper, strict=True):
        starts = optimize(bound)
        baseline = job_load(BASELINE)
        optimized = job_load(starts) if starts is not None else baseline
        rows.append({"date": str(d), "actual": observed.tolist(), "forecast": forecast.tolist(),
                     "lower": np.maximum(0,forecast-width).tolist(), "upper": bound.tolist(),
                     "baseline": baseline.tolist(), "optimized": optimized.tolist(),
                     "starts": starts, "feasible": starts is not None,
                     "baseline_cost": float(PRICE @ (observed+baseline)),
                     "optimized_cost": float(PRICE @ (observed+optimized)),
                     "baseline_peak_exceeded": bool(np.max(observed+baseline)>LIMIT),
                     "optimized_peak_exceeded": bool(np.max(observed+optimized)>LIMIT)})
    total_base = sum(r["baseline_cost"] for r in rows)
    total_opt = sum(r["optimized_cost"] for r in rows)
    report = {"source": meta["source"], "raw_rows": meta["raw_rows"], "complete_days": n,
            "split": {"train": train_end-7, "calibration": calibration_end-train_end, "test": n-calibration_end,
                      "test_start": str(dates[calibration_end]), "test_end": str(dates[-1])},
            "calibration_metrics": cal_scores, "test_metrics": results, "selected": winner,
            "interval_coverage_pct": float(100*np.mean((actual>=lower)&(actual<=upper))),
            "interval_half_width_kwh": width, "tariff_cop_kwh": PRICE.tolist(),
            "limit_kw": LIMIT, "jobs": JOBS, "baseline_starts": BASELINE,
            "summary": {"baseline_cop": total_base, "optimized_cop": total_opt,
                        "savings_pct": 100*(total_base-total_opt)/total_base,
                        "infeasible_days": sum(not r["feasible"] for r in rows),
                        "baseline_exceedance_days": sum(r["baseline_peak_exceeded"] for r in rows),
                        "optimized_exceedance_days": sum(r["optimized_peak_exceeded"] for r in rows)},
            "days": rows}
    if include_calibration:
        report["calibration_residuals"] = (y[train_end:calibration_end]-cal[winner]).tolist()
    return report


if __name__ == "__main__":
    report = rounded(run())
    (ROOT / "public/report.json").write_text(json.dumps(report, separators=(",", ":"))+"\n")
    print(json.dumps({k:v for k,v in report.items() if k!="days"}, indent=2))
