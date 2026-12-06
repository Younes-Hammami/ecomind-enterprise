"""Execution adapter with a strict LIVE / SIMULATION split.

A footprint is attributed to a LIVE call only when the called endpoint is a defensible
match for a dataset config: same dated API ID (e.g. gpt-5-2025-08-07) AND same reasoning
effort. Anything else is either SIMULATION (no call made) or 'not attributable'.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pandas as pd

from .data import ROOT

EFFORT = re.compile(r"\((minimal|low|medium|high)\)\s*$")
# Only these exact dated IDs may carry a dataset footprint onto a LIVE call
# (e.g. gpt-5.1-2025-11-13 is NOT one of them).
LIVE_API_IDS = {"gpt-5-2025-08-07", "gpt-5-mini-2025-08-07", "gpt-5-nano-2025-08-07"}


def live_match(df: pd.DataFrame, config: str) -> dict | None:
    """Return the live endpoint for a dataset config, or None if no defensible match."""
    m = EFFORT.search(config)
    ids = df.loc[df.config == config, "api_id"].unique()
    if not m or len(ids) != 1 or str(ids[0]) not in LIVE_API_IDS:
        return None
    return {"provider": "openai", "model": str(ids[0]), "reasoning_effort": m.group(1)}


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=VALUE lines from .env into the environment (never overrides, never prints)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        k, sep, v = line.strip().partition("=")
        if sep and k and not k.startswith("#"):
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def live_available() -> bool:
    load_dotenv()
    if not os.getenv("OPENAI_API_KEY"):
        return False
    try:
        import openai  # noqa: F401
        return True
    except ImportError:
        return False


def call_live(endpoint: dict, prompt: str, length_tokens: int) -> dict:
    """One real API call. Length is requested via instruction (a hard token cap would also
    cut the hidden reasoning tokens)."""
    from openai import OpenAI
    client = OpenAI()
    resp = client.chat.completions.create(
        model=endpoint["model"], reasoning_effort=endpoint["reasoning_effort"],
        messages=[{"role": "system", "content": f"Answer in at most about {int(length_tokens * 0.75)} words."},
                  {"role": "user", "content": prompt}])
    u = resp.usage
    return {"text": resp.choices[0].message.content,
            "completion_tokens": getattr(u, "completion_tokens", None),
            "reasoning_tokens": getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None)}
