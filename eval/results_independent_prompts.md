# EcoMind evaluation — `eval/independent_prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 30s

- Prompts: 20
- Route accuracy vs labels: 70% (14/20)
- Task accuracy vs labels: 45% (9/20)
- Task success LOCAL: not measured (no `expected_answer` column)
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 18 vs 20 for Baselines A/B → 1 avoided (1 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 1 — excluded from savings
- Cache hits: 0 · Local executions: 1
- Chosen configs: Gemini 2.5 Flash (Vertex) ×14, Gemini 2.5 Pro (AI Studio) ×4
- Baseline alignment (A, B, chosen on the same date): 19/19 receipts aligned

Route mismatches vs labels: #4 expected LOCAL, got LLM; #8 expected LOCAL, got LLM; #9 expected LLM, got NO ELIGIBLE CONFIGURATION; #12 expected LOCAL, got LLM; #15 expected NO ELIGIBLE CONFIGURATION, got LLM; #17 expected LOCAL, got LLM

**All served prompts (n=19)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 30.42 | 404.92 | 92.5% |
| carbon (gCO2e) | 7.03 | 137.67 | 94.9% |
| water (mL) | 41.83 | 1869.84 | 97.8% |

**LLM-routed prompts only (n=18)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 30.42 | 383.60 | 390.63 | 92.1% | 92.2% | -7.03 | +360.22 |
| carbon (gCO2e) | 7.03 | 130.43 | 132.81 | 94.6% | 94.7% | -2.39 | +125.79 |
| water (mL) | 41.83 | 1771.43 | 1803.88 | 97.6% | 97.7% | -32.45 | +1762.05 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -13.6 pts, worst -18.0 pts (n=18).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route                     | execution    | task         | config                     | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------------------------|:-------------|:-------------|:---------------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic   | nan                        | nan      |               |             0    |      21.31 |     nan    |             nan   |
|    2 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|    3 | LLM                       | LLM                       | SIMULATION   | reasoning    | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -11   |
|    4 | LOCAL                     | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|    5 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|    6 | LLM                       | LLM                       | SIMULATION   | coding       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|    7 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|    8 | LOCAL                     | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|    9 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | writing      | nan                        | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   10 | LLM                       | LLM                       | SIMULATION   | coding       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|   11 | LLM                       | LLM                       | SIMULATION   | long_context | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -14   |
|   12 | LOCAL                     | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|   13 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |             -10   |
|   14 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |             -10   |
|   15 | NO ELIGIBLE CONFIGURATION | LLM                       | SIMULATION   | reasoning    | Gemini 2.5 Flash (Vertex)  | Long     |               |             2.31 |      21.31 |      21.31 |             -11   |
|   16 | LLM                       | LLM                       | SIMULATION   | coding       | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |              -9.5 |
|   17 | LOCAL                     | LLM                       | SIMULATION   | general      | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -18   |
|   18 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |             -10   |
|   19 | LLM                       | LLM                       | SIMULATION   | long_context | Gemini 2.5 Flash (Vertex)  | Medium   |               |             1.61 |      21.31 |      21.72 |             -14   |
|   20 | LLM                       | LLM                       | SIMULATION   | general      | Gemini 2.5 Pro (AI Studio) | Medium   |               |             1.81 |      21.31 |      21.72 |             -10   |
