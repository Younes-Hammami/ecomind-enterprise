# EcoMind evaluation (simulation mode, dataset estimates)

Policy v1: baseline `GPT-5 (high)` (Long), objective `energy`, SLA 30s

- Prompts: 30 (with a defensible estimate: 30)
- Route accuracy vs labels: 100%
- Task accuracy vs labels: 100%
- LLM calls: EcoMind 22 vs baselines 30 (8 avoided by LOCAL/CACHE)

| metric | EcoMind | Baseline A | saving vs A | Baseline B | saving vs B |
|---|---|---|---|---|---|
| energy (Wh) | 87.3 | 639.3 | 86.3% | 621.7 | 86.0% |
| carbon (gCO2e) | 29.7 | 217.4 | 86.3% | 211.4 | 86.0% |
| water (mL) | 403.3 | 2952.4 | 86.3% | 2871.1 | 86.0% |

Quality proxy on LLM-routed prompts (task benchmarks, chosen config − baseline): mean -14.3 pts, worst -27.0 pts (n=22).

Per-prompt task success is not measured here (needs LIVE answers + rubric).

|   id | expected_route   | route    | task            | config               | length   |   energy_ecomind |   energy_A |   quality_gap_pts |
|-----:|:-----------------|:---------|:----------------|:---------------------|:---------|-----------------:|-----------:|------------------:|
|    1 | LOCAL            | LOCAL    | arithmetic      | nan                  | nan      |             0    |      21.31 |             nan   |
|    2 | LOCAL            | LOCAL    | arithmetic      | nan                  | nan      |             0    |      21.31 |             nan   |
|    3 | LOCAL            | LOCAL    | arithmetic      | nan                  | nan      |             0    |      21.31 |             nan   |
|    4 | LOCAL            | LOCAL    | unit_conversion | nan                  | nan      |             0    |      21.31 |             nan   |
|    5 | LOCAL            | LOCAL    | unit_conversion | nan                  | nan      |             0    |      21.31 |             nan   |
|    6 | LLM              | LLM      | writing         | GPT-5 mini (minimal) | Short    |             0.59 |      21.31 |             -27   |
|    7 | LLM              | LLM      | writing         | GPT-5 mini (minimal) | Medium   |             1.16 |      21.31 |             -27   |
|    8 | LLM              | LLM      | writing         | GPT-5 mini (minimal) | Medium   |             1.16 |      21.31 |             -27   |
|    9 | LLM              | LLM      | writing         | GPT-5 mini (minimal) | Short    |             0.59 |      21.31 |             -27   |
|   10 | LLM              | LLM      | writing         | GPT-5 mini (minimal) | Medium   |             1.16 |      21.31 |             -27   |
|   11 | LLM              | LLM      | reasoning       | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -8.5 |
|   12 | LLM              | LLM      | reasoning       | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -8.5 |
|   13 | LLM              | LLM      | reasoning       | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -8.5 |
|   14 | LLM              | LLM      | reasoning       | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -8.5 |
|   15 | ESCALATE         | ESCALATE | coding          | GPT-5 (high)         | Medium   |            21.72 |      21.31 |               0   |
|   16 | LLM              | LLM      | coding          | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   17 | LLM              | LLM      | coding          | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   18 | LLM              | LLM      | coding          | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   19 | LLM              | LLM      | long_context    | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |             -10   |
|   20 | LLM              | LLM      | long_context    | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |             -10   |
|   21 | LLM              | LLM      | math            | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   22 | LLM              | LLM      | math            | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   23 | LLM              | LLM      | agentic         | GPT-5 mini (medium)  | Medium   |             2.93 |      21.31 |              -9   |
|   24 | LLM              | LLM      | general         | GPT-5 mini (minimal) | Medium   |             1.16 |      21.31 |             -24   |
|   25 | LLM              | LLM      | general         | GPT-5 mini (minimal) | Medium   |             1.16 |      21.31 |             -24   |
|   26 | LLM              | LLM      | general         | GPT-5 mini (minimal) | Long     |             1.79 |      21.31 |             -24   |
|   27 | CACHE            | CACHE    | writing         | GPT-5 mini (minimal) | Short    |             0    |      21.31 |             nan   |
|   28 | LOCAL            | LOCAL    | arithmetic      | nan                  | nan      |             0    |      21.31 |             nan   |
|   29 | CACHE            | CACHE    | reasoning       | GPT-5 mini (medium)  | Medium   |             0    |      21.31 |             nan   |
|   30 | ESCALATE         | ESCALATE | general         | GPT-5 (high)         | Medium   |            21.72 |      21.31 |               0   |