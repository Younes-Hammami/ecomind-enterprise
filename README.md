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
- **Simple view**: the answer, plus one line such as "Answered instantly, without any AI" or "Answered by gemini-3.5-flash-lite · routed as Gemini 2.5 Flash: about 92% less energy than the company default (proxy estimate)". SIMULATION and proxy estimates are always labelled.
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
│          execute: LIVE (Gemini, declared proxy) | SIMULATION (no key)    │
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
| `src/ecomind/llm.py` | `live_match()`, `live_available()`, `call_live()` (Gemini / xAI / OpenAI via OpenAI-compatible APIs), `PROXY_API_IDS`, `load_dotenv()` |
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
copy .env.example .env               # then open .env and set ECOMIND_MANAGER_PASSWORD and ECOMIND_EMPLOYEE_PASSWORD
                                     # (required to sign in; GEMINI_API_KEY optional: without it the app runs in SIMULATION)
streamlit run app/streamlit_app.py   # restart it after any change to .env
pytest -q
python eval/run_eval.py eval/prompts.csv               # -> eval/results.md
python eval/run_eval.py eval/independent_prompts.csv   # -> eval/results_independent_prompts.md
```

## Accounts
| Username | Role | Password |
|---|---|---|
| `manager` | AI Manager (GreenProof, ReboundGuard, Company policy, Usage) | `ECOMIND_MANAGER_PASSWORD` in `.env` |
| `employee` | Employee (AI Assistant) | `ECOMIND_EMPLOYEE_PASSWORD` in `.env` |

No password is stored in the code or the repository: copy `.env.example` to `.env` and set both passwords. An account without a password cannot sign in, and the login page says which one is missing. This is a prototype login (two fixed accounts, no user database).

## LIVE vs SIMULATION
- **Models: Google Gemini.** The default policy approves the dataset's two Gemini configs on the latest snapshot: **Gemini 2.5 Flash (Vertex)** and **Gemini 2.5 Pro (AI Studio)**. The router picks between them on their dataset rows (quality floor, latency SLA, lowest energy). The baseline stays GPT-5 (high) at Long, i.e. "what the company does today".
- **SIMULATION** (when no key is set, and the mode of every evaluation result in this repo): no API call is made. The Employee sees a labelled "SIMULATION" notice, and the footprint is the dataset estimate for the chosen config. Placeholders are **never cached**. `eval/run_eval.py` always runs in SIMULATION.
- **LIVE with a declared proxy**: copy `.env.example` to `.env` and set `GEMINI_API_KEY` (from Google AI Studio). *Live mode* is on by default in the Manager policy. Google no longer serves `gemini-2.5-pro` and `gemini-2.5-flash` to new API keys (the API returns 404 "no longer available to new users", checked 2026-12-06), so the call goes to a current model instead:

  | Routed config (dataset row) | Dataset API ID | Model that answers |
  |---|---|---|
  | Gemini 2.5 Flash (Vertex) | `google/gemini-2.5-flash` | `gemini-3.5-flash-lite` |
  | Gemini 2.5 Pro (AI Studio) | `gemini-2.5-pro` | `gemini-3.8-flash` |

  The receipt marks this as a **PROXY estimate**: the energy, carbon and water shown are the dataset's figures for the Gemini 2.5 config, **not attributable to the model that answered**, which is not in the dataset. Each live call counts as 1 LLM call, and only LIVE answers can be served from CACHE.
- **Exact matches** (footprint attributable, no proxy) remain for the Grok and GPT-5 API IDs in the dataset (`grok-3-mini-beta`, `grok-3-mini-fast-beta`, `grok-3-fast-beta`, `grok-4-0709`; `gpt-5-2025-08-07`, `-mini-`, `-nano-`, same reasoning effort) if the Manager approves those configs and the matching key (`XAI_API_KEY`, `OPENAI_API_KEY`) is set. These were not tested against the real APIs.
- **Checked LIVE on 2026-12-06** with the team's Gemini key: through the app, the Employee got real answers from `gemini-3.5-flash-lite` and `gemini-3.8-flash`, and a repeated request was served from CACHE with 0 calls. In total about 20 real Gemini calls were made (exact count not logged), only for functional checks and for recording the demo video. No evaluation figure below uses LIVE answers.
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
Full reports: [eval/results.md](eval/results.md) (30 team-written dev prompts) and [eval/results_independent_prompts.md](eval/results_independent_prompts.md) (20 held-out prompts, labelled by the team). Default policy v1: approved = Gemini 2.5 Flash (Vertex) + Gemini 2.5 Pro (AI Studio), baseline GPT-5 (high), Long, priority energy, SLA 30 s.

| | Dev set (30) | Independent set (20) |
|---|---|---|
| Route accuracy vs labels | 93% (28/30)* | 70% (14/20) |
| Task accuracy vs labels | 100% (30/30) | 45% (9/20) |
| Task success LOCAL | 6/6 exact | not measured (no reference answers) |
| Task success LLM | not measured (no LIVE answers) | not measured (no LIVE answers) |
| LLM calls actually made | 0 | 0 |
| LLM calls EcoMind would make vs baselines | 22 vs 30 | 18 vs 20 |
| Local executions / cache hits | 6 / 0 | 1 / 0 |
| Not executed (NO ELIGIBLE CONFIGURATION) | 2 | 1 |
| Energy, served prompts, vs Baseline A | 37.23 vs 596.72 Wh (−93.8%) | 30.42 vs 404.92 Wh (−92.5%) |
| Energy, LLM-routed, vs A / vs B | −92.1% / −92.0% | −92.1% / −92.2% |
| Benchmark-quality gap (mean / worst) | −14.5 / −23.0 pts | −13.6 / −18.0 pts |

Carbon and water follow in the reports.

What the results mean:
- \* The dev labels were last updated for the earlier GPT-5 policy (#15 and #30: ESCALATE → NO ELIGIBLE CONFIGURATION; #27 and #29: CACHE → LLM), where dev route accuracy was 30/30. They were **not** relabelled for Gemini. The 2 misses: #15 (labelled NO ELIGIBLE) is now served by Gemini 2.5 Flash, and #23 (automate a weekly workflow, agentic) is NO ELIGIBLE CONFIGURATION because both Gemini configs are below the agentic quality floor. This figure checks consistency with our own rules, not generalisation.
- The dev labels were written by the team that wrote the rules, so dev accuracy is optimistic.
- The independent set (20 prompts) is much harder for the rule-based classifier, and its labels were not changed:
  - Route 14/20: 4 of the 5 LOCAL-labelled prompts are arithmetic or conversions written in natural language (#4, #8, #12, #17) and went to the LLM. The local rules only catch bare expressions and `convert X to Y`.
  - #15 (review 180 contracts) was labelled NO ELIGIBLE CONFIGURATION but was served by Gemini 2.5 Flash (Vertex) at Long.
  - #9 (translation, labelled LLM) got NO ELIGIBLE CONFIGURATION: no Gemini config reaches the writing quality floor at Medium length.
  - Task 9/20: most misses fall back to `general`.
  - These misses are reported, not tuned away.
- Savings exclude prompts that were not served.

## Demo video
[demo/EcoMind_demo_FR.mp4](demo/EcoMind_demo_FR.mp4): a 64-second screen recording, in French, of the current app: Manager login → GreenProof (GPT-5 high → low: PASS for agentic, FAIL for coding) → Employee login → LOCAL calculation → email answered by Gemini (Flash route) → hard coding task (Pro route) → NO ELIGIBLE CONFIGURATION → Manager widens the hard-task quality gap → the coding task moves to Flash → EcoReceipt details.
- The narration uses a synthetic Windows French voice (Microsoft Hortense).
- Recorded LIVE with the team's Gemini key: the answers are real, and the footprints are the labelled **proxy** estimates (see *LIVE vs SIMULATION*).
- Waiting time for the Gemini answers was cut in editing (about 2 s per answer, and about 30 s for the Pro-routed coding answer, which took that long live). Nothing else was edited.

## Limitations
- Benchmark scores are a proxy. They do not guarantee quality on an individual prompt, and per-prompt LLM task success was not measured (no LIVE run).
- Footprints are modelled by the dataset, not measured. Mean ± std is modelled dispersion, not a confidence interval.
- The rule-based classifier is simple by design (0 LLM calls) and misses phrasings: on the independent set it gets 14/20 routes and 9/20 tasks, and misses natural-language arithmetic and conversions.
- The cache uses exact matches after normalisation (no semantic matching), is in-memory per session, and only stores LIVE answers.
- **Gemini proxy**: real answers come from Gemini 3.x models that are not in the dataset, so every LIVE footprint is a proxy (the Gemini 2.5 row), not attributable to the model that answered. LLM answer quality was not measured.
- Gemini coverage: no Gemini config reaches the quality floor for some agentic, general-high and medium-length writing requests, so those are not served by default.
- Login is a prototype: two fixed accounts, passwords from `.env`.
- The dataset only covers configs it lists. Local and cache energy is not covered.
- The independent evaluation set is small (20 prompts) and was labelled by the same team, not externally.

## Team and contributions
- **Younes Hammami — Developer A**: data pipeline (`data.py`), GreenProof / WaterTrap / ReboundGuard (`greenproof.py`), evaluation (`eval/`).
- **Yasmine Affes — Developer B**: Streamlit app (`app/`), policy (`policy.py`), classifier (`classifier.py`), router and EcoReceipt (`router.py`, `llm.py`, `local_tools.py`).

Code changes in this revision were made with an AI coding assistant (see [DATA_DISCLOSURE.md](DATA_DISCLOSURE.md)).

License: MIT (see [LICENSE](LICENSE)).
