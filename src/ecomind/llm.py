"""Execution adapter with a strict LIVE / SIMULATION split.

A footprint is attributed to a LIVE call only when the called endpoint is a defensible
match for a dataset config: the SAME API ID as the dataset row (e.g. grok-3-mini-beta,
gpt-5-2025-08-07) AND the same reasoning effort.

PROXY endpoints are the one declared exception: Google no longer serves the dataset's
Gemini 2.5 models to new API keys, so a Gemini 2.5 config is answered by a current Gemini
model. The routing decision still uses the Gemini 2.5 dataset row, and the receipt says the
footprint is a proxy estimate for the dataset model, NOT attributable to the model that answered.
"""
from __future__ import annotations

import os
import re
from pathlib import Path

import pandas as pd

from .data import ROOT

EFFORT = re.compile(r"\((minimal|low|medium|high)\)")
BASE_URLS = {"xai": "https://api.x.ai/v1", "gemini": "https://generativelanguage.googleapis.com/v1beta/openai/"}
PROVIDERS = {"gemini": "GEMINI_API_KEY", "xai": "XAI_API_KEY", "openai": "OPENAI_API_KEY"}

# Only these API IDs may carry a dataset footprint onto a LIVE call.
# effort=True: the config name must carry a reasoning effort, sent as `reasoning_effort`.
# effort=False: the model takes no effort parameter (non-reasoning, or fixed reasoning),
#               so the config name must NOT carry one.
# (e.g. gpt-5.1-2025-11-13 is NOT whitelisted)
LIVE_API_IDS = {
    "grok-3-mini-beta": {"provider": "xai", "effort": True},
    "grok-3-mini-fast-beta": {"provider": "xai", "effort": True},
    "grok-3-fast-beta": {"provider": "xai", "effort": False},
    "grok-4-0709": {"provider": "xai", "effort": False},
    "gpt-5-2025-08-07": {"provider": "openai", "effort": True},
    "gpt-5-mini-2025-08-07": {"provider": "openai", "effort": True},
    "gpt-5-nano-2025-08-07": {"provider": "openai", "effort": True},
}

# Dataset API ID -> current model that answers instead (footprint = proxy, not attributable).
PROXY_API_IDS = {
    "gemini-2.5-pro": {"provider": "gemini", "model": "gemini-3.8-flash"},
    "google/gemini-2.5-flash": {"provider": "gemini", "model": "gemini-3.5-flash-lite"},
}


def live_match(df: pd.DataFrame, config: str) -> dict | None:
    """Return the live endpoint for a dataset config, or None if no defensible match."""
    ids = df.loc[df.config == config, "api_id"].unique()
    if len(ids) != 1:
        return None
    api_id, m = str(ids[0]), EFFORT.search(config)
    if api_id in PROXY_API_IDS and not m:
        px = PROXY_API_IDS[api_id]
        return {"provider": px["provider"], "model": px["model"], "reasoning_effort": None,
                "proxy": True, "dataset_api_id": api_id}
    if api_id not in LIVE_API_IDS:
        return None
    spec = LIVE_API_IDS[api_id]
    if spec["effort"] != bool(m):
        return None
    return {"provider": spec["provider"], "model": api_id, "reasoning_effort": m.group(1) if m else None,
            "proxy": False, "dataset_api_id": api_id}


def load_dotenv(path: Path = ROOT / ".env") -> None:
    """Read KEY=VALUE lines from .env into the environment (never overrides, never prints)."""
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        k, sep, v = line.strip().partition("=")
        if sep and k and not k.startswith("#"):
            os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def live_available(provider: str | None = None) -> bool:
    """True if a key is set for `provider` (or for any provider when None)."""
    load_dotenv()
    names = [PROVIDERS[provider]] if provider else list(PROVIDERS.values())
    if not any(os.getenv(n) for n in names):
        return False
    try:
        import openai  # noqa: F401  (xAI and Gemini expose OpenAI-compatible APIs)
        return True
    except ImportError:
        return False


def _client(provider: str):
    from openai import OpenAI
    if provider in BASE_URLS:
        return OpenAI(api_key=os.environ[PROVIDERS[provider]], base_url=BASE_URLS[provider])
    return OpenAI(api_key=os.environ["OPENAI_API_KEY"])


def call_live(endpoint: dict, prompt: str, length_tokens: int) -> dict:
    """One real API call. Length is requested via instruction (a hard token cap would also
    cut the hidden reasoning tokens)."""
    kw = {"reasoning_effort": endpoint["reasoning_effort"]} if endpoint.get("reasoning_effort") else {}
    resp = _client(endpoint["provider"]).chat.completions.create(
        model=endpoint["model"], **kw,
        messages=[{"role": "system", "content": f"Answer in at most about {int(length_tokens * 0.75)} words."},
                  {"role": "user", "content": prompt}])
    u = resp.usage
    return {"text": resp.choices[0].message.content,
            "completion_tokens": getattr(u, "completion_tokens", None),
            "reasoning_tokens": getattr(getattr(u, "completion_tokens_details", None), "reasoning_tokens", None)}
