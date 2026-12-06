# EcoMind evaluation — `eval/prompts.csv`

**Mode: SIMULATION** — all footprints below are dataset estimates (inferred, not measured); no API call was made in SIMULATION.

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, latency SLA 45s

- Prompts: 30
- Route accuracy vs labels: 93% (28/30)
- Task accuracy vs labels: 100% (30/30)
- Task success LOCAL: 6/6 exact
- Task success LLM: not measured (SIMULATION, no LIVE answers)
- LLM calls actually made: 0
- LLM calls EcoMind would make (simulated): 20 vs 30 for Baselines A/B → 6 avoided (6 LOCAL, 0 CACHE)
- Not executed (NO ELIGIBLE CONFIGURATION / INSUFFICIENT DATA): 4 — excluded from savings
- Cache hits: 0 · Local executions: 6
- Chosen configs: Grok 3 mini Reasoning (high) Fast ×16, Grok 3 mini Reasoning (high) ×4
- Baseline alignment (A, B, chosen on the same date): 26/26 receipts aligned

Route mismatches vs labels: #19 expected LLM, got NO ELIGIBLE CONFIGURATION; #20 expected LLM, got NO ELIGIBLE CONFIGURATION

**All served prompts (n=26)** — EcoMind vs Baseline A (LOCAL / CACHE count as 0 dataset-covered LLM inference; their real energy is small, not zero):

| metric | EcoMind | Baseline A | saving vs A |
|---|---|---|---|
| energy (Wh) | 48.37 | 554.10 | 91.3% |
| carbon (gCO2e) | 18.62 | 188.39 | 90.1% |
| water (mL) | 163.58 | 2558.74 | 93.6% |

**LLM-routed prompts only (n=20)** — length lever (A − B) vs config lever (B − EcoMind):

| metric | EcoMind | Baseline A | Baseline B | saving vs A | saving vs B | length part | config part |
|---|---|---|---|---|---|---|---|
| energy (Wh) | 48.37 | 426.23 | 424.22 | 88.7% | 88.6% | +2.01 | +375.85 |
| carbon (gCO2e) | 18.62 | 144.92 | 144.23 | 87.2% | 87.1% | +0.68 | +125.61 |
| water (mL) | 163.58 | 1968.26 | 1958.98 | 91.7% | 91.6% | +9.28 | +1795.40 |

Benchmark-quality gap on LLM-routed prompts (task benchmarks, chosen config − baseline config, same date and length): mean -15.2 pts, worst -27.0 pts (n=20).
This is a benchmark proxy, not per-prompt answer quality.

|   id | expected_route            | route                     | execution    | task            | config                            | length   | local_exact   |   energy_ecomind |   energy_A |   energy_B |   quality_gap_pts |
|-----:|:--------------------------|:--------------------------|:-------------|:----------------|:----------------------------------|:---------|:--------------|-----------------:|-----------:|-----------:|------------------:|
|    1 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    2 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    3 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    4 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    5 | LOCAL                     | LOCAL                     | LOCAL        | unit_conversion | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|    6 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high)      | Short    |               |             0.32 |      21.31 |      18.44 |             -27   |
|    7 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -27   |
|    8 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -27   |
|    9 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high)      | Short    |               |             0.32 |      21.31 |      18.44 |             -27   |
|   10 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -27   |
|   11 | LLM                       | LLM                       | SIMULATION   | reasoning       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|   12 | LLM                       | LLM                       | SIMULATION   | reasoning       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|   13 | LLM                       | LLM                       | SIMULATION   | reasoning       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|   14 | LLM                       | LLM                       | SIMULATION   | reasoning       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|   15 | NO ELIGIBLE CONFIGURATION | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | coding          | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   16 | LLM                       | LLM                       | SIMULATION   | coding          | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|   17 | LLM                       | LLM                       | SIMULATION   | coding          | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|   18 | LLM                       | LLM                       | SIMULATION   | coding          | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -8.5 |
|   19 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | long_context    | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   20 | LLM                       | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | long_context    | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
|   21 | LLM                       | LLM                       | SIMULATION   | math            | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -9   |
|   22 | LLM                       | LLM                       | SIMULATION   | math            | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -9   |
|   23 | LLM                       | LLM                       | SIMULATION   | agentic         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |              -5.5 |
|   24 | LLM                       | LLM                       | SIMULATION   | general         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   25 | LLM                       | LLM                       | SIMULATION   | general         | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -13   |
|   26 | LLM                       | LLM                       | SIMULATION   | general         | Grok 3 mini Reasoning (high)      | Long     |               |             2.98 |      21.31 |      21.31 |             -13   |
|   27 | LLM                       | LLM                       | SIMULATION   | writing         | Grok 3 mini Reasoning (high)      | Short    |               |             0.32 |      21.31 |      18.44 |             -27   |
|   28 | LOCAL                     | LOCAL                     | LOCAL        | arithmetic      | nan                               | nan      | True          |             0    |      21.31 |     nan    |             nan   |
|   29 | LLM                       | LLM                       | SIMULATION   | reasoning       | Grok 3 mini Reasoning (high) Fast | Medium   |               |             2.78 |      21.31 |      21.72 |             -11   |
|   30 | NO ELIGIBLE CONFIGURATION | NO ELIGIBLE CONFIGURATION | NOT EXECUTED | general         | nan                               | Medium   |               |             0    |     nan    |     nan    |             nan   |
