"""Reproducible evaluation: EcoMind vs two baselines on eval/prompts.csv (SIMULATION mode).

Baseline A (naive):        every prompt -> baseline config, baseline length (Long), no cache/local.
Baseline B (length-aware): every prompt -> baseline config, at the length EcoMind picked
                           (isolates the routing + configuration levers from the length lever).
All footprints: same snapshot date, dataset estimates (inferred, not measured).
Quality: benchmark-level proxy of the chosen config vs baseline on the task benchmarks
(NOT per-prompt task success, which needs LIVE answers + a rubric).
Run:  python eval/run_eval.py
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.data import METRICS, common_date, load_profiles, row  # noqa: E402
from ecomind.greenproof import task_quality  # noqa: E402
from ecomind.policy import load_policy  # noqa: E402
from ecomind.router import Cache, route_request  # noqa: E402


def main():
    df, policy = load_profiles(), load_policy()
    prompts = pd.read_csv(ROOT / "eval" / "prompts.csv")
    cache, rows = Cache(), []
    for _, p in prompts.iterrows():
        r = route_request(p.prompt, policy, df, cache)
        length_b = r.length or "Short"
        d, _ = common_date(df, [policy.baseline_config], length_b, r.date_used, policy.max_gap_days)
        base_b = row(df, policy.baseline_config, length_b, d) if d is not None else None
        q_gap = None
        if r.route in ("LLM", "ESCALATE") and r.estimate and base_b is not None:
            qc, _ = task_quality(row(df, r.config, r.length, d), r.task)
            qb, _ = task_quality(base_b, r.task)
            q_gap = None if qc is None or qb is None else qc - qb
        rec = {"id": p.id, "expected_route": p.expected_route, "route": r.route,
               "expected_task": p.expected_task, "task": r.task, "config": r.config, "length": r.length,
               "llm_calls_ecomind": int(r.route in ("LLM", "ESCALATE")), "quality_gap_pts": q_gap,
               "has_estimate": r.route in ("LOCAL", "CACHE") or r.estimate is not None}
        for m, (c, _, _) in METRICS.items():
            rec[f"{m}_ecomind"] = r.estimate[m]["mean"] if r.estimate else 0.0
            rec[f"{m}_A"] = r.baseline[m]["mean"] if r.baseline else None
            rec[f"{m}_B"] = float(base_b[c]) if base_b is not None else None
        rows.append(rec)
    R = pd.DataFrame(rows)
    ok = R[R.has_estimate & R.energy_A.notna() & R.energy_B.notna()]
    lines = ["# EcoMind evaluation (simulation mode, dataset estimates)", "",
             f"Policy v{policy.version}: baseline `{policy.baseline_config}` ({policy.baseline_length}), "
             f"objective `{policy.objective}`, SLA {policy.max_ttft_s:g}s", "",
             f"- Prompts: {len(R)} (with a defensible estimate: {len(ok)})",
             f"- Route accuracy vs labels: {(R.route == R.expected_route).mean():.0%}",
             f"- Task accuracy vs labels: {(R.task == R.expected_task).mean():.0%}",
             f"- LLM calls: EcoMind {R.llm_calls_ecomind.sum()} vs baselines {len(R)} "
             f"({len(R) - R.llm_calls_ecomind.sum()} avoided by LOCAL/CACHE)", "",
             "| metric | EcoMind | Baseline A | saving vs A | Baseline B | saving vs B |", "|---|---|---|---|---|---|"]
    for m, (_, _, u) in METRICS.items():
        e, a, b = ok[f"{m}_ecomind"].sum(), ok[f"{m}_A"].sum(), ok[f"{m}_B"].sum()
        lines.append(f"| {m} ({u}) | {e:.1f} | {a:.1f} | {100 * (a - e) / a:.1f}% | {b:.1f} | {100 * (b - e) / b:.1f}% |")
    qg = R.quality_gap_pts.dropna()
    lines += ["", f"Quality proxy on LLM-routed prompts (task benchmarks, chosen config − baseline): "
                  f"mean {qg.mean():+.1f} pts, worst {qg.min():+.1f} pts (n={len(qg)}).",
              "", "Per-prompt task success is not measured here (needs LIVE answers + rubric).", "",
              R[["id", "expected_route", "route", "task", "config", "length", "energy_ecomind", "energy_A",
                 "quality_gap_pts"]].round(2).to_markdown(index=False)]
    out = ROOT / "eval" / "results.md"
    out.write_text("\n".join(lines))
    print("\n".join(lines[:16]))
    print(f"\nFull table -> {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
