# Demo recording script (about 4 minutes)

> **The demo video exists:** [demo/EcoMind_demo_FR.mp4](demo/EcoMind_demo_FR.mp4). It is about 1 minute, in French, with narration in a synthetic Windows French voice (Microsoft Hortense), recorded from the running app in SIMULATION mode. This file is the longer screen-by-screen script (about 4 minutes), for a manual recording with your own voice if you want one. Every number below is verified in [DEMO.md](DEMO.md). All Employee answers are **SIMULATION** (no API call).

## Before recording
```powershell
.venv\Scripts\Activate.ps1
Remove-Item data\policy.json -ErrorAction SilentlyContinue   # start from the default policy (v1)
streamlit run app/streamlit_app.py
```
- Browser at 100% zoom, window about 1600×900, wide layout.
- The sidebar should show **Policy v1 · objective: energy · baseline: GPT-5 (high) (Long)** and **Execution: SIMULATION**.

## Screen 1: Title (0:00–0:15)
Show the slide deck title (`slides/EcoMind_Enterprise_MindShift3.pptx`, slide 1), or the app's sidebar.
> "EcoMind Enterprise: the right AI, only when needed. Two roles, one shared policy, every number from the organisers' dataset."

## Screen 2: Manager → GreenProof (0:15–1:30)
Role = **AI Manager**, tab **GreenProof**. Reference date = 2026-11-18, length = **Long**. For each line, pick the configs and task, then click **Run GreenProof**:

| # | Current → Candidate | Task | Expected on screen |
|---|---|---|---|
| 1 | GPT-5 (high) → GPT-5 (low) | agentic | **PASS**, energy 21.31 → 6.38 Wh (−70.1%), agentic 59.0 → 55.5 |
| 2 | same | coding | **FAIL**, coding 64.0 → 57.5 (−6.5 pts > 5) |
| 3 | Llama 3.1 70B Standard → Llama 3.1 70B Latency Optimized | coding | **PASS**, 17.09 → 1.59 Wh (−90.7%) |
| 4 | Claude 4.5 Sonnet → Claude 4.5 Haiku | writing | **FAIL**, energy +14.4% (9.79 → 11.20 Wh) |
| 5 | GPT-5 (low) → Kimi K2 Thinking | reasoning | **PASS** + WaterTrap warning: water +11.9% (29.45 → 32.94 mL) while energy and carbon fall |
| 6 | same, length **Extra Long** | reasoning | **INSUFFICIENT DATA** (length never substituted) |

For step 5, also show the blocking mode:
1. Tab **Company policy** → tick *WaterTrap blocks switches* → **Save policy**.
2. Back to GreenProof → **Run GreenProof** → **FAIL**.
3. Untick it again → **Save policy**. The sidebar version goes up each time you save; that is expected.

## Screen 3: Manager → ReboundGuard (1:30–2:00)
Run step 1 again (GPT-5 (high) → GPT-5 (low), agentic, Long). Then open tab **ReboundGuard**:
- *Break-even growth factor* **3.34×**.
- Move the growth slider to **4** → the table shows energy, carbon and water each at **+19.7%**, with three red "Rebound" alerts.

> "A 70% cheaper request is not a 70% saving if usage more than triples."

## Screen 4: Employee → LOCAL and LLM (2:00–2:50)
Role = **Employee**.
1. Type `125 x 8` → **Send** → Route **LOCAL**, answer **1000**, LLM calls **0**.
2. Pick the example `Draft a short email confirming Tuesday's meeting` → **Send**.
   - Route **LLM**, Execution **SIMULATION**, config **GPT-5 mini (minimal)**.
   - Energy **0.59 Wh** vs Baseline A **21.31 Wh** (GPT-5 (high), Long) and Baseline B **18.44 Wh** (GPT-5 (high), Short), snapshot 2026-11-18, ✅ aligned.
   - Point at the savings split: length part 2.87 Wh, config part 17.85 Wh.
3. **Send** the same email again → still **LLM / SIMULATION**.
   > "Simulated placeholders are never cached; CACHE only serves real LIVE answers."
4. Pick `Write a Python function that parses ISO dates and handles edge cases` → **Send** → **NO ELIGIBLE CONFIGURATION**, 0 LLM calls, no fallback. Open *Why this configuration?* to show that the configs close enough in quality all break the 30 s latency SLA.

## Screen 5: Policy loop (2:50–3:30)
1. Role = **AI Manager** → **Company policy** → *Latency SLA* = **90** → **Save policy**. Show the sidebar version going up.
2. Role = **Employee** → send the ISO-date prompt again → **GPT-5 mini (high)**, Medium: **10.60 Wh** vs Baseline A 21.31 Wh (−50.3%) and Baseline B 21.72 Wh (−51.2%).

> "The Manager's policy change changed the very next employee route."

## Screen 6: Usage (3:30–3:45)
Role = **AI Manager** → tab **Usage**: requests, LLM calls avoided, Wh / g avoided in this session.

## Screen 7: Results and limits (3:45–4:00)
Show slide 9 (or `eval/results.md`). Say the labels out loud:
> "SIMULATION, dataset estimates: 22 LLM calls instead of 30, −92.1% estimated energy vs Baseline A on the 28 served dev prompts, benchmark-quality proxy −15.9 points on average. Footprints are inferred, not measured, and LLM answer quality was not measured without LIVE answers."

## After recording
- Restore the default policy: `Remove-Item data\policy.json`.
- Do not show `.env` or any API key on screen.
