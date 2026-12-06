"""Employee side: necessity router (LOCAL -> CACHE -> LLM) and EcoReceipt.

Every receipt separates:
- what was executed (CACHE / LOCAL / LIVE call / SIMULATION, i.e. no call made)
- the basis of the footprint (dataset-matched, dataset simulation, not attributable,
  or not measured for local work)
"""
from __future__ import annotations

import hashlib
import re
import time
from dataclasses import asdict, dataclass, field

import pandas as pd

from .classifier import classify
from .data import LENGTH_TOKENS, METRICS, common_date, row
from .greenproof import task_quality
from .llm import call_live, live_available, live_match
from .local_tools import solve
from .policy import Policy

NO_ELIGIBLE, INSUFFICIENT = "NO ELIGIBLE CONFIGURATION", "INSUFFICIENT DATA"


@dataclass
class Receipt:
    prompt_chars: int
    route: str                       # LOCAL | CACHE | LLM | NO ELIGIBLE CONFIGURATION | INSUFFICIENT DATA
    execution: str                   # LOCAL | CACHE | LIVE | SIMULATION | NOT EXECUTED
    footprint_basis: str
    answer: str
    task: str
    difficulty: str
    length: str | None
    classifier: dict
    config: str | None = None
    date_used: str | None = None
    estimate: dict | None = None     # chosen config footprint (mean, std) per metric
    baseline: dict | None = None     # Baseline A: baseline config at baseline length (same date)
    baseline_b: dict | None = None   # Baseline B: baseline config at the chosen length (same date)
    avoided: dict | None = None      # Baseline A - estimate, per metric
    savings: dict | None = None      # vs A / vs B, split into length part and config part
    alignment: dict | None = None    # dates, lengths and configs actually compared
    llm_calls: int = 0               # actual API calls (classifier adds 0)
    candidates: list = field(default_factory=list)
    notes: list = field(default_factory=list)
    tip: str | None = None
    answered_by: str | None = None   # model that actually produced a LIVE answer
    proxy: bool = False              # True: footprint is the dataset estimate of a different model

    def to_dict(self):
        return asdict(self)


class Cache:
    """Answers keyed by a hash of (normalized prompt, policy version). Prompts are not stored."""

    def __init__(self):
        self._d = {}

    @staticmethod
    def key(prompt: str, policy: Policy) -> str:
        norm = re.sub(r"\s+", " ", prompt.strip().lower())
        return hashlib.sha256(f"{policy.version}|{norm}".encode()).hexdigest()

    def get(self, prompt, policy):
        hit = self._d.get(self.key(prompt, policy))
        if hit and time.time() - hit["t"] < policy.cache_ttl_hours * 3600:
            return hit
        return None

    def put(self, prompt, policy, answer, config, execution):
        if execution != "LIVE":      # never cache SIMULATION placeholders
            return
        self._d[self.key(prompt, policy)] = {"t": time.time(), "answer": answer,
                                             "config": config, "execution": execution}


def _fp(r) -> dict:
    return {m: {"mean": float(r[c]), "std": float(r[s]), "unit": u} for m, (c, s, u) in METRICS.items()}


def _avoided(base: dict | None, est: dict | None) -> dict | None:
    if base is None:
        return None
    out = {}
    for m, b in base.items():
        e = est[m]["mean"] if est else 0.0
        out[m] = {"abs": b["mean"] - e, "pct": 100 * (b["mean"] - e) / b["mean"], "unit": b["unit"]}
    return out


def _ref_date(df, policy):
    return None if policy.reference_date == "latest" else policy.reference_date


def baseline_footprint(df, policy) -> tuple[dict | None, str | None]:
    d, _ = common_date(df, [policy.baseline_config], policy.baseline_length,
                       _ref_date(df, policy), policy.max_gap_days)
    if d is None:
        return None, None
    return _fp(row(df, policy.baseline_config, policy.baseline_length, d)), d.date().isoformat()


def select_config(df, policy: Policy, task: str, difficulty: str, length: str) -> dict:
    """Eligible = allowed AND same-date data AND known task quality >= floor AND latency SLA
    (AND live-executable if live_mode). Choose the lowest objective; tie -> higher quality."""
    d, gap = common_date(df, [policy.baseline_config], length, _ref_date(df, policy), policy.max_gap_days)
    if d is None:
        return {"config": None, "date": None, "candidates": [], "status": "insufficient",
                "why": f"no baseline data for length '{length}' within {policy.max_gap_days} days"}
    base = row(df, policy.baseline_config, length, d)
    qb, _ = task_quality(base, task)
    if qb is None:
        return {"config": None, "date": d, "candidates": [], "status": "insufficient",
                "why": f"baseline quality unknown for task '{task}'"}
    floor = qb - policy.quality_gap_by_difficulty[difficulty]
    col = METRICS[policy.objective][0]
    cands = []
    for cfg in policy.allowed_configs:
        r = row(df, cfg, length, d)
        rec = {"config": cfg, "eligible": False}
        if r is None:
            rec["reason"] = "no same-date data"
        else:
            q, _ = task_quality(r, task)
            rec.update(quality=q, ttft_s=float(r["ttft_s"]), objective=float(r[col]))
            if q is None:
                rec["reason"] = "task quality unknown"
            elif q < floor:
                rec["reason"] = f"quality {q:.1f} < floor {floor:.1f}"
            elif pd.isna(r["ttft_s"]):
                rec["reason"] = "latency unknown"
            elif r["ttft_s"] > policy.max_ttft_s:
                rec["reason"] = f"latency {r['ttft_s']:.0f}s > SLA"
            elif policy.live_mode and live_match(df, cfg) is None:
                rec["reason"] = "no defensible live endpoint"
            else:
                rec.update(eligible=True, reason="eligible")
        cands.append(rec)
    ok = [c for c in cands if c["eligible"]]
    if not ok:
        return {"config": None, "date": d, "candidates": cands, "status": "none",
                "why": "no approved configuration passes the quality floor, latency SLA and data checks"}
    best = min(ok, key=lambda c: (c["objective"], -c["quality"]))
    return {"config": best["config"], "date": d, "gap": gap, "candidates": cands, "floor": floor,
            "baseline_quality": qb, "why": f"lowest {policy.objective} among {len(ok)} eligible"}


def _savings(est: dict, base_a: dict, base_b: dict) -> dict:
    """Split the saving vs Baseline A into a length part (A - B) and a config part (B - EcoMind)."""
    out = {}
    for m in est:
        e, a, b = est[m]["mean"], base_a[m]["mean"], base_b[m]["mean"]
        out[m] = {"unit": est[m]["unit"], "vs_A": a - e, "vs_A_pct": 100 * (a - e) / a,
                  "vs_B": b - e, "vs_B_pct": 100 * (b - e) / b,
                  "length_part": a - b, "config_part": b - e}
    return out


def route_request(prompt: str, policy: Policy, df: pd.DataFrame, cache: Cache) -> Receipt:
    """LOCAL -> CACHE (real LIVE answers only) -> LLM (approved + eligible configs only)."""
    cls = classify(prompt)
    common = dict(prompt_chars=len(prompt), task=cls["task"], difficulty=cls["difficulty"],
                  length=cls["length"], classifier=cls)
    local_note = "Local / cache processing energy is not covered by the dataset (small, not zero)."

    def _no_inference(route, answer, config=None, notes=()):
        base_fp, base_date = baseline_footprint(df, policy)
        align = {"baseline_config": policy.baseline_config, "date_A": base_date,
                 "length_A": policy.baseline_length, "chosen_config": None, "aligned": base_date is not None,
                 "note": "No LLM inference: only Baseline A applies (no chosen length -> no Baseline B)."}
        return Receipt(route=route, execution=route, footprint_basis="LLM inference avoided; " + local_note,
                       answer=answer, config=config, baseline=base_fp, date_used=base_date,
                       avoided=_avoided(base_fp, None), alignment=align, notes=list(notes), **common)

    # 1. LOCAL: deterministic work never needs a model
    if cls["deterministic"]:
        ans = solve(cls["task"], prompt)
        if ans is not None:
            return _no_inference("LOCAL", ans)
        cls.update(task="general", deterministic=False, difficulty="low", length="Short")
        common.update(task="general", difficulty="low", length="Short")

    # 2. CACHE: only answers that came from a real LIVE call are ever stored
    hit = cache.get(prompt, policy)
    if hit:
        return _no_inference("CACHE", hit["answer"], hit["config"],
                             [f"Cached answer from a LIVE call to {hit['config']} (same policy version)."])

    # 3. LLM: approved configs only, never a fallback to an unapproved / ineligible config
    sel = select_config(df, policy, cls["task"], cls["difficulty"], cls["length"])
    if sel["config"] is None:
        route = INSUFFICIENT if sel.get("status") == "insufficient" else NO_ELIGIBLE
        return Receipt(route=route, execution="NOT EXECUTED",
                       footprint_basis="No LLM call made: no approved configuration satisfies the policy.",
                       answer=f"[Not executed - {route}: {sel['why']}. Ask the AI Manager to review the policy.]",
                       candidates=sel["candidates"], notes=[f"{route}: {sel['why']}."], **common)

    cfg, d, length = sel["config"], sel["date"], cls["length"]
    est = _fp(row(df, cfg, length, d))
    base_b = _fp(row(df, policy.baseline_config, length, d))       # same date by construction
    r_a = row(df, policy.baseline_config, policy.baseline_length, d)
    d_a = d
    if r_a is None:                                                  # fallback, date displayed
        d_a, _ = common_date(df, [policy.baseline_config], policy.baseline_length, d, policy.max_gap_days)
        r_a = row(df, policy.baseline_config, policy.baseline_length, d_a) if d_a is not None else None
    base_a = _fp(r_a) if r_a is not None else None
    align = {"baseline_config": policy.baseline_config, "chosen_config": cfg,
             "date_estimate": d.date().isoformat(), "date_B": d.date().isoformat(),
             "date_A": d_a.date().isoformat() if d_a is not None else None,
             "length_chosen": length, "length_B": length, "length_A": policy.baseline_length,
             "aligned": d_a is not None and d_a == d}
    notes = [f"Why {cfg}: {sel['why']} (task {cls['task']}, quality floor {sel['floor']:.1f} = baseline "
             f"{sel['baseline_quality']:.1f} − {policy.quality_gap_by_difficulty[cls['difficulty']]:g} for "
             f"{cls['difficulty']} difficulty; latency SLA {policy.max_ttft_s:g}s)."]
    if not align["aligned"]:
        notes.append(f"Baseline A is not on the estimate date ({align['date_A']} vs {align['date_estimate']}); "
                     "the length part of the saving mixes two snapshots.")

    endpoint = live_match(df, cfg)
    if policy.live_mode and endpoint and live_available(endpoint["provider"]):
        try:
            res = call_live(endpoint, prompt, LENGTH_TOKENS[length])
        except Exception as e:                       # never print the key: only the error type
            res = None
            answer, execution, calls = (f"[LIVE call to {endpoint['model']} failed ({type(e).__name__}). "
                                        "No answer, no footprint claimed.]"), "LIVE ERROR", 1
            basis = "LIVE call failed: no footprint attributed."
        if res is not None:
            answer, execution, calls = res["text"], "LIVE", 1
            if endpoint.get("proxy"):
                basis = (f"PROXY estimate: dataset footprint of {cfg} ({endpoint['dataset_api_id']}, {length} bucket). "
                         f"The answer came from {endpoint['model']}, which is not in the dataset: this footprint is "
                         "NOT attributable to the model that answered. Inferred, not measured.")
                notes.append(f"{endpoint['dataset_api_id']} is no longer served to new API keys; "
                             f"{endpoint['model']} answered instead (declared proxy).")
            else:
                basis = (f"Dataset estimate for matched config ({endpoint['model']}, "
                         f"effort={endpoint['reasoning_effort'] or 'n/a'}, {length} bucket). Inferred, not measured.")
            notes.append(f"Actual completion tokens: {res['completion_tokens']} "
                         f"(estimate assumes {LENGTH_TOKENS[length]}).")
            cache.put(prompt, policy, answer, cfg, execution)
    else:
        answer = f"[SIMULATION - no API call made] Would run {cfg} for a {length} {cls['task']} answer."
        execution, calls = "SIMULATION", 0
        basis = "Dataset simulation (no live call). Not cached."

    tip = None
    if length in ("Long", "Extra Long") and cls["task"] in ("writing", "general"):
        tip = "Asking for a shorter answer ('brief', 'one paragraph') lets EcoMind pick a smaller output budget."
    elif cls["difficulty"] == "high":
        tip = "If you only need a quick answer, say so: lower difficulty allows a lighter reasoning effort."
    live_ok = execution == "LIVE"
    return Receipt(route="LLM", execution=execution, footprint_basis=basis, answer=answer, config=cfg,
                   answered_by=endpoint["model"] if live_ok else None,
                   proxy=bool(live_ok and endpoint.get("proxy")),
                   date_used=d.date().isoformat(), estimate=est, baseline=base_a, baseline_b=base_b,
                   avoided=_avoided(base_a, est) if base_a else None,
                   savings=_savings(est, base_a, base_b) if base_a else None, alignment=align,
                   llm_calls=calls, candidates=sel["candidates"], notes=notes, tip=tip, **common)
