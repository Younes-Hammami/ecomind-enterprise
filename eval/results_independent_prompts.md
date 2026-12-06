# EcoMind evaluation — `eval/independent_prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 30s

- Prompts: 20
- Route accuracy vs labels: 75% (15/20)
- Task accuracy vs labels: 45% (9/20)
- Task success LOCAL: not measured (no `expected_answer` column)
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 19 vs 20 for Baselines A/B → 1 avoided (1 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 0 — excluded from savings
- Cache hits: 0 · Local executions: 1
- Chosen configs: GPT-5 mini (medium) ×12, GPT-5 mini (minimal) ×7
- Baseline alignment (A, B, chosen on the same date): 20/20 receipts aligned

Route mismatches vs labels: #4 expected LOCAL, got LLM; #8 expected LOCAL, got LLM; #12 expected LOCAL, got LLM; #15 expected NO ELIGIBLE CONFIGURATION, got LLM; #17 expected LOCAL, got LLM

**All served prompts (n=20)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 43.97 | 426.23 | 89.7% |
| carbon (gCO2e) | 14.95 | 144.92 | 89.7% |
| water (mL) | 203.03 | 1968.26 | 89.7% |

**LLM-routed prompts only (n=19)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 43.97 | 404.92 | 412.36 | 89.1% | 89.3% | -7.44 | +368.39 |
| carbon (gCO2e) | 14.95 | 137.67 | 140.20 | 89.1% | 89.3% | -2.53 | +125.25 |
| water (mL) | 203.03 | 1869.84 | 1904.21 | 89.1% | 89.3% | -34.36 | +1701.17 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -13.6 pts, worst -24.0 pts (n=19).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route   | execution   | task         | config               | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------|:------------|:-------------|:---------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL   | LOCAL       | arithmetic   | nan                  | nan      |               |             0    |      21.31 |     nan    |             nan   |
|    2 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    3 | LLM                       | LLM     | SIMULATION  | reasoning    | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|    4 | LOCAL                     | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    5 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    6 | LLM                       | LLM     | SIMULATION  | coding       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|    7 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    8 | LOCAL                     | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|    9 | LLM                       | LLM     | SIMULATION  | writing      | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -2   |
|   10 | LLM                       | LLM     | SIMULATION  | coding       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   11 | LLM                       | LLM     | SIMULATION  | long_context | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |             -10   |
|   12 | LOCAL                     | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|   13 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -6   |
|   14 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -6   |
|   15 | NO ELIGIBLE CONFIGURATION | LLM     | SIMULATION  | reasoning    | GPT-5 mini (medium)  | Long     |               |             3.65 |      21.31 |      21.31 |              -8.5 |
|   16 | LLM                       | LLM     | SIMULATION  | coding       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   17 | LOCAL                     | LLM     | SIMULATION  | general      | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|   18 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -6   |
|   19 | LLM                       | LLM     | SIMULATION  | long_context | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |             -10   |
|   20 | LLM                       | LLM     | SIMULATION  | general      | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -6   |
