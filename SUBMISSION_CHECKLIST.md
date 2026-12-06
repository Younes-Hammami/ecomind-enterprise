# MindShift 3.0 pre-selection checklist

Checked against the 8 official pre-selection criteria. "Done" means it was run and verified in this repository.

| # | Official criterion | Status | Evidence |
|---|---|---|---|
| 1 | GitHub repository accessible via its link | **Done** | Public repository: https://github.com/Younes-Hammami/ecomind-enterprise (opens without logging in, HTTP 200). |
| 2 | README describing the project and how to run / reproduce it | **Done** | [README.md](README.md): problem, users, features, architecture, dataset usage, PowerShell setup / run / test / eval commands, baselines, calculations, LIVE vs SIMULATION, limitations, team. |
| 3 | Dependency list + licence file | **Done** | [requirements.txt](requirements.txt) (`pip check`: no broken requirements), [LICENSE](LICENSE) (MIT). |
| 4 | Working prototype that launches | **Done** | `streamlit run app/streamlit_app.py` starts (health endpoint 200). The Streamlit AppTest flow passed: login (wrong password refused) → Employee (LOCAL, Grok SIMULATION, NO ELIGIBLE) → sign out → Manager (GreenProof, Usage). `pytest -q`: all tests pass. |
| 5 | Recorded demo | **Done** | [demo/EcoMind_demo_FR.mp4](demo/EcoMind_demo_FR.mp4): about 1 minute, in French, a screen recording of the running app with narration in a synthetic Windows French voice (Microsoft Hortense). All figures are SIMULATION. It shows the earlier version (GPT-5 policy, before the Grok switch, accounts and simple view); [DEMO_RECORDING.md](DEMO_RECORDING.md) has the script for the current app. |
| 6 | Presentation slides | **Done** | [slides/EcoMind_Enterprise_MindShift3.pptx](slides/EcoMind_Enterprise_MindShift3.pptx): 10 slides, EN, verified numbers only, validated and visually checked. |
| 7 | Addresses AI's environmental footprint or impact / quality / performance trade-offs | **Done** | GreenProof (quality vs latency vs impact), WaterTrap (energy / carbon / water trade-offs), ReboundGuard (per-request vs total), router quality floor + latency SLA. Slide 9 shows the energy saving next to the quality given up. |
| 8 | Uses `master_environmental_dataset.csv` | **Done** | The only source of benchmarks and footprints ([DATA_DISCLOSURE.md](DATA_DISCLOSURE.md)). It is processed by `src/ecomind/data.py` into `data/processed/profiles.parquet`. The raw CSV is not committed. |

**Summary:** 8 of 8 criteria done.

Open points that don't block any criterion:
- Publishing `data/processed/profiles.parquet` (derived from the organisers' CSV) in a public repo: confirm this is allowed.
- Independent evaluation (20 held-out prompts, labels unchanged, SIMULATION, default Grok policy, SLA 45 s): route 12/20, task 9/20, 16 LLM calls vs 20, 3 not served, energy −87.7% vs Baseline A on served prompts, benchmark-quality gap −11.9 pts mean (worst −13.0). The classifier misses natural-language arithmetic and conversions (4 of 5 LOCAL-labelled prompts went to the LLM). See [eval/results_independent_prompts.md](eval/results_independent_prompts.md).
- All results are SIMULATION (no API key). LLM answer quality was not measured. No LIVE Grok call has been made yet (endpoints unit-tested with the API stubbed).
- The demo video predates the Grok switch.
