# Demo script (about 4 min) — every number verified on the CSV, snapshot 2026-11-18, Long

Default policy: approved = Gemini 2.5 Flash (Vertex) + Gemini 2.5 Pro (AI Studio), baseline GPT-5 (high) at Long, SLA 30 s. Numbers below are the same with or without a key; with `GEMINI_API_KEY` the Employee also gets a real answer (proxy footprint, see README), without it a SIMULATION notice.

**Login**: `manager` for steps 1–6, `employee` for steps 7–10, with the passwords you set in `.env` (`ECOMIND_MANAGER_PASSWORD`, `ECOMIND_EMPLOYEE_PASSWORD`). *Sign out* in the sidebar to switch.

**Manager → GreenProof**
1. GPT-5 (high) → GPT-5 (low), task *agentic* → **PASS**: energy 21.31 → 6.38 Wh (−70.1%), agentic score 59.0 → 55.5.
2. Same switch, task *coding* → **FAIL**: coding 64.0 → 57.5 (−6.5 pts, more than the 5-point limit). *"Greener depends on the task."*
3. Llama 3.1 70B Standard → Latency Optimized, *coding* → **PASS**: 17.09 → 1.59 Wh (−90.7%), identical benchmarks. *"Same model, different deployment, 10× less energy."*
4. Claude 4.5 Sonnet → Claude 4.5 Haiku, *writing* → **FAIL**: energy +14.4% (9.79 → 11.20 Wh). *"The smaller model is not greener."* (The app flags that this difference is smaller than the modelled dispersion.)
5. GPT-5 (low) → Kimi K2 Thinking, *reasoning* → **PASS + WaterTrap**: energy −2.1% (within modelled dispersion), carbon −13.6%, but **water +11.9%** (29.45 → 32.94 mL). Tick "WaterTrap blocks" in the policy → **FAIL**.
6. Same pair at *Extra Long* → **INSUFFICIENT DATA** (no Extra Long data after July 2026; the length is never substituted).

**Manager → ReboundGuard** (after step 1): break-even at **3.34×** usage for energy, carbon *and* water (same host and date, so the three ratios coincide). Set growth to 4× → total energy, carbon and water are each **+19.7%** vs today.

**Employee** (simple view: answer + one line; the numbers below are under *Details (EcoReceipt)*)
7. `125 x 8` → "Answered instantly … without any AI": LOCAL, answer 1000, 0 LLM calls.
8. `Draft a short email confirming Tuesday's meeting` → **Gemini 2.5 Flash (Vertex)**, Short: 1.80 Wh vs **Baseline A** 21.31 Wh (GPT-5 (high), Long, −91.5%) and **Baseline B** 18.44 Wh (GPT-5 (high), Short), all on 2026-11-18 (aligned). Split: length part 2.87 Wh, config part 16.63 Wh. Send it again → with a key: **CACHE**, 0 LLM calls; without a key: SIMULATION again (placeholders are never cached).
9. `Write a Python function that parses ISO dates and handles edge cases` → **Gemini 2.5 Pro (AI Studio)**, Medium: 1.81 Wh vs Baseline A 21.31 Wh (−91.5%). *"The right AI: a hard coding task gets the stronger model."* Details: coding, high difficulty, quality floor 59.0 (baseline 64.0 − 5); Flash scores 54.5 (below), Pro 61.5.
10. `Automate a weekly workflow that exports sales data and emails a summary` → "No approved AI can answer this…": **NO ELIGIBLE CONFIGURATION**, 0 LLM calls, no fallback. Details: agentic, quality floor 44.0; Flash 23.0, Pro 40.5.

**Policy loop**
11. Manager → Company policy → *Allowed gap — high* 5 → **10** → Save (v2) → Employee re-sends step 9 → now **Gemini 2.5 Flash (Vertex)**, Medium: 1.61 Wh (−92.5% vs A) instead of 1.81 Wh. *"The Manager accepted a bigger quality gap for hard tasks, so the lighter model now qualifies."*
12. Manager → Usage tab: requests, LLM calls avoided, Wh / g avoided.

Close with `eval/results.md` (**SIMULATION**, dataset estimates, 30 dev prompts): EcoMind would make 22 LLM calls instead of 30 (6 LOCAL, 2 NO ELIGIBLE CONFIGURATION, 0 actually made); on the 28 served prompts −93.8% estimated energy vs Baseline A; on the 22 LLM-routed prompts −92.1% vs A and −92.0% vs B (almost all from the config lever); benchmark-quality proxy −14.5 pts on average, worst −23.0 (within the policy gaps).
