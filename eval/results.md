# EcoMind evaluation — `eval/prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 30s

- Prompts: 30
- Route accuracy vs labels: 100% (30/30)
- Task accuracy vs labels: 100% (30/30)
- Task success LOCAL: 6/6 exact
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 22 vs 30 for Baselines A/B → 6 avoided (6 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 2 — excluded from savings
- Cache hits: 0 · Local executions: 6
- Chosen configs: GPT-5 mini (medium) ×13, GPT-5 mini (minimal) ×9
- Baseline alignment (A, B, chosen on the same date): 28/28 receipts aligned

**All served prompts (n=28)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 47.41 | 596.72 | 92.1% |
| carbon (gCO2e) | 16.12 | 202.88 | 92.1% |
| water (mL) | 218.92 | 2755.56 | 92.1% |

**LLM-routed prompts only (n=22)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 47.41 | 468.85 | 467.67 | 89.9% | 89.9% | +1.18 | +420.26 |
| carbon (gCO2e) | 16.12 | 159.41 | 159.01 | 89.9% | 89.9% | +0.40 | +142.89 |
| water (mL) | 218.92 | 2165.08 | 2159.63 | 89.9% | 89.9% | +5.46 | +1940.70 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -15.9 pts, worst -27.0 pts (n=22).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route                     | execution    | task            | config               | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------------------------|:-------------|:----------------|:---------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    2 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    3 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    4 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    5 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    6 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |               |             0.59 |      21.31 |      18.44 |             -27   |
|    7 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -27   |
|    8 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -27   |
|    9 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |               |             0.59 |      21.31 |      18.44 |             -27   |
|   10 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -27   |
|   11 | LLM                       | LLM                       | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|   12 | LLM                       | LLM                       | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|   13 | LLM                       | LLM                       | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|   14 | LLM                       | LLM                       | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|   15 | NO ELIGIBLE CONFIGURATION | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | coding          | nan                  | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   16 | LLM                       | LLM                       | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   17 | LLM                       | LLM                       | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   18 | LLM                       | LLM                       | SIMULATION   | coding          | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   19 | LLM                       | LLM                       | SIMULATION   | long_context    | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |             -10   |
|   20 | LLM                       | LLM                       | SIMULATION   | long_context    | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |             -10   |
|   21 | LLM                       | LLM                       | SIMULATION   | math            | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   22 | LLM                       | LLM                       | SIMULATION   | math            | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   23 | LLM                       | LLM                       | SIMULATION   | agentic         | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -9   |
|   24 | LLM                       | LLM                       | SIMULATION   | general         | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|   25 | LLM                       | LLM                       | SIMULATION   | general         | GPT-5 mini (minimal) | Medium   |               |             1.16 |      21.31 |      21.72 |             -24   |
|   26 | LLM                       | LLM                       | SIMULATION   | general         | GPT-5 mini (minimal) | Long     |               |             1.79 |      21.31 |      21.31 |             -24   |
|   27 | LLM                       | LLM                       | SIMULATION   | writing         | GPT-5 mini (minimal) | Short    |               |             0.59 |      21.31 |      18.44 |             -27   |
|   28 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                  | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|   29 | LLM                       | LLM                       | SIMULATION   | reasoning       | GPT-5 mini (medium)  | Medium   |               |             2.93 |      21.31 |      21.72 |              -8.5 |
|   30 | NO ELIGIBLE CONFIGURATION | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | general         | nan                  | Medium   |               |             0    |     nan    |     nan    |             nan   |
