# Submission checklist

**BLOCKER: the 8 official MindShift 3.0 pre-selection criteria were not provided** in the brief or in this repository, so this checklist does not reproduce them. The 8 items below are the deliverables the brief asked for. Once you have the official list, map each criterion to these rows.

Status as of the last commit. "Done" means it was run and verified in this repository.

| # | Item | Status | Evidence |
|---|---|---|---|
| 1 | Working product: Manager (GreenProof / WaterTrap / ReboundGuard / policy) and Employee (LOCAL → CACHE → LLM, EcoReceipt) | **Done** | `pytest -q` passes. Streamlit AppTest flow passed: Manager → policy change (SLA 90 s, v2) → Employee → EcoReceipt (NO ELIGIBLE → GPT-5 mini (high)). |
| 2 | Scientific rigour: same date and length, ≤ 7-day fallback, no length substitution, missing = unknown, LIVE only for exact API IDs | **Done** | Tests in `tests/test_core.py`. The `gpt-5.1` mis-attribution and the unknown-latency bug were fixed. |
| 3 | Reproducible evaluation with baselines A / B | **Done (SIMULATION only)** | `eval/results.md`, `eval/results_independent_prompts.md`. LLM task success is **not measured** (no LIVE answers). The independent set has only 3 prompts. |
| 4 | Documentation: README, DATA_DISCLOSURE, .env.example, LICENSE, requirements, .gitignore | **Done** | Root of the repository. Team names are still placeholders `[Name A]` / `[Name B]`. |
| 5 | Slide deck (≤ 10 slides, verified numbers only) | **Done** | `slides/EcoMind_Enterprise_MindShift3.pptx` (10 slides, EN). Validated and visually checked. Team names are still placeholders. |
| 6 | Demo video | **Not done** | Must be recorded by hand following `DEMO_RECORDING.md`. No video exists. |
| 7 | Public GitHub repository | **Blocker** | `gh` is installed but not logged in. Run `gh auth login`, then the push commands in the handover. |
| 8 | No secrets or raw data in git | **Done locally** | `git ls-files` shows no `.env`, no `data/raw/`, no dataset CSV; only the two eval prompt CSVs. The derived `data/processed/profiles.parquet` is tracked; confirm with the organisers that publishing it is allowed. |

Other open points:
- The language of the slides was not specified ([EN/FR]); they are in English.
- The author / source of `eval/independent_prompts.csv` still needs to be confirmed in DATA_DISCLOSURE.md.
