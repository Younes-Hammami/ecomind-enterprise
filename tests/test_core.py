import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ecomind.data import _to_num, common_date, load_profiles  # noqa: E402
from ecomind.greenproof import FAIL, INSUFFICIENT, PASS, evaluate_switch, rebound, rebound_all  # noqa: E402
from ecomind import llm  # noqa: E402
from ecomind.llm import live_match  # noqa: E402
from ecomind.llm import load_dotenv as real_load_dotenv  # unpatched, for the loader test  # noqa: E402
from ecomind.policy import Policy  # noqa: E402
from ecomind import router  # noqa: E402
from ecomind.router import NO_ELIGIBLE, Cache, route_request  # noqa: E402


# The pre-Grok GPT-5 policy: still used to test router logic on known dataset cases.
GPT = ["GPT-5 (minimal)", "GPT-5 (low)", "GPT-5 (medium)", "GPT-5 (high)", "GPT-5 mini (minimal)",
       "GPT-5 mini (medium)", "GPT-5 mini (high)", "GPT-5 nano (minimal)", "GPT-5 nano (medium)"]


@pytest.fixture(autouse=True)
def no_real_api_calls(monkeypatch):
    """Tests never use a real key from .env (no network, no cost). Tests that need LIVE stub it."""
    monkeypatch.setattr(llm, "load_dotenv", lambda *a, **k: None)
    for k in ("GEMINI_API_KEY", "XAI_API_KEY", "OPENAI_API_KEY"):
        monkeypatch.delenv(k, raising=False)


@pytest.fixture(scope="module")
def df():
    return load_profiles()


# ---------- data
def test_parsing_keeps_missing_as_unknown():
    s = _to_num(pd.Series(["76%", "--", "−11", "1,079"]))
    assert s[0] == 76 and np.isnan(s[1]) and s[2] == -11 and s[3] == 1079


def test_no_duplicate_keys(df):
    assert not df.duplicated(["date", "config", "length"]).any()


def test_common_date_never_substitutes_length(df):
    # Extra Long stops in July 2026 -> nothing within 7 days of the last snapshot
    d, _ = common_date(df, ["GPT-5 (high)", "GPT-5 (low)"], "Extra Long", "2026-11-18", 7)
    assert d is None


def test_common_date_fallback_within_7_days():
    toy = pd.DataFrame({"date": pd.to_datetime(["2026-01-01", "2026-01-01", "2026-01-05"]),
                        "config": ["A", "B", "A"], "length": ["Long"] * 3})
    d, gap = common_date(toy, ["A", "B"], "Long", "2026-01-06", 7)
    assert str(d.date()) == "2026-01-01" and gap == 5
    assert common_date(toy, ["A", "B"], "Long", "2026-01-20", 7) == (None, None)


# ---------- GreenProof / WaterTrap / ReboundGuard (verified CSV cases, 2026-11-18, Long)
def test_greenproof_is_task_dependent(df):
    p = Policy()
    assert evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Long", p)["status"] == PASS
    assert evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "coding", "Long", p)["status"] == FAIL


def test_deployment_variant_pass(df):
    r = evaluate_switch(df, "Llama 3.1 70B Standard", "Llama 3.1 70B Latency Optimized", "coding", "Long", Policy())
    assert r["status"] == PASS and r["metrics"].set_index("metric").loc["energy", "change_%"] < -85


def test_insufficient_when_no_length(df):
    r = evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Extra Long", Policy())
    assert r["status"] == INSUFFICIENT


def test_missing_benchmark_is_insufficient_not_zero():
    base = {"date": pd.Timestamp("2026-01-01"), "length": "Long", "ttft_s": 1.0, "q_index": 40.0,
            "energy_wh": 2.0, "energy_std": .1, "carbon_g": 1.0, "carbon_std": .1, "water_ml": 5.0, "water_std": .1}
    toy = pd.DataFrame([{**base, "config": "A", "q_tau2": 50.0, "q_terminal": 30.0},
                        {**base, "config": "B", "q_tau2": 60.0, "q_terminal": np.nan, "energy_wh": 1.0}])
    assert evaluate_switch(toy, "A", "B", "agentic", "Long", Policy())["status"] == INSUFFICIENT


def test_watertrap_kimi_case(df):
    r = evaluate_switch(df, "GPT-5 (low)", "Kimi K2 Thinking", "reasoning", "Long", Policy())
    assert any(a.startswith("water rises") for a in r["tradeoffs"])
    assert evaluate_switch(df, "GPT-5 (low)", "Kimi K2 Thinking", "reasoning", "Long",
                           Policy(block_on_tradeoff=True))["status"] == FAIL


def test_rebound_break_even():
    rb = rebound(21.31, 6.38, 1000)
    assert rb["break_even_factor"] == pytest.approx(21.31 / 6.38)
    assert rb["break_even_volume"] == pytest.approx(1000 * 21.31 / 6.38)


# ---------- Employee routing
def test_local_route_makes_no_llm_call(df):
    r = route_request("125 x 8", Policy(), df, Cache())
    assert r.route == "LOCAL" and r.answer == "1000" and r.llm_calls == 0 and r.estimate is None


def test_unsafe_expression_is_not_evaluated(df):
    r = route_request("__import__('os').system('ls')", Policy(), df, Cache())
    assert r.route != "LOCAL"


def test_simulation_is_never_cached(df):
    c, p = Cache(), Policy(allowed_configs=GPT, live_mode=False)
    r1 = route_request("Explain why the sky is blue", p, df, c)
    r2 = route_request("explain why  the sky is blue", p, df, c)
    assert r1.execution == r2.execution == "SIMULATION" and r2.route == "LLM"


def test_repeat_hits_cache(df, monkeypatch):
    """Only a real LIVE answer is cached; the repeat costs 0 LLM calls (LIVE call stubbed, no network)."""
    calls = []
    monkeypatch.setattr(router, "live_available", lambda *a: True)
    monkeypatch.setattr(router, "call_live", lambda ep, prompt, n: calls.append(ep) or
                        {"text": "Rayleigh scattering.", "completion_tokens": 10, "reasoning_tokens": 0})
    c, p = Cache(), Policy(allowed_configs=GPT, live_mode=True)
    r1 = route_request("Explain why the sky is blue", p, df, c)
    r2 = route_request("explain why  the sky is blue", p, df, c)
    assert r1.execution == "LIVE" and r1.llm_calls == 1
    assert r2.route == "CACHE" and r2.llm_calls == 0 and r2.answer == "Rayleigh scattering." and len(calls) == 1


def test_local_runs_before_cache(df):
    c, p = Cache(), Policy()
    c._d[Cache.key("125 x 8", p)] = {"t": 1e18, "answer": "stale", "config": "X", "execution": "LIVE"}
    assert route_request("125 x 8", p, df, c).route == "LOCAL"


def test_policy_change_changes_route(df):
    q = "Write a Python function that parses ISO dates and handles edge cases"
    r0 = route_request(q, Policy(allowed_configs=GPT, max_ttft_s=30), df, Cache())
    assert r0.route == NO_ELIGIBLE and r0.config is None and r0.llm_calls == 0 and r0.estimate is None
    r = route_request(q, Policy(allowed_configs=GPT, max_ttft_s=90), df, Cache())
    assert r.route == "LLM" and r.config == "GPT-5 mini (high)"


def test_never_uses_unapproved_config(df):
    q = "Write a Python function that parses ISO dates and handles edge cases"
    p = Policy(max_ttft_s=1000, allowed_configs=["GPT-5 nano (minimal)"])  # far below the quality floor
    r = route_request(q, p, df, Cache())
    assert r.route == NO_ELIGIBLE and r.config is None
    for cfg in ("GPT-5 mini (minimal)", "GPT-5 (low)"):
        r = route_request("Draft a short email confirming Tuesday's meeting", Policy(allowed_configs=[cfg]), df, Cache())
        assert r.config == cfg


def test_baselines_a_b_aligned_and_split(df):
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(), df, Cache())
    al = r.alignment
    assert al["aligned"] and al["date_A"] == al["date_B"] == al["date_estimate"] == r.date_used
    assert al["length_A"] == "Long" and al["length_B"] == al["length_chosen"] == r.length == "Short"
    assert al["baseline_config"] == "GPT-5 (high)" and al["chosen_config"] == r.config
    for m, s in r.savings.items():
        assert s["vs_A"] == pytest.approx(s["length_part"] + s["config_part"])
        assert s["vs_B"] == pytest.approx(r.baseline_b[m]["mean"] - r.estimate[m]["mean"])


def test_rebound_all_metrics(df):
    gp = evaluate_switch(df, "GPT-5 (high)", "GPT-5 (low)", "agentic", "Long", Policy())
    ra = rebound_all(gp["metrics"], 1000, 4.0).set_index("metric")
    assert set(ra.index) == {"energy", "carbon", "water"}
    for m in ra.index:
        x = ra.loc[m]
        assert x.break_even_factor == pytest.approx(x.per_request_now / x.per_request_after)
        assert x.rebound == (4.0 > x.break_even_factor)


# ---------- LIVE vs SIMULATION
def test_live_match_requires_api_id_and_effort(df):
    assert live_match(df, "GPT-5 (low)").items() >= {"provider": "openai", "model": "gpt-5-2025-08-07",
                                                     "reasoning_effort": "low", "proxy": False}.items()
    assert live_match(df, "Kimi K2 Thinking") is None
    assert live_match(df, "GPT-5.1 (high)") is None          # gpt-5.1-2025-11-13 is not whitelisted


def test_grok_live_match(df):
    assert live_match(df, "Grok 3 mini Reasoning (high)").items() >= {
        "provider": "xai", "model": "grok-3-mini-beta", "reasoning_effort": "high"}.items()
    assert live_match(df, "Grok 3 mini Reasoning (high) Fast")["model"] == "grok-3-mini-fast-beta"
    assert live_match(df, "Grok 4").items() >= {"provider": "xai", "model": "grok-4-0709",
                                                "reasoning_effort": None}.items()
    assert live_match(df, "Grok 3 Fast")["reasoning_effort"] is None
    assert not live_match(df, "Grok 4")["proxy"]


def test_gemini_proxy_is_declared(df):
    ep = live_match(df, "Gemini 2.5 Pro (AI Studio)")
    assert ep["proxy"] and ep["provider"] == "gemini" and ep["dataset_api_id"] == "gemini-2.5-pro"
    assert live_match(df, "Gemini 2.5 Flash (Vertex)")["model"] == "gemini-3.5-flash-lite"
    for c in Policy().allowed_configs:                       # default policy = Gemini, all callable
        assert live_match(df, c)["provider"] == "gemini"


def test_default_policy_serves_gemini(df):
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(live_mode=False), df, Cache())
    assert r.route == "LLM" and r.config.startswith("Gemini") and r.baseline is not None
    assert r.execution == "SIMULATION" and not r.proxy and r.answered_by is None


def test_proxy_receipt_says_not_attributable(df, monkeypatch):
    monkeypatch.setattr(router, "live_available", lambda *a: True)
    monkeypatch.setattr(router, "call_live", lambda ep, p, n: {"text": "Hi", "completion_tokens": 5,
                                                               "reasoning_tokens": 0})
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(), df, Cache())
    assert r.execution == "LIVE" and r.proxy and r.answered_by.startswith("gemini-3")
    assert "PROXY" in r.footprint_basis and "NOT attributable" in r.footprint_basis


def test_live_error_claims_no_answer(df, monkeypatch):
    def boom(*a):
        raise RuntimeError("network down")
    monkeypatch.setattr(router, "live_available", lambda *a: True)
    monkeypatch.setattr(router, "call_live", boom)
    c = Cache()
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(), df, c)
    assert r.execution == "LIVE ERROR" and "failed" in r.answer and not c._d


def test_accounts(monkeypatch):
    from ecomind import auth
    monkeypatch.setattr(auth, "load_dotenv", lambda *a, **k: None)
    monkeypatch.delenv("ECOMIND_MANAGER_PASSWORD", raising=False)
    monkeypatch.setenv("ECOMIND_EMPLOYEE_PASSWORD", "s3cret")
    assert auth.login("manager", "manager-demo") == "AI Manager"        # demo fallback
    assert auth.login("Employee ", "s3cret") == "Employee"
    assert auth.login("employee", "employee-demo") is None              # demo disabled once set
    assert auth.login("manager", "wrong") is None and auth.login("admin", "x") is None
    assert auth.demo_accounts() == ["manager"]


def test_no_key_means_simulation(df, monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("XAI_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.setattr(llm, "load_dotenv", lambda *a, **k: None)   # ignore a local .env
    r = route_request("Draft a short email confirming Tuesday's meeting", Policy(live_mode=True), df, Cache())
    assert r.execution == "SIMULATION" and r.llm_calls == 0


def test_unknown_latency_is_not_eligible(df):
    q = "Draft a short email confirming Tuesday's meeting"
    chosen = route_request(q, Policy(), df, Cache()).config
    toy = df.copy()
    toy.loc[toy.config == chosen, "ttft_s"] = np.nan
    r = route_request(q, Policy(), toy, Cache())
    assert r.config != chosen
    assert any(c["config"] == chosen and c["reason"] == "latency unknown" for c in r.candidates)


def test_dotenv_loader_never_overrides(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("# comment\nECOMIND_TEST_A=from_file\nECOMIND_TEST_B='quoted'\n")
    monkeypatch.setenv("ECOMIND_TEST_A", "already_set")
    monkeypatch.delenv("ECOMIND_TEST_B", raising=False)
    real_load_dotenv(f)
    import os
    assert os.environ["ECOMIND_TEST_A"] == "already_set" and os.environ["ECOMIND_TEST_B"] == "quoted"
    monkeypatch.delenv("ECOMIND_TEST_B")
