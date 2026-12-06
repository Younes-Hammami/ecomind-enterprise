"""Manager side: GreenProof (switch assessment), WaterTrap (trade-offs), ReboundGuard (volume)."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .data import METRICS, common_date, row
from .policy import TASK_BENCHMARKS, Policy

PASS, FAIL, INSUFFICIENT = "PASS", "FAIL", "INSUFFICIENT DATA"


def task_quality(r: pd.Series, task: str) -> tuple[float | None, dict]:
    """Mean of the task's benchmarks. Returns None if ANY of them is unknown."""
    vals = {b: r.get(b) for b in TASK_BENCHMARKS[task]}
    if any(v is None or pd.isna(v) for v in vals.values()):
        return None, vals
    return float(np.mean(list(vals.values()))), vals


def watertrap(cur: pd.Series, cand: pd.Series) -> list[str]:
    """Flag any metric that gets worse while another improves."""
    deltas = {m: cand[col] - cur[col] for m, (col, _, _) in METRICS.items()}
    better = [m for m, d in deltas.items() if d < 0]
    worse = [m for m, d in deltas.items() if d > 0]
    alerts = []
    for w in worse:
        col, _, unit = METRICS[w]
        pct = 100 * (cand[col] / cur[col] - 1)
        alerts.append(f"{w} rises {pct:+.1f}% ({cur[col]:.2f} -> {cand[col]:.2f} {unit}) "
                      f"while {', '.join(better)} {'falls' if len(better) == 1 else 'fall'}")
    return alerts if better else []


def evaluate_switch(df: pd.DataFrame, current: str, candidate: str, task: str, length: str,
                    policy: Policy, target_date=None) -> dict:
    """PASS only if every mandatory check has evidence and is met;
    FAIL if an explicit constraint is violated; INSUFFICIENT DATA if evidence is missing."""
    out = {"current": current, "candidate": candidate, "task": task, "length": length,
           "checks": [], "tradeoffs": [], "metrics": None, "date_used": None, "gap_days": None}
    if target_date is None and policy.reference_date != "latest":
        target_date = policy.reference_date
    date, gap = common_date(df, [current, candidate], length, target_date, policy.max_gap_days)
    if date is None:
        out.update(status=INSUFFICIENT, explanation=(
            f"No date within {policy.max_gap_days} days where both configs have '{length}' data. "
            "The output length is never substituted."))
        return out
    out["date_used"], out["gap_days"] = date.date().isoformat(), gap
    cur, cand = row(df, current, length, date), row(df, candidate, length, date)

    checks, missing = [], []
    # 1. quality on the task's benchmarks (same date -> same index scale)
    qc, vc = task_quality(cur, task)
    qn, vn = task_quality(cand, task)
    if qc is None or qn is None:
        missing.append("quality: " + ", ".join(b for b in TASK_BENCHMARKS[task]
                                                if pd.isna(vc[b]) or pd.isna(vn[b])))
    else:
        ok = (qn - qc) >= -policy.max_quality_drop
        checks.append(("quality", bool(ok), f"{task} score {qc:.1f} -> {qn:.1f} ({qn - qc:+.1f} pts, "
                                      f"max drop {policy.max_quality_drop:g})"))
    # 2. latency SLA
    if pd.isna(cand["ttft_s"]):
        missing.append("latency")
    else:
        checks.append(("latency", bool(cand["ttft_s"] <= policy.max_ttft_s),
                       f"time to first token {cand['ttft_s']:.1f}s (SLA {policy.max_ttft_s:g}s)"))
    # 3. environmental objective must improve
    col, std, unit = METRICS[policy.objective]
    d = cand[col] - cur[col]
    disp = math.hypot(cur[std], cand[std])
    note = " (difference smaller than modelled dispersion)" if abs(d) < disp else ""
    checks.append(("objective", bool(d < 0), f"{policy.objective} {cur[col]:.2f} -> {cand[col]:.2f} {unit} "
                                      f"({100 * d / cur[col]:+.1f}%){note}"))
    # 4. WaterTrap
    out["tradeoffs"] = watertrap(cur, cand)
    if out["tradeoffs"] and policy.block_on_tradeoff:
        checks.append(("trade-off", False, "; ".join(out["tradeoffs"])))

    out["metrics"] = pd.DataFrame([
        {"metric": m, "unit": u, "current": cur[c], "current_std": cur[s],
         "candidate": cand[c], "candidate_std": cand[s], "change_%": 100 * (cand[c] / cur[c] - 1)}
        for m, (c, s, u) in METRICS.items()])
    out["quality_detail"] = {"current": vc, "candidate": vn}
    out["ttft"] = (cur["ttft_s"], cand["ttft_s"])
    out["checks"] = checks
    if any(not ok for _, ok, _ in checks):
        status = FAIL
    elif missing:
        status = INSUFFICIENT
    else:
        status = PASS
    out["missing"] = missing
    out["status"] = status
    failed = [txt for _, ok, txt in checks if not ok]
    out["explanation"] = (
        f"Compared on {out['date_used']} (gap {gap} d), output length {length}. "
        + ("Failed: " + "; ".join(failed) + ". " if failed else "")
        + ("Missing evidence: " + "; ".join(missing) + ". " if missing else "")
        + ("WaterTrap: " + "; ".join(out["tradeoffs"]) + "." if out["tradeoffs"] else ""))
    return out


def rebound(e0: float, e1: float, n0: float, growth: list[float] | None = None) -> dict:
    """Break-even volume: N_max = N0 * e0 / e1. Above it the 'greener' switch emits more in total."""
    if e1 <= 0:
        raise ValueError("e1 must be > 0")
    growth = growth or [1, 1.25, 1.5, 2, 3, 4, 5]
    table = pd.DataFrame({"volume_factor": growth,
                          "baseline_total": [n0 * e0] * len(growth),
                          "new_total": [n0 * g * e1 for g in growth]})
    table["change_%"] = 100 * (table.new_total / table.baseline_total - 1)
    return {"break_even_volume": n0 * e0 / e1, "break_even_factor": e0 / e1, "table": table}


def rebound_all(metrics: pd.DataFrame, n0: float, growth: float) -> pd.DataFrame:
    """Energy, carbon AND water break-even from a GreenProof metrics table (same date, same length).
    Per-request impact vs total impact at `growth` x today's volume."""
    rows = []
    for _, m in metrics.iterrows():
        e0, e1 = float(m["current"]), float(m["candidate"])
        be = e0 / e1 if e1 > 0 else math.inf
        rows.append({"metric": m["metric"], "unit": m["unit"],
                     "per_request_now": e0, "per_request_after": e1,
                     "break_even_factor": be, "break_even_volume": n0 * be,
                     "total_now": n0 * e0, "total_after": n0 * growth * e1,
                     "total_change_%": 100 * (growth * e1 / e0 - 1),
                     "rebound": growth > be})
    return pd.DataFrame(rows)
