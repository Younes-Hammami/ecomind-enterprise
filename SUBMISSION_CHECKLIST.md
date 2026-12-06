# MindShift 3.0 pre-selection checklist

Checked against the 8 official pre-selection criteria. "Done" means it was run and verified in this repository.

| # | Official criterion | Status | Evidence |
|---|---|---|---|
| 1 | GitHub repository accessible via its link | **Blocker** | Not pushed yet. `gh` is installed but not logged in, and pushing was put on hold. Needs `gh auth login`, then `gh repo create ecomind-enterprise --public --source . --push`, then opening the link logged out to confirm access. |
| 2 | README describing the project and how to run / reproduce it | **Done** | [README.md](README.md): problem, users, features, architecture, dataset usage, PowerShell setup / run / test / eval commands, baselines, calculations, LIVE vs SIMULATION, limitations, team. |
| 3 | Dependency list + licence file | **Done** | [requirements.txt](requirements.txt) (`pip check`: no broken requirements), [LICENSE](LICENSE) (MIT). |
| 4 | Working prototype that launches | **Done** | `streamlit run app/streamlit_app.py` starts (health endpoint 200). The Streamlit AppTest flow passed: Manager → policy change → Employee → EcoReceipt. `pytest -q`: all tests pass. |
| 5 | Recorded demo | **Not done** | No video exists. Record it by hand following [DEMO_RECORDING.md](DEMO_RECORDING.md). |
| 6 | Presentation slides | **Done** | [slides/EcoMind_Enterprise_MindShift3.pptx](slides/EcoMind_Enterprise_MindShift3.pptx): 10 slides, EN, verified numbers only, validated and visually checked. |
| 7 | Addresses AI's environmental footprint or impact / quality / performance trade-offs | **Done** | GreenProof (quality vs latency vs impact), WaterTrap (energy / carbon / water trade-offs), ReboundGuard (per-request vs total), router quality floor + latency SLA. Slide 9 shows the energy saving next to the quality given up. |
| 8 | Uses `master_environmental_dataset.csv` | **Done** | The only source of benchmarks and footprints ([DATA_DISCLOSURE.md](DATA_DISCLOSURE.md)). It is processed by `src/ecomind/data.py` into `data/processed/profiles.parquet`. The raw CSV is not committed. |

**Summary:** 6 done, 1 not done (#5 demo video), 1 blocker (#1 GitHub link).

Open points that don't block any criterion:
- Publishing `data/processed/profiles.parquet` (derived from the organisers' CSV) in a public repo: confirm this is allowed.
- Independent evaluation (20 held-out prompts, labels unchanged, SIMULATION): route 15/20, task 9/20, energy −89.7% vs Baseline A on served prompts, benchmark-quality gap −13.6 pts mean (worst −24.0). The classifier misses natural-language arithmetic and conversions (4 of 5 LOCAL-labelled prompts went to the LLM). See [eval/results_independent_prompts.md](eval/results_independent_prompts.md).
- All results are SIMULATION (no API key). LLM answer quality was not measured.
