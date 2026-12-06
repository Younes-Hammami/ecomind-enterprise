# Demo script (about 4 min) — every number verified on the CSV, snapshot 2026-11-18, Long

**Manager → GreenProof**
1. GPT-5 (high) → GPT-5 (low), task *agentic* → **PASS**: energy 21.31 → 6.38 Wh (−70.1%), agentic score 59.0 → 55.5.
2. Same switch, task *coding* → **FAIL**: coding 64.0 → 57.5 (−6.5 pts, more than the 5-point limit). *"Greener depends on the task."*
3. Llama 3.1 70B Standard → Latency Optimized, *coding* → **PASS**: 17.09 → 1.59 Wh (−90.7%), identical benchmarks. *"Same model, different deployment, 10× less energy."*
4. Claude 4.5 Sonnet → Claude 4.5 Haiku, *writing* → **FAIL**: energy +14.4% (9.79 → 11.20 Wh). *"The smaller model is not greener."*
5. GPT-5 (low) → Kimi K2 Thinking, *reasoning* → **PASS + WaterTrap**: energy −2.1%, carbon −13.6%, but **water +11.9%**. Tick "WaterTrap blocks" in the policy → **FAIL**.
6. Same pair at *Extra Long* → **INSUFFICIENT DATA** (no Extra Long data after July 2026; the length is never substituted).

**Manager → ReboundGuard** (after step 1): break-even at **3.34×** usage. Set growth to 4× → total energy is higher than today.

**Employee**
7. `125 x 8` → LOCAL, answer 1000, 0 LLM calls.
8. `Draft a short email confirming Tuesday's meeting` → GPT-5 mini (minimal), 0.59 Wh vs 21.31 Wh baseline. Send it again → **CACHE**.
9. `Write a Python function that parses ISO dates and handles edge cases` → **ESCALATE** to GPT-5 (high): every config close enough in quality breaks the 30 s latency limit.

**Policy loop**
10. Manager raises the latency limit to 90 s → Save (v2) → Employee re-sends step 9 → **GPT-5 mini (high)**, 10.60 vs 21.31 Wh (−50%).
11. Manager → Usage tab: requests, LLM calls avoided, Wh / g avoided.

Close with `eval/results.md`: 22 LLM calls instead of 30, −86% estimated energy vs baseline, quality proxy −14 pts on average (within the policy gaps).
