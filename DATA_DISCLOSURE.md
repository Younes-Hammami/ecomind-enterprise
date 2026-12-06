# Data disclosure

This lists only the sources actually used by EcoMind Enterprise.

## 1. Organisers' dataset (the only source of benchmarks and footprints)
- **File:** `master_environmental_dataset.csv`, provided by the MindShift 3.0 organisers.
- **Not redistributed:** the raw CSV is gitignored (`data/raw/`) and must be obtained from the organisers.
- **Version fingerprint:** SHA-256, size and row counts of the exact file used are in [data/DATASET_VERSION.md](data/DATASET_VERSION.md).
- **Derived file committed:** `data/processed/profiles.parquet`. It holds the cleaned subset of columns used by the app, one row per date × config × output length. *Check with the organisers that sharing this derived file publicly is allowed; if not, remove it from the repository and rebuild it locally with `python -m src.ecomind.data`.*
- **Columns used:**
  - `SnapshotDate`, `Model`, `API ID`, `Company`, `Size`, `Hardware`, `Host`, `length`, `Query Length`.
  - Benchmarks: Artificial Analysis Intelligence Index, LiveCodeBench, SciCode, GPQA Diamond, Humanity's Last Exam, IFBench, AA-LCR, AIME 2025, τ²-Bench Telecom, Terminal-Bench Hard.
  - Operations and footprint: `First AnswerToken (s)`, `MedianTokens/s`, `PUE`, `CIF`, `WUE (Site)`, `WUE (Source)`, and Mean / Std Combined Energy (Wh), Carbon (gCO2e), Water (Site & Source, mL).
- **Columns deliberately not used:** all projection and "equivalent" columns (1B / 50B / 100B prompts, flights, cars, households, pools…). The 100B columns are 10× instead of 100× before 2026-10-20.
- **Cleaning:** see the *Dataset usage* section of the README. Missing values stay unknown (never 0).
- All footprints shown by EcoMind are the dataset's **modelled estimates (inferred, not measured)**.

## 2. Evaluation prompts
- `eval/prompts.csv`: 30 synthetic prompts with labels (route, task), written by the team. The `expected_answer` column holds hand-computed results for the 6 deterministic prompts only.
- `eval/independent_prompts.csv`: prompts with labels, written by Younes Hammami and Yasmine Affes and kept as a separate held-out set. It is not used to tune the rules, and its labels are never changed to match the router's output. It is not externally labelled: the same team wrote the routing rules.
- No personal or customer data is used. The cache stores a hash of the prompt, not the prompt text.

## 3. External APIs
- **Google Gemini API** (default; via its OpenAI-compatible endpoint), and **xAI** / **OpenAI** only if the Manager approves those configs: used only in LIVE mode with the team's own key. Prompts typed in LIVE mode are sent to Google. **No evaluation result in this repository uses a LIVE call**; all reported results are SIMULATION. About 20 real Gemini calls were made on 2026-12-06 (exact count not logged), only for functional checks and for recording the demo video; none is used in an evaluation figure.
- **Gemini proxy**: the dataset's Gemini 2.5 models are no longer served to new API keys, so current Gemini models answer. Their footprint is shown as the Gemini 2.5 dataset estimate, labelled PROXY and not attributable to the model that answered.

## 4. Software and tools
- Python libraries listed in `requirements.txt` (pandas, numpy, pyarrow, streamlit, pytest, tabulate, optional openai — the `openai` client also calls the OpenAI-compatible Gemini and xAI APIs). The presentation (`presentation/`) is a standalone HTML file, exported to PDF with Playwright, outside the app.
- An AI coding assistant (Claude Code) was used to implement and test changes, and to draft the documentation and slides. All reported figures come from scripts run on the dataset.

No other dataset, benchmark source or web data was used.
