# Demo recording script (about 4 minutes)

> **The demo video exists:** [demo/EcoMind_demo_FR.mp4](demo/EcoMind_demo_FR.mp4). It is 64 seconds, in French, with narration in a synthetic Windows French voice (Microsoft Hortense), recorded LIVE from the current app (Gemini policy, two accounts, simple Employee view); API waiting time was cut in editing. This file is the longer screen-by-screen script (about 4 minutes), for a manual recording with your own voice if you want one. Every number below is verified in [DEMO.md](DEMO.md). With a key the Employee gets real Gemini answers (proxy footprints); without one, the answers are **SIMULATION** (no API call). The figures are the same in both modes.

## Before recording
```powershell
.venv\Scripts\Activate.ps1
Remove-Item data\policy.json -ErrorAction SilentlyContinue   # start from the default policy (v1)
streamlit run app/streamlit_app.py
```
- Browser at 100% zoom, window about 1600×900, wide layout.
- With `GEMINI_API_KEY` in `.env` the sidebar shows **Mode: LIVE (real Gemini answers)**; without it, **Mode: SIMULATION**. The figures below are the same in both modes. Set both passwords in `.env`, then sign in as `manager` (sidebar: **Policy v1 · objective: energy · baseline: GPT-5 (high) (Long)**).

## Screen 1: Title (0:00–0:15)
Show the slide deck title (`slides/EcoMind_Enterprise_MindShift3.pptx`, slide 1), or the app's sidebar.
> "EcoMind Enterprise: the right AI, only when needed. Two roles, one shared policy, every number from the organisers' dataset."

## Screen 2: Manager → GreenProof (0:15–1:30)
Signed in as **manager**, tab **GreenProof**. Reference date = 2026-11-18, length = **Long**. For each line, pick the configs and task, then click **Run GreenProof**:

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
**Sign out**, then sign in as `employee`. The screen is just a request box: point out that the employee sees no numbers unless they open *Details*.
1. Type `125 x 8` → **Send** → answer **1000**, "⚡ Answered instantly on our side, without any AI." (LOCAL, 0 LLM calls).
2. Type `Draft a short email confirming Tuesday's meeting` → **Send**.
   - LIVE: a real email, then "🌱 Answered by gemini-3.5-flash-lite · routed as Gemini 2.5 Flash (Vertex): about 92% less energy than the company default (proxy estimate)". Without a key: a **SIMULATION** notice.
   - Open **Details (EcoReceipt)**: energy **1.80 Wh** vs Baseline A **21.31 Wh** (GPT-5 (high), Long) and Baseline B **18.44 Wh** (GPT-5 (high), Short), snapshot 2026-11-18, ✅ aligned; length part 2.87 Wh, config part 16.63 Wh. Point at the *Footprint basis* line: PROXY, not attributable to the model that answered.
3. **Send** the same email again → LIVE: "♻️ answer reused, no new AI call" (CACHE, 0 calls). Without a key: SIMULATION again (placeholders are never cached).
4. Type `Write a Python function that parses ISO dates and handles edge cases` → **Gemini 2.5 Pro (AI Studio)**, Medium, 1.81 Wh. In *Details*, the candidate table shows Flash at 54.5 < quality floor 59.0, so only Pro qualifies.
   > "The right AI: the hard coding task gets the stronger model."
5. Type `Automate a weekly workflow that exports sales data and emails a summary` → "No approved AI can answer this within your company's rules" (**NO ELIGIBLE CONFIGURATION**, 0 LLM calls, no fallback).

## Screen 5: Policy loop (2:50–3:30)
1. Sign out → `manager` → **Company policy** → *Allowed gap — high* = **10** → **Save policy**. Show the sidebar version going up.
2. Sign out → `employee` → send the ISO-date prompt again → now **Gemini 2.5 Flash (Vertex)**, Medium: **1.61 Wh** (−92.5% vs Baseline A) instead of 1.81 Wh.

> "The Manager's policy change changed the very next employee route."

## Screen 6: Usage (3:30–3:45)
Sign out → `manager` → tab **Usage**: requests, LLM calls avoided, Wh / g avoided.

## Screen 7: Results and limits (3:45–4:00)
Show slide 9 (or `eval/results.md`). Say the labels out loud:
> "SIMULATION, dataset estimates: 22 LLM calls instead of 30, −93.8% estimated energy vs Baseline A on the 28 served dev prompts, benchmark-quality proxy −14.5 points on average. Footprints are inferred, not measured, and LLM answer quality was not measured without LIVE answers."

## After recording
- Restore the default policy: `Remove-Item data\policy.json`. Clear the usage log if you want: `Remove-Item data\usage_log.jsonl`.
- Do not show `.env` or any API key on screen.
