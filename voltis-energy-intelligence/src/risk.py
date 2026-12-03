"""Offline comparison of fixed-tariff scheduling policies with empirical uncertainty."""
from __future__ import annotations

import itertools
import json
from pathlib import Path

import numpy as np

from model import BASELINE, JOBS, LIMIT, PRICE, job_load, optimize, rounded, run

ROOT = Path(__file__).resolve().parents[1]
PENALTIES = (0, 1000, 3000, 6000)
ALPHA = 0.9
SCHEDULES = tuple(itertools.product(*(range(7, 25-duration) for _, duration in JOBS)))
LOADS = np.stack([job_load(s) for s in SCHEDULES])


def tail_mean(values, alpha=ALPHA):
    """Empirical CVaR over the final axis, with fractional boundary weight."""
    values = np.asarray(values, dtype=float)
    if values.ndim == 0 or values.shape[-1] == 0 or not np.isfinite(values).all() or not 0 <= alpha < 1:
        raise ValueError("Expected finite observations and alpha in [0, 1).")
    ranked = np.sort(values, axis=-1)[..., ::-1]
    mass = (1-alpha)*ranked.shape[-1]
    whole = int(mass)
    total = ranked[..., :whole].sum(axis=-1)
    if whole < ranked.shape[-1]:
        total += (mass-whole)*ranked[..., whole]
    return total/mass


def scenarios(forecast, residuals):
    forecast, residuals = np.asarray(forecast), np.asarray(residuals)
    if forecast.shape != (24,) or residuals.ndim != 2 or residuals.shape[1] != 24 or not len(residuals):
        raise ValueError("Expected forecast and daily residuals of 24 hours.")
    if not np.isfinite(forecast).all() or not np.isfinite(residuals).all() or (forecast < 0).any():
        raise ValueError("Inputs must be finite and forecast nonnegative.")
    return np.maximum(0, forecast+residuals)


def choose(forecast, residuals, penalty):
    """Minimize tail composite cost; tie-break by mean and start tuple."""
    if not np.isfinite(penalty) or penalty < 0:
        raise ValueError("Penalty must be finite and nonnegative.")
    base = scenarios(forecast, residuals)
    total = base[None, :, :] + LOADS[:, None, :]
    bill = total @ PRICE
    excess = np.maximum(0, total-LIMIT).sum(axis=-1)
    loss = bill + penalty*excess
    tail = tail_mean(loss)
    mean = loss.mean(axis=-1)
    index = min(range(len(SCHEDULES)), key=lambda i: (tail[i], mean[i], SCHEDULES[i]))
    return SCHEDULES[index]


def assess(observed, starts):
    if starts is None:
        actual_starts = BASELINE
    else:
        actual_starts = starts
    total = np.asarray(observed)+job_load(actual_starts)
    excess = np.maximum(0,total-LIMIT)
    return {"starts": actual_starts, "fallback": starts is None,
            "bill": float(total @ PRICE), "excess_kwh": float(excess.sum()),
            "exceeded": bool(excess.max()>1e-9)}


def summarize(rows, penalty):
    bills = np.array([r["bill"] for r in rows])
    excess = np.array([r["excess_kwh"] for r in rows])
    loss = bills+penalty*excess
    return {"bill_cop": float(bills.sum()), "excess_kwh": float(excess.sum()),
            "exceedance_days": sum(r["exceeded"] for r in rows),
            "fallback_days": sum(r["fallback"] for r in rows),
            "mean_composite_cop": float(loss.mean()),
            "cvar90_composite_cop": float(tail_mean(loss))}


def experiment():
    base = run(include_calibration=True)
    residuals = np.asarray(base.pop("calibration_residuals"))
    rows = []
    for day in base["days"]:
        observed, forecast = day["actual"], day["forecast"]
        policies = {"reference": BASELINE, "point": optimize(forecast),
                    "interval": tuple(day["starts"]) if day["starts"] else None}
        for penalty in PENALTIES:
            policies[f"cvar_{penalty}"] = choose(forecast, residuals, penalty)
        rows.append({"date": day["date"], "policies": {name: assess(observed, starts) for name, starts in policies.items()}})
    summary = {str(p): {name: summarize([r["policies"][name] for r in rows], p)
                        for name in ("reference", "point", "interval", f"cvar_{p}")}
               for p in PENALTIES}
    return rounded({"source": base["source"], "test_days": len(rows), "calibration_days": len(residuals),
                    "candidate_count": len(SCHEDULES), "alpha": ALPHA, "penalties": PENALTIES,
                    "default_penalty": 3000, "limit_kw": LIMIT, "summary": summary, "days": rows})


if __name__ == "__main__":
    report = experiment()
    (ROOT/"public/risk.json").write_text(json.dumps(report,separators=(",",":"))+"\n")
    print(json.dumps(report["summary"],indent=2))
