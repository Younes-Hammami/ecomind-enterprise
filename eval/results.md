# EcoMind evaluation — `eval/prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 30s

- Prompts: 30
- Route accuracy vs labels: 93% (28/30)
- Task accuracy vs labels: 100% (30/30)
- Task success LOCAL: 6/6 exact
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 22 vs 30 for Baselines A/B → 6 avoided (6 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 2 — excluded from savings
- Cache hits: 0 · Local executions: 6
- Chosen configs: Gemini 2.5 Flash (Vertex) ×19, Gemini 2.5 Pro (AI Studio) ×3
- Baseline alignment (A, B, chosen on the same date): 28/28 receipts aligned

Route mismatches vs labels: #15 expected NO ELIGIBLE CONFIGURATION, got LLM; #23 expected LLM, got NO ELIGIBLE CONFIGURATION

**All served prompts (n=28)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 37.23 | 596.72 | 93.8% |
| carbon (gCO2e) | 8.60 | 202.88 | 95.8% |
| water (mL) | 51.19 | 2755.56 | 98.1% |

**LLM-routed prompts only (n=22)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 37.23 | 468.85 | 467.67 | 92.1% | 92.0% | +1.18 | +430.44 |
| carbon (gCO2e) | 8.60 | 159.41 | 159.01 | 94.6% | 94.6% | +0.40 | +150.41 |
| water (mL) | 51.19 | 2165.08 | 2159.63 | 97.6% | 97.6% | +5.46 | +2108.43 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -14.5 pts, worst -23.0 pts (n=22).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route                     | execution    | task            | config                     | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------------------------|:-------------|:----------------|:---------------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    2 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    3 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    4 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    5 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    6 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Short    |               |             1.8  |      21.31 |      18.44 |             -23   |
|    7 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -23   |
|    8 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -23   |
|    9 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Short    |               |             1.8  |      21.31 |      18.44 |             -23   |
|   10 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -23   |
|   11 | LLM                       | LLM                       | SIMULATION   | reasoning       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|   12 | LLM                       | LLM                       | SIMULATION   | reasoning       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|   13 | LLM                       | LLM                       | SIMULATION   | reasoning       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|   14 | LLM                       | LLM                       | SIMULATION   | reasoning       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|   15 | NO ELIGIBLE CONFIGURATION | LLM                       | SIMULATION   | coding          | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |              -2.5 |
|   16 | LLM                       | LLM                       | SIMULATION   | coding          | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|   17 | LLM                       | LLM                       | SIMULATION   | coding          | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|   18 | LLM                       | LLM                       | SIMULATION   | coding          | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|   19 | LLM                       | LLM                       | SIMULATION   | long_context    | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -14   |
|   20 | LLM                       | LLM                       | SIMULATION   | long_context    | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -14   |
|   21 | LLM                       | LLM                       | SIMULATION   | math            | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |              -6   |
|   22 | LLM                       | LLM                       | SIMULATION   | math            | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |              -6   |
|   23 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | agentic         | nan                        | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   24 | LLM                       | LLM                       | SIMULATION   | general         | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|   25 | LLM                       | LLM                       | SIMULATION   | general         | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|   26 | LLM                       | LLM                       | SIMULATION   | general         | Gemini 2.5 Flash (Vertex)  | Long     |               |             2.31 |      21.31 |      21.31 |             -18   |
|   27 | LLM                       | LLM                       | SIMULATION   | writing         | Gemini 2.5 Flash (Vertex)  | Short    |               |             1.8  |      21.31 |      18.44 |             -23   |
|   28 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                        | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|   29 | LLM                       | LLM                       | SIMULATION   | reasoning       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|   30 | NO ELIGIBLE CONFIGURATION | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | general         | nan                        | Medium   |               |             0    |     nan    |     nan    |             nan   |
