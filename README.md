# EcoMind Enterprise

**EcoMind Enterprise helps companies choose sustainable AI configurations and ensures employees use only the AI resources their tasks actually require — with measurable, explainable environmental impact.**

MindShift 3.0 (GDSC ENET'Com) · built on `master_environmental_dataset.csv`.

## Run

```bash
pip install -r requirements.txt
# put the organisers' CSV in data/raw/master_environmental_dataset.csv
python -m src.ecomind.data          # -> data/processed/profiles.parquet (committed, so this step is optional)
streamlit run app/streamlit_app.py
pytest -q                            # 16 tests
python eval/run_eval.py              # -> eval/results.md
```

LIVE mode (optional): `export OPENAI_API_KEY=...`, then tick *Live mode* in the Manager policy.
Without a key everything runs in **SIMULATION** mode and no API call is made.

## Architecture

```
            ┌──────────── Manager (Streamlit) ────────────┐
            │ GreenProof · WaterTrap · ReboundGuard · Usage│
            └───────────────┬──────────────────────────────┘
                            │ writes
                    data/policy.json  (ONE shared policy, versioned)
                            │ reads
┌──── Employee (Streamlit) ─┴─────────────────────────────────────────────┐
│ prompt → classify (local rules, 0 LLM calls) → CACHE? → LOCAL? → LLM    │
│          select_config(policy, task, difficulty, length) on same date   │
│          execute: LIVE (defensible match) | SIMULATION (no call)        │
│          → EcoReceipt (route, config, footprint basis, vs baseline)     │
└─────────────────────────────────────────────────────────────────────────┘
        both use: data/processed/profiles.parquet  (date × config × length)
```

| File | Key functions |
|---|---|
| `src/ecomind/data.py` | `prepare()`, `load_profiles()`, `row()`, `common_date(cfgs, length, target, max_gap_days=7)` |
| `src/ecomind/policy.py` | `Policy`, `TASK_BENCHMARKS`, `load_policy()`, `save_policy()` |
| `src/ecomind/greenproof.py` | `evaluate_switch()`, `task_quality()`, `watertrap()`, `rebound()` |
| `src/ecomind/classifier.py` | `classify(text)` → task, difficulty, length bucket, deterministic |
| `src/ecomind/local_tools.py` | `solve()` (safe AST arithmetic, unit conversion) |
| `src/ecomind/llm.py` | `live_match()`, `live_available()`, `call_live()` |
| `src/ecomind/router.py` | `route_request()`, `select_config()`, `Cache`, `Receipt` |

## Decision rules

**Config** = a dataset `Model` name. It already encodes reasoning effort (`GPT-5 (low)`) and deployment (`Llama 3.1 70B Latency Optimized`).

**Same-date rule.** Every comparison uses one snapshot date where all compared configs have the requested output length. Fallback: the nearest such date within 7 days, displayed. Otherwise the result is INSUFFICIENT DATA. The output length is never substituted. (Needed because the Intelligence Index was rescaled in Jan 2026, and host CIF/WUE values change over time.)

**GreenProof.**
- FAIL if any explicit constraint is violated: task-quality drop > `max_quality_drop`, time to first token > SLA, the objective metric not reduced, or a trade-off when `block_on_tradeoff` is on.
- INSUFFICIENT DATA if there is no common date or a task benchmark is missing (missing = unknown, never 0).
- PASS otherwise.

Task quality is the mean of the task's benchmarks (coding = LiveCodeBench + SciCode, agentic = τ²-Bench + Terminal-Bench, …).

**WaterTrap.** Flags any of energy / carbon / water that rises while another falls.

**ReboundGuard.** Break-even volume `N_max = N0 · e0 / e1`. Above it, total impact exceeds today's.

**Router.**
1. CACHE: hash of normalised prompt + policy version; prompts are not stored.
2. LOCAL: deterministic tasks.
3. LLM: among the allowed configs with same-date data, keep those with task quality ≥ baseline − gap[difficulty] and time to first token ≤ SLA (and a live endpoint, in live mode). Choose the lowest objective; on a tie, the higher quality. No eligible config → ESCALATE to the baseline config.

**LIVE vs SIMULATION.** A footprint is attributed to a live call only if the endpoint is the *same dated API ID* as in the CSV (e.g. `gpt-5-2025-08-07`) *with the same reasoning effort*. Everything else is SIMULATION (no call made) or "not attributable". All footprints are dataset estimates (inferred, not measured). Local and cache energy is not covered by the dataset and is never shown as zero impact.

## Data cleaning (verified on the CSV)
- Benchmarks are text: `"--"` means unknown, `"76%"` → 76, Unicode `−` handled; tokens/s contain `,` thousands separators.
- 519 duplicate (date, model, length) keys (DeepSeek) → averaged. 5 rows without footprint → dropped.
- Projection / equivalent columns are not used: "100 Billion" is 10× the 1-billion value instead of 100× before 2026-10-20. Scale-ups are recomputed from per-query values.
- Extra Long exists only Apr–Jul 2026, and Short is missing May–Sep 2026 → Long is the safest default for comparisons.

## Evaluation (`eval/run_eval.py`, simulation mode, policy v1)
30 prompts (`eval/prompts.csv`, written by the team, synthetic). Baseline A = always GPT-5 (high), Long. Baseline B = always GPT-5 (high) at the length EcoMind chose.

| | EcoMind | Baseline A | Baseline B |
|---|---|---|---|
| LLM calls | 22 | 30 | 30 |
| Energy (Wh) | 87.3 | 639.3 (−86.3%) | 621.7 (−86.0%) |

Quality proxy (chosen config vs baseline on the task benchmarks): mean −14.3 pts, worst −27 pts, within the gaps the policy allows (30 / 15 / 5 by difficulty). Route and task labels were written by the same team that wrote the rules, so routing accuracy on this set is optimistic. Per-prompt task success needs LIVE answers and a rubric.

## Data disclosure
No external dataset. `eval/prompts.csv` is synthetic and written by the team. Benchmarks and footprints come only from the organisers' CSV.

## Limitations
- Benchmark scores do not guarantee quality on an individual prompt.
- Footprints are modelled by the dataset, not measured.
- The rule-based classifier is simple by design (0 LLM calls).
- The cache uses exact matches after normalisation (no semantic matching).
