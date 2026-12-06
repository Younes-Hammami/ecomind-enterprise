# EcoMind evaluation — `eval/independent_prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 45s

- Prompts: 20
- Route accuracy vs labels: 60% (12/20)
- Task accuracy vs labels: 45% (9/20)
- Task success LOCAL: not measured (no `expected_answer` column)
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 16 vs 20 for Baselines A/B → 1 avoided (1 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 3 — excluded from savings
- Cache hits: 0 · Local executions: 1
- Chosen configs: Grok 3 mini Reasoning (high) Fast ×15, Grok 3 mini Reasoning (high) ×1
- Baseline alignment (A, B, chosen on the same date): 17/17 receipts aligned

Route mismatches vs labels: #4 expected LOCAL, got LLM; #8 expected LOCAL, got LLM; #9 expected LLM, got NO ELIGIBLE CONFIGURATION; #11 expected LLM, got NO ELIGIBLE CONFIGURATION; #12 expected LOCAL, got LLM; #15 expected NO ELIGIBLE CONFIGURATION, got LLM; #17 expected LOCAL, got LLM; #19 expected LLM, got NO ELIGIBLE CONFIGURATION

**All served prompts (n=17)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 44.63 | 362.29 | 87.7% |
| carbon (gCO2e) | 17.18 | 123.18 | 86.1% |
| water (mL) | 150.93 | 1673.02 | 91.0% |

**LLM-routed prompts only (n=16)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 44.63 | 340.98 | 347.18 | 86.9% | 87.1% | -6.20 | +302.55 |
| carbon (gCO2e) | 17.18 | 115.93 | 118.04 | 85.2% | 85.4% | -2.11 | +100.86 |
| water (mL) | 150.93 | 1574.61 | 1603.24 | 90.4% | 90.6% | -28.63 | +1452.30 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -11.9 pts, worst -13.0 pts (n=16).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route                     | execution    | task         | config                            | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------------------------|:-------------|:-------------|:----------------------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic   | nan                               | nan      |               |             0    |      21.31 |     nan    |             nan   |
|    2 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|    3 | LLM                       | LLM                       | SIMULATION   | reasoning    | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|    4 | LOCAL                     | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|    5 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|    6 | LLM                       | LLM                       | SIMULATION   | coding       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|    7 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|    8 | LOCAL                     | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|    9 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | writing      | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   10 | LLM                       | LLM                       | SIMULATION   | coding       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|   11 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | long_context | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   12 | LOCAL                     | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   13 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   14 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   15 | NO ELIGIBLE CONFIGURATION | LLM                       | SIMULATION   | reasoning    | Grok 3 mini Reasoning (high)      | Long     |               |             2.98 |      21.31 |      21.31 |             -11   |
|   16 | LLM                       | LLM                       | SIMULATION   | coding       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|   17 | LOCAL                     | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   18 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   19 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | long_context | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   20 | LLM                       | LLM                       | SIMULATION   | general      | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
