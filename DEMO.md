# Demo script (about 4 min) — every number verified on the CSV, snapshot 2026-11-18, Long

**Manager → GreenProof**
1. GPT-5 (high) → GPT-5 (low), task *agentic* → **PASS**: energy 21.31 → 6.38 Wh (−70.1%), agentic score 59.0 → 55.5.
2. Same switch, task *coding* → **FAIL**: coding 64.0 → 57.5 (−6.5 pts, more than the 5-point limit). *"Greener depends on the task."*
3. Llama 3.1 70B Standard → Latency Optimized, *coding* → **PASS**: 17.09 → 1.59 Wh (−90.7%), identical benchmarks. *"Same model, different deployment, 10× less energy."*
4. Claude 4.5 Sonnet → Claude 4.5 Haiku, *writing* → **FAIL**: energy +14.4% (9.79 → 11.20 Wh). *"The smaller model is not greener."* (The app flags that this difference is smaller than the modelled dispersion.)
5. GPT-5 (low) → Kimi K2 Thinking, *reasoning* → **PASS + WaterTrap**: energy −2.1% (within modelled dispersion), carbon −13.6%, but **water +11.9%** (29.45 → 32.94 mL). Tick "WaterTrap blocks" in the policy → **FAIL**.
6. Same pair at *Extra Long* → **INSUFFICIENT DATA** (no Extra Long data after July 2026; the length is never substituted).

**Manager → ReboundGuard** (after step 1): break-even at **3.34×** usage for energy, carbon *and* water (same host and date, so the three ratios coincide). Set growth to 4× → total energy, carbon and water are each **+19.7%** vs today.

**Employee**
7. `125 x 8` → LOCAL, answer 1000, 0 LLM calls.
8. `Draft a short email confirming Tuesday's meeting` → GPT-5 mini (minimal), Short, **SIMULATION**: 0.59 Wh vs **Baseline A** 21.31 Wh (GPT-5 (high), Long) and **Baseline B** 18.44 Wh (GPT-5 (high), Short), all on 2026-11-18 (aligned). Split: length part 2.87 Wh, config part 17.85 Wh. Send it again → **LLM / SIMULATION again**: placeholders are never cached; CACHE only serves real LIVE answers.
9. `Write a Python function that parses ISO dates and handles edge cases` → **NO ELIGIBLE CONFIGURATION**, 0 LLM calls, no fallback: every approved config close enough in quality breaks the 30 s latency limit.

**Policy loop**
10. Manager raises the latency limit to 90 s → Save (v2) → Employee re-sends step 9 → **GPT-5 mini (high)**, Medium: 10.60 Wh vs Baseline A 21.31 Wh (−50.3%) and Baseline B 21.72 Wh (−51.2%). Length part −0.41 Wh (on this date GPT-5 (high) Medium uses slightly *more* than Long), config part 11.13 Wh.
11. Manager → Usage tab: requests, LLM calls avoided, Wh / g avoided.

Close with `eval/results.md` (**SIMULATION**, dataset estimates, 30 dev prompts): EcoMind would make 22 LLM calls instead of 30 (6 LOCAL, 2 NO ELIGIBLE CONFIGURATION, 0 actually made); on the 28 served prompts −92.1% estimated energy vs Baseline A; on the 22 LLM-routed prompts −89.9% vs both A and B (almost all from the config lever); benchmark-quality proxy −15.9 pts on average, worst −27.0 (within the policy gaps).
