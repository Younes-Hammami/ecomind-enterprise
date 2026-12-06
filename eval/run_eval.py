"""Reproducible evaluation: EcoMind vs two baselines on a prompt CSV.

Baseline A: every prompt -> baseline config at the baseline length (Long), no LOCAL / CACHE.
Baseline B: every LLM-routed prompt -> baseline config at the length EcoMind chose
            (isolates the configuration lever from the length lever: A - B = length part,
            B - EcoMind = config part). Not defined for LOCAL / CACHE (no length chosen).
All footprints: same snapshot date, dataset estimates (inferred, not measured).
Prompts that EcoMind did NOT serve (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA) are
excluded from the savings totals: nothing was served, so no saving is claimed.
Task success: exact match for LOCAL (only if the CSV has an `expected_answer` column);
for LLM only with LIVE answers, otherwise "not measured".
Quality gap: benchmark proxy (chosen config - baseline on the task benchmarks, same date/length).

Run:  python eval/run_eval.py [eval/prompts.csv] [output.md]
"""
import sys
from dataclasses import replace
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ecomind.data import METRICS, load_profiles, row  # noqa: E402
from ecomind.greenproof import task_quality  # noqa: E402
from ecomind.policy import load_policy  # noqa: E402
from ecomind.router import Cache, route_request  # noqa: E402

NOT_SERVED = ("NO ELIGIBLE CONFIGURATION", "INSUFFICIENT DATA")


def evaluate(csv: Path, out: Path):
    # Evaluations are always SIMULATION: no API call, no cost, reproducible.
    df, policy = load_profiles(), replace(load_policy(), live_mode=False)
    prompts = pd.read_csv(csv, keep_default_na=False)
    has_ref = "expected_answer" in prompts.columns
    cache, rows = Cache(), []
    for _, p in prompts.iterrows():
        r = route_request(p.prompt, policy, df, cache)
        q_gap = None
        if r.route == "LLM":
            d = pd.Timestamp(r.date_used)
            qc, _ = task_quality(row(df, r.config, r.length, d), r.task)
            qb, _ = task_quality(row(df, policy.baseline_config, r.length, d), r.task)
            q_gap = None if qc is None or qb is None else qc - qb
        exact = None
        if r.route == "LOCAL" and has_ref and str(p.expected_answer).strip():
            exact = r.answer.strip() == str(p.expected_answer).strip()
        rec = {"id": p.id, "expected_route": p.expected_route, "route": r.route, "execution": r.execution,
               "expected_task": p.expected_task, "task": r.task, "config": r.config, "length": r.length,
               "llm_calls_actual": r.llm_calls, "llm_call_simulated": int(r.route == "LLM"),
               "local_exact": exact, "quality_gap_pts": q_gap,
               "aligned": (r.alignment or {}).get("aligned")}
        for m, (c, _, _) in METRICS.items():
            rec[f"{m}_ecomind"] = r.estimate[m]["mean"] if r.estimate else 0.0
            rec[f"{m}_A"] = r.baseline[m]["mean"] if r.baseline else None
            rec[f"{m}_B"] = r.baseline_b[m]["mean"] if r.baseline_b else None
        rows.append(rec)
    R = pd.DataFrame(rows)
    n = len(R)
    served = R[~R.route.isin(NOT_SERVED) & R.energy_A.notna()]
    llm = R[(R.route == "LLM") & R.energy_B.notna()]
    n_local, n_cache = int((R.route == "LOCAL").sum()), int((R.route == "CACHE").sum())
    n_ns, sim_calls, live_calls = int(R.route.isin(NOT_SERVED).sum()), int(R.llm_call_simulated.sum()), \
        int(R.llm_calls_actual.sum())
    n_live = int((R.execution == "LIVE").sum())
    loc = R[R.local_exact.notna()]
    loc_txt = (f"{int(loc.local_exact.sum())}/{len(loc)} exact" if len(loc)
               else "not measured (no `expected_answer` column)" if not has_ref else "not measured")
    route_err = R[R.route != R.expected_route][["id", "expected_route", "route"]]

    lines = [f"# EcoMind evaluation — `{csv.relative_to(ROOT).as_posix()}`", "",
             f"**Mode: {'LIVE' if n_live else 'SIMULATION'}** — {'all' if not n_live else 'non-LIVE'} footprints "
             "below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.", "",
             f"Policy v{policy.version}: baseline `{policy.baseline_config}` ({policy.baseline_length}), "
             f"objective `{policy.objective}`, latency SLA {policy.max_ttft_s:g}s", "",
             f"- Prompts: {n}",
             f"- Route accuracy vs labels: {(R.route == R.expected_route).mean():.0%} "
             f"({int((R.route == R.expected_route).sum())}/{n})",
             f"- Task accuracy vs labels: {(R.task == R.expected_task).mean():.0%} "
             f"({int((R.task == R.expected_task).sum())}/{n})",
             f"- Task success LOCAL: {loc_txt}",
             f"- Task success LLM: {'see LIVE answers' if n_live else 'not measured (SIMULATION, no LIVE answers)'}",
             f"- LLM calls actually made: {live_calls}",
             f"- LLM calls EcoMind would make (simulated): {sim_calls} vs {n} for Baselines A/B "
             f"→ {n - sim_calls - n_ns} avoided ({n_local} LOCAL, {n_cache} CACHE)",
             f"- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): {n_ns} — excluded from savings",
             f"- Cache hits: {n_cache} · Local executions: {n_local}",
             f"- Chosen configs: " + (", ".join(f"{k} ×{v}" for k, v in R.config.value_counts().items()) or "none"),
             f"- Baseline alignment (A, B, chosen on the same date): "
             f"{int(R.aligned.fillna(False).astype(bool).sum())}/{int(R.aligned.notna().sum())} receipts aligned", ""]
    if len(route_err):
        lines += ["Route mismatches vs labels: " + "; ".join(
            f"#{x.id} expected {x.expected_route}, got {x.route}" for x in route_err.itertuples()), ""]
    lines += [f"**All served prompts (n={len(served)})** — EcoMind vs Baseline A "
              "(LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):", "",
              "| metric | EcoMind | Baseline A | saving vs A |", "|---|---|---|---|"]
    for m, (_, _, u) in METRICS.items():
        e, a = served[f"{m}_ecomind"].sum(), served[f"{m}_A"].sum()
        lines.append(f"| {m} ({u}) | {e:.2f} | {a:.2f} | {100 * (a - e) / a:.1f}% |")
    lines += ["", f"**LLM-routed prompts only (n={len(llm)})** — length lever (A − B) vs config lever (B − EcoMind):",
              "", "| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |",
              "|---|---|---|---|---|---|---|---|"]
    for m, (_, _, u) in METRICS.items():
        e, a, b = llm[f"{m}_ecomind"].sum(), llm[f"{m}_A"].sum(), llm[f"{m}_B"].sum()
        lines.append(f"| {m} ({u}) | {e:.2f} | {a:.2f} | {b:.2f} | {100 * (a - e) / a:.1f}% | "
                     f"{100 * (b - e) / b:.1f}% | {a - b:+.2f} | {b - e:+.2f} |")
    qg = R.quality_gap_pts.dropna()
    lines += ["", "Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, "
                  "same date and length): " + (f"mean {qg.mean():+.1f} pts, worst {qg.min():+.1f} pts (n={len(qg)})."
                                               if len(qg) else "n=0."),
              "This is a benchmark proxy, not per-prompt answer quality.", "",
              R[["id", "expected_route", "route", "execution", "task", "config", "length", "local_exact",
                 "energy_ecomind", "energy_A", "energy_B", "quality_gap_pts"]].round(2).to_markdown(index=False)]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[:lines.index("| metric | EcoMind | Baseline A | saving vs A |") + 4]))
    print(f"\nFull report -> {out.relative_to(ROOT).as_posix()}")


if __name__ == "__main__":
    csv = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "eval" / "prompts.csv"
    default = ROOT / "eval" / ("results.md" if csv.name == "prompts.csv" else f"results_{csv.stem}.md")
    evaluate(csv, Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else default)
