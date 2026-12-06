# EcoMind evaluation — `eval/independent_prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 30s

- Prompts: 3
- Route accuracy vs labels: 100% (3/3)
- Task accuracy vs labels: 67% (2/3)
- Task success LOCAL: not measured (no `expected_answer` column)
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 2 vs 3 for Baselines A/B → 1 avoided (1 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 0 — excluded from savings
- Cache hits: 0 · Local executions: 1
- Chosen configs: GPT-5 mini (minimal) ×1, GPT-5 mini (medium) ×1
- Baseline alignment (A, B, chosen on the same date): 3/3 receipts aligned

**All served prompts (n=3)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 4.09 | 63.93 | 93.6% |
| carbon (gCO2e) | 1.39 | 21.74 | 93.6% |
| water (mL) | 18.87 | 295.24 | 93.6% |

**LLM-routed prompts only (n=2)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 4.09 | 42.62 | 43.45 | 90.4% | 90.6% | -0.83 | +39.36 |
| carbon (gCO2e) | 1.39 | 14.49 | 14.77 | 90.4% | 90.6% | -0.28 | +13.38 |
| water (mL) | 18.87 | 196.83 | 200.64 | 90.4% | 90.6% | -3.82 | +181.77 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -16.2 pts, worst -24.0 pts (n=2).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route   | route   | execution   | task       | config               | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:-----------------|:--------|:------------|:-----------|:---------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL            | LOCAL   | LOCAL       | arithmetic | nan                  | nan      |               |             0    |      21.31 |     nan    |             nan   |
|    2 | LLM              | LLM     | SIMULATION  | general    | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    3 | LLM              | LLM     | SIMULATION  | reasoning  | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
