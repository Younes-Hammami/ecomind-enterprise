# Demo script (about 4 min) — every number verified on the CSV, snapshot 2026-11-18, Long

Default policy: approved = 4 Grok configs, baseline GPT-5 (high) at Long, SLA 45 s. No API key → SIMULATION.

**Login**: `manager` / `manager-demo` for steps 1–6, `employee` / `employee-demo` for steps 7–9 (or the passwords set in `.env`). *Sign out* in the sidebar to switch.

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
8. `Draft a short email confirming Tuesday's meeting` → **SIMULATION** notice, "Grok 3 mini Reasoning (high) · about 98% less energy than the company default". Details: Short, 0.32 Wh vs **Baseline A** 21.31 Wh (GPT-5 (high), Long) and **Baseline B** 18.44 Wh (GPT-5 (high), Short), all on 2026-11-18 (aligned). Split: length part 2.87 Wh, config part 18.12 Wh. Send it again → **SIMULATION again**: placeholders are never cached; CACHE only serves real LIVE answers.
9. `Write a Python function that parses ISO dates and handles edge cases` → "No approved AI can answer this…": **NO ELIGIBLE CONFIGURATION**, 0 LLM calls, no fallback. Details: coding, high difficulty; the Grok 3 mini configs score 55.5 < quality floor 59.0 (baseline 64.0 − 5), Grok 3 Fast 40.0, Grok 4 has no Medium row on this date.

**Policy loop**
10. Manager → Company policy → *Allowed gap — high* 5 → **10** → Save (v2) → Employee re-sends step 9 → **Grok 3 mini Reasoning (high) Fast**, Medium: 2.78 Wh vs Baseline A 21.31 Wh (−87.0%) and Baseline B 21.72 Wh (−87.2%). Length part −0.41 Wh (on this date GPT-5 (high) Medium uses slightly *more* than Long), config part 18.95 Wh.
11. Manager → Usage tab: requests, LLM calls avoided, Wh / g avoided.

Close with `eval/results.md` (**SIMULATION**, dataset estimates, 30 dev prompts): EcoMind would make 20 LLM calls instead of 30 (6 LOCAL, 4 NO ELIGIBLE CONFIGURATION, 0 actually made); on the 26 served prompts −91.3% estimated energy vs Baseline A; on the 20 LLM-routed prompts −88.7% vs A and −88.6% vs B (almost all from the config lever); benchmark-quality proxy −15.2 pts on average, worst −27.0 (within the policy gaps).
