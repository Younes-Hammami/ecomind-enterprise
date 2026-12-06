"""The single shared company policy: written by the Manager, read by the Employee router."""
from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .data import ROOT

POLICY_PATH = ROOT / "data" / "policy.json"

# Which benchmarks define quality for each task category (missing = unknown, never 0).
TASK_BENCHMARKS = {
    "coding": ["q_livecodebench", "q_scicode"],
    "reasoning": ["q_gpqa", "q_hle"],
    "writing": ["q_ifbench"],
    "long_context": ["q_lcr"],
    "agentic": ["q_tau2", "q_terminal"],
    "math": ["q_aime25"],
    "general": ["q_index"],
}


@dataclass
class Policy:
    version: int = 1
    baseline_config: str = "GPT-5 (high)"          # what the company uses today for everything
    baseline_length: str = "Long"                  # no length control today
    # Approved models: the xAI Grok configs that have dataset rows on the latest snapshot
    allowed_configs: list[str] = field(default_factory=lambda: [
        "Grok 3 mini Reasoning (high)", "Grok 3 mini Reasoning (high) Fast", "Grok 3 Fast", "Grok 4"])
    objective: str = "energy"                      # energy | carbon | water
    max_quality_drop: float = 5.0                  # GreenProof: points on the task benchmarks
    # Router: allowed task-quality gap vs baseline, by estimated difficulty
    quality_gap_by_difficulty: dict = field(default_factory=lambda: {"low": 30.0, "medium": 15.0, "high": 5.0})
    max_ttft_s: float = 45.0                       # latency SLA (time to first token); 45 s so Grok 3 mini
                                                   # (33-40 s at Medium length in the dataset) can serve
    block_on_tradeoff: bool = False                # WaterTrap: FAIL instead of WARN
    reference_date: str = "latest"                 # or "YYYY-MM-DD"
    max_gap_days: int = 7
    cache_ttl_hours: int = 24
    live_mode: bool = True                         # call the real API when a defensible match exists
                                                   # AND a key is set (XAI_API_KEY); otherwise SIMULATION


def load_policy(path: Path = POLICY_PATH) -> Policy:
    if path.exists():
        return Policy(**json.loads(path.read_text()))
    return Policy()


def save_policy(p: Policy, path: Path = POLICY_PATH) -> Policy:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(asdict(p), indent=2))
    return p
