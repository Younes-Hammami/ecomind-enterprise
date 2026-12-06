# EcoMind Enterprise

**The right AI, only when needed.**

EcoMind Enterprise helps a company choose sustainable AI configurations (Manager) and makes sure employees use only the AI their task actually requires (Employee). Every decision comes with an explainable environmental receipt.

MindShift 3.0 · built on the organisers' `master_environmental_dataset.csv`.

## Problem
Companies send almost every request to one large default model at full reasoning effort and full output length. That includes requests a calculator could answer and requests a much smaller configuration handles within an acceptable quality gap. Each request has an energy, carbon and water cost. "Greener" claims are also often wrong:
- a smaller model can use more energy;
- a switch can cut carbon while raising water;
- a cheaper per-request option can still raise the total if usage grows.

## Users and value
| Role | Needs | EcoMind gives |
|---|---|---|
| **AI Manager** (IT / sustainability lead) | Decide which AI configurations the company may use, with evidence | GreenProof verdicts (PASS / FAIL / INSUFFICIENT DATA) with reasons, WaterTrap trade-off alerts, ReboundGuard break-even, and one editable, persistent policy |
| **Employee** | Get the job done without thinking about models | A simple assistant: type a request, get the answer and one line on how it was served. Routing LOCAL → CACHE → LLM within the policy happens behind the scenes; the full EcoReceipt is one click away |

Each role has its own account (see *Accounts* below).

## Features
**Manager**
- **GreenProof**: compares the current and candidate config for a task and output length. Returns PASS / FAIL / INSUFFICIENT DATA with reasons, a comparison table (energy, carbon, water, mean ± std) and % differences.
- **WaterTrap**: flags any of energy / carbon / water that rises while another falls, with the numbers.
- **ReboundGuard**: `N_max = N_current × E_current / E_candidate` for energy, carbon *and* water. Compares per-request impact with total impact at a chosen usage growth.
- **Company policy** (`data/policy.json`, versioned): approved configs, baseline config and length, quality tolerances, max latency, environmental priority (energy / carbon / water), and whether WaterTrap blocks a switch.
- **Usage**: log of employee requests and LLM calls avoided (`data/usage_log.jsonl`, gitignored; no prompt text is stored).

**Employee**
- **Classification**: local rules, **0 LLM calls**. Outputs task, difficulty and output-length bucket.
- **Routing**: LOCAL (deterministic: arithmetic, unit conversion) → CACHE (real LIVE answers only) → LLM.
  - The LLM step uses **approved configs only**, filtered by the task-benchmark quality floor and the latency SLA, and picks the lowest impact under the chosen priority.
  - If no approved config qualifies, the result is **NO ELIGIBLE CONFIGURATION** (or INSUFFICIENT DATA). It never falls back to an unapproved config.
- **Simple view**: the answer, plus one line such as "Answered instantly, without any AI" or "Grok 3 mini · about 98% less energy than the company default". SIMULATION is always labelled.
- **EcoReceipt** (under *Details*, collapsed by default): classification, route, config and why, LLM calls used/avoided, energy / carbon / water vs **Baseline A and B**, snapshot date and alignment, uncertainty (± std), LIVE / SIMULATION, and an efficiency tip.

## Architecture
```
            ┌──────────── Manager (Streamlit) ─────────────┐
            │ GreenProof · WaterTrap · ReboundGuard · Usage │
            └───────────────┬───────────────────────────────┘
                            │ writes
                    data/policy.json  (ONE shared policy, versioned)
                            │ reads
┌──── Employee (Streamlit) ─┴──────────────────────────────────────────────┐
│ prompt → classify (local rules, 0 LLM calls) → LOCAL? → CACHE? → LLM     │
│          select_config(policy, task, difficulty, length) on same date    │
│          none eligible → NO ELIGIBLE CONFIGURATION (no call, no fallback)│
│          execute: LIVE (xAI Grok, same API ID + effort) | SIMULATION     │
│          → EcoReceipt (route, config, why, Baseline A / B, alignment)    │
└──────────────────────────────────────────────────────────────────────────┘
        both use: data/processed/profiles.parquet  (date × config × length)
```

| File | Key functions |
|---|---|
| `src/ecomind/data.py` | `prepare()`, `load_profiles()`, `row()`, `common_date(cfgs, length, target, max_gap_days=7)` |
| `src/ecomind/policy.py` | `Policy`, `TASK_BENCHMARKS`, `load_policy()`, `save_policy()` |
| `src/ecomind/greenproof.py` | `evaluate_switch()`, `task_quality()`, `watertrap()`, `rebound()`, `rebound_all()` |
| `src/ecomind/classifier.py` | `classify(text)` → task, difficulty, length bucket, deterministic |
| `src/ecomind/local_tools.py` | `solve()` (safe AST arithmetic, unit conversion) |
| `src/ecomind/llm.py` | `live_match()`, `live_available()`, `call_live()` (xAI Grok, OpenAI-compatible API), `load_dotenv()` |
| `src/ecomind/auth.py` | `login()`, `demo_accounts()` (two accounts) |
| `src/ecomind/router.py` | `route_request()`, `select_config()`, `Cache`, `Receipt` |
| `app/streamlit_app.py` | login + the two-role UI |
| `eval/run_eval.py` | reproducible evaluation → `eval/results*.md` |

## Dataset usage
Only the organisers' CSV is used for benchmarks and footprints (see [DATA_DISCLOSURE.md](DATA_DISCLOSURE.md)). It is **not** committed: put it at `data/raw/master_environmental_dataset.csv`. `data.py` turns it into `data/processed/profiles.parquet`, one row per date × config × output length. The parquet is committed so the app and tests run without the CSV.

Cleaning (verified on the CSV):
- Benchmarks are text: `"--"` means unknown (never 0), `"76%"` → 76, Unicode `−` → `-`. Tokens/s contain `,` thousands separators (`"1,079"`).
- 519 duplicate (date, model, length) keys (DeepSeek, measured twice) are averaged. 5 rows without a footprint are dropped.
- Projection / "equivalent" columns are **not** used: the "100 Billion" columns are 10× (not 100×) the 1-billion value before 2026-10-20. Scale-ups are recomputed from per-query values.
- Extra Long exists only Apr–Jul 2026, and Short is missing May–Sep 2026. The length is never substituted.

A **config** is a dataset `Model` name. It already encodes reasoning effort (`GPT-5 (low)`) and deployment variant (`Llama 3.1 70B Latency Optimized`), and these are separate configs.

## Setup and run (Windows PowerShell)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1          # if blocked: Set-ExecutionPolicy -Scope Process Bypass
pip install -r requirements.txt
# optional: rebuild the parquet from the organisers' CSV placed in data\raw\
python -m src.ecomind.data
streamlit run app/streamlit_app.py
pytest -q
python eval/run_eval.py eval/prompts.csv               # -> eval/results.md
python eval/run_eval.py eval/independent_prompts.csv   # -> eval/results_independent_prompts.md
```

## Accounts
| Username | Role | Password |
|---|---|---|
| `manager` | AI Manager (GreenProof, ReboundGuard, Company policy, Usage) | `ECOMIND_MANAGER_PASSWORD` in `.env` |
| `employee` | Employee (AI Assistant) | `ECOMIND_EMPLOYEE_PASSWORD` in `.env` |

If a password is not set, the prototype demo password applies (`manager-demo` / `employee-demo`) and the login page says so. Set both in `.env` before showing the app to anyone else. This is a prototype login (two fixed accounts, no user database).

## LIVE vs SIMULATION
- **Models: xAI Grok.** The default policy approves the four Grok configs that have rows on the dataset's latest snapshot: Grok 3 mini Reasoning (high), Grok 3 mini Reasoning (high) Fast, Grok 3 Fast, Grok 4. The baseline stays GPT-5 (high) at Long, i.e. "what the company does today".
- **SIMULATION** (when no key is set, and the mode of every result in this repo): no API call is made. The Employee sees a labelled "SIMULATION" notice, and the footprint is the dataset estimate for the chosen config. Placeholders are **never cached**. `eval/run_eval.py` always runs in SIMULATION.
- **LIVE**: copy `.env.example` to `.env` and set `XAI_API_KEY` (from console.x.ai; the xAI API is pay-per-use). *Live mode* is on by default in the Manager policy. A dataset footprint is attributed to a live call **only** when the called API ID is the one in the CSV row **with the same reasoning effort**: `grok-3-mini-beta` and `grok-3-mini-fast-beta` (effort high), `grok-3-fast-beta` and `grok-4-0709` (no effort parameter). The ID is never swapped for a newer model; if xAI no longer serves it, the call fails, the Employee sees "the AI service did not answer", and no footprint is claimed. The GPT-5 IDs (`gpt-5-2025-08-07`, `-mini-`, `-nano-`) still work with `OPENAI_API_KEY` if the Manager approves them. Each live call counts as 1 LLM call, and only LIVE answers can be served from CACHE.
- **No LIVE Grok call has been made yet**: the Grok endpoints are implemented and unit-tested with the API stubbed, not against the real API.
- All footprints are dataset estimates: **inferred, not measured**.

## Decision rules and calculations
- **Same-date rule.** Every comparison uses one snapshot date where all compared configs have the requested output length. The fallback is the nearest such date within **7 days**, and the date used is displayed. Otherwise the result is INSUFFICIENT DATA. The output length is never substituted. (The Intelligence Index was rescaled in Jan–Feb 2026, and host CIF/WUE values change over time.)
- **Task quality** = mean of the task's benchmarks (coding = LiveCodeBench + SciCode, reasoning = GPQA + HLE, writing = IFBench, agentic = τ²-Bench + Terminal-Bench, math = AIME 2025, long context = AA-LCR, general = Intelligence Index). A missing benchmark makes quality **unknown**, never 0.
- **GreenProof.**
  - FAIL if a constraint is violated: quality drop > `max_quality_drop`, time to first token > SLA, the priority metric not reduced, or a WaterTrap trade-off when blocking is on.
  - INSUFFICIENT DATA if evidence is missing.
  - PASS otherwise.
  - The receipt says when a difference is smaller than the modelled dispersion.
- **ReboundGuard.** `N_max = N_current × E_current / E_candidate`, computed separately for energy, carbon and water. Total after the switch = `N_current × growth × E_candidate`.
- **Router eligibility.** A config must be approved, have same-date data, have known task quality ≥ baseline quality − allowed gap for its difficulty, and have known latency ≤ SLA. Among eligible configs it takes the lowest priority metric; ties go to higher quality.
- **Baselines.** Both use the baseline config (default GPT-5 (high)) on the **same snapshot date** as the chosen config:
  - **Baseline A** = baseline config at the baseline length (Long). This is "what the company does today".
  - **Baseline B** = baseline config at the **length EcoMind chose**.
  - Saving vs A = **length part** (A − B) + **config part** (B − EcoMind). Each receipt checks and shows the alignment (date, length, baseline config, chosen config).
  - LOCAL and CACHE have no chosen length, so only Baseline A applies to them.
  - There are no external tools in the MVP, so there is no tool baseline.
- **Counting.** Every LLM call is counted. LOCAL / CACHE avoid an LLM call, but their own energy is **not covered by the dataset (small, not zero)**.

## Evaluation (SIMULATION — dataset estimates, no API call made)
Full reports: [eval/results.md](eval/results.md) (30 team-written dev prompts) and [eval/results_independent_prompts.md](eval/results_independent_prompts.md) (20 held-out prompts, labelled by the team). Default policy v1: approved = 4 Grok configs, baseline GPT-5 (high), Long, priority energy, SLA 45 s.

| | Dev set (30) | Independent set (20) |
|---|---|---|
| Route accuracy vs labels | 93% (28/30)* | 60% (12/20) |
| Task accuracy vs labels | 100% (30/30) | 45% (9/20) |
| Task success LOCAL | 6/6 exact | not measured (no reference answers) |
| Task success LLM | not measured (no LIVE answers) | not measured (no LIVE answers) |
| LLM calls actually made | 0 | 0 |
| LLM calls EcoMind would make vs baselines | 20 vs 30 | 16 vs 20 |
| Local executions / cache hits | 6 / 0 | 1 / 0 |
| Not executed (NO ELIGIBLE CONFIGURATION) | 4 | 3 |
| Energy, served prompts, vs Baseline A | 48.37 vs 554.10 Wh (−91.3%) | 44.63 vs 362.29 Wh (−87.7%) |
| Energy, LLM-routed, vs A / vs B | −88.7% / −88.6% | −86.9% / −87.1% |
| Benchmark-quality gap (mean / worst) | −15.2 / −27.0 pts | −11.9 / −13.0 pts |

Carbon and water follow in the reports.

What the results mean:
- \* The dev labels were last updated for the earlier GPT-5 policy (#15 and #30: ESCALATE → NO ELIGIBLE CONFIGURATION; #27 and #29: CACHE → LLM), where dev route accuracy was 30/30. They were **not** relabelled for Grok: the 2 misses (#19, #20, long-context summaries) are now NO ELIGIBLE CONFIGURATION because every Grok config is below the long-context quality floor. This figure checks consistency with our own rules, not generalisation.
- **Why the SLA is 45 s.** In the dataset the Grok 3 mini configs take 33–40 s to the first token at Medium length. With the earlier 30 s SLA, 11 of the 20 independent prompts got NO ELIGIBLE CONFIGURATION (route 4/20). We chose 45 s as the shipped default; the Manager can change it in *Company policy*.
- **Switching to Grok** (from GPT-5 configs) lowered independent route accuracy from 15/20 to 12/20: three prompts (#9 translation, #11 and #19 summaries) have no Grok config within the quality floor, so they are not served.
- The dev labels were written by the team that wrote the rules, so dev accuracy is optimistic.
- The independent set (20 prompts) is much harder for the rule-based classifier, and its labels were not changed:
  - Route 12/20: 4 of the 5 LOCAL-labelled prompts are arithmetic or conversions written in natural language (#4, #8, #12, #17) and went to the LLM. The local rules only catch bare expressions and `convert X to Y`.
  - #15 (review 180 contracts) was labelled NO ELIGIBLE CONFIGURATION but was served by Grok 3 mini Reasoning (high) at Long.
  - #9, #11 and #19 (labelled LLM) got NO ELIGIBLE CONFIGURATION (see above).
  - Task 9/20: most misses fall back to `general`.
  - These misses are reported, not tuned away.
- Savings exclude prompts that were not served.

## Demo video
[demo/EcoMind_demo_FR.mp4](demo/EcoMind_demo_FR.mp4): a 1-minute screen recording, in French, of the app running (Manager → policy change → Employee → EcoReceipt, SIMULATION mode).
The narration uses a synthetic Windows French voice (Microsoft Hortense).
**It shows the earlier version** (GPT-5 policy, role selector, full receipt on screen), before the Grok switch, the accounts and the simplified Employee view.

## Limitations
- Benchmark scores are a proxy. They do not guarantee quality on an individual prompt, and per-prompt LLM task success was not measured (no LIVE run).
- Footprints are modelled by the dataset, not measured. Mean ± std is modelled dispersion, not a confidence interval.
- The rule-based classifier is simple by design (0 LLM calls) and misses phrasings: on the independent set it gets 12/20 routes and 9/20 tasks, and misses natural-language arithmetic and conversions.
- The cache uses exact matches after normalisation (no semantic matching), is in-memory per session, and only stores LIVE answers.
- Grok coverage: Grok 4 has only Short rows on the latest snapshot, and no Grok config reaches the quality floor for long-context summaries or medium-length writing, so those requests are not served by default.
- Login is a prototype: two fixed accounts, passwords from `.env`.
- The dataset only covers configs it lists. Local and cache energy is not covered.
- The independent evaluation set is small (20 prompts) and was labelled by the same team, not externally.

## Team and contributions
- **Younes Hammami — Developer A**: data pipeline (`data.py`), GreenProof / WaterTrap / ReboundGuard (`greenproof.py`), evaluation (`eval/`).
- **Yasmine Affes — Developer B**: Streamlit app (`app/`), policy (`policy.py`), classifier (`classifier.py`), router and EcoReceipt (`router.py`, `llm.py`, `local_tools.py`).

Code changes in this revision were made with an AI coding assistant (see [DATA_DISCLOSURE.md](DATA_DISCLOSURE.md)).

License: MIT (see [LICENSE](LICENSE)).
