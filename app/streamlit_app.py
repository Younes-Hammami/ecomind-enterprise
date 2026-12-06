"""EcoMind Enterprise - two roles, one policy, one decision engine.
Run from the repo root:  streamlit run app/streamlit_app.py
"""
import json
import sys
from dataclasses import asdict
from pathlib import Path

import pandas as pd
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ecomind.auth import accounts_without_password, login  # noqa: E402
from ecomind.data import LENGTHS, ROOT, configs, load_profiles  # noqa: E402
from ecomind.greenproof import FAIL, PASS, evaluate_switch, rebound, rebound_all  # noqa: E402
from ecomind.llm import live_available  # noqa: E402
from ecomind.policy import TASK_BENCHMARKS, Policy, load_policy, save_policy  # noqa: E402
from ecomind.router import Cache, route_request  # noqa: E402

st.set_page_config(page_title="EcoMind Enterprise", layout="wide")
df = load_profiles()
ALL = configs(df)
policy = load_policy()
st.session_state.setdefault("cache", Cache())
USAGE = ROOT / "data" / "usage_log.jsonl"   # gitignored; no prompt text is stored
LIVE = policy.live_mode and live_available()

# ----------------------------------------------------------------------------- LOGIN
if "role" not in st.session_state:
    st.title("EcoMind Enterprise")
    st.caption("The right AI, only when needed.")
    with st.form("login"):
        user = st.text_input("Username", placeholder="manager or employee")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button("Sign in", type="primary"):
            role = login(user, pw)
            if role:
                st.session_state.role, st.session_state.user = role, user.strip().lower()
                st.rerun()
            st.error("Wrong username or password.")
    missing = accounts_without_password()
    if missing:
        st.warning("No password set for: " + ", ".join(f"`{u}`" for u in missing) + ". Set "
                   "ECOMIND_MANAGER_PASSWORD / ECOMIND_EMPLOYEE_PASSWORD in .env (see .env.example).")
    st.stop()

role = st.session_state.role
st.sidebar.write(f"Signed in as **{st.session_state.user}** ({role})")
if st.sidebar.button("Sign out"):
    for k in ("role", "user", "last", "gp"):
        st.session_state.pop(k, None)
    st.rerun()
st.sidebar.caption("Mode: " + ("LIVE (real Gemini answers)" if LIVE else "SIMULATION (no API key: no AI is called)"))
if role == "AI Manager":
    st.sidebar.caption(f"Policy v{policy.version} · objective: {policy.objective} · "
                       f"baseline: {policy.baseline_config} ({policy.baseline_length})")
    st.sidebar.caption(f"Dataset: {df.date.min().date()} → {df.date.max().date()}, {df.config.nunique()} configs")

FOOT = ("Footprints are dataset estimates (inferred, not measured). Mean ± Std is modelled dispersion, "
        "not a confidence interval. Local processing and cache energy are not covered by the dataset.")


def fmt_fp(fp):
    return f"{fp['mean']:.2f} ± {fp['std']:.2f} {fp['unit']}"


# ----------------------------------------------------------------------------- MANAGER
if role == "AI Manager":
    st.title("AI Manager")
    t1, t2, t3, t4 = st.tabs(["GreenProof", "ReboundGuard", "Company policy", "Usage"])

    with t1:
        c1, c2, c3, c4 = st.columns(4)
        cur = c1.selectbox("Current configuration", ALL, index=ALL.index("GPT-5 (high)"))
        cand = c2.selectbox("Candidate configuration", ALL, index=ALL.index("GPT-5 (low)"))
        task = c3.selectbox("Task category", list(TASK_BENCHMARKS), index=list(TASK_BENCHMARKS).index("agentic"))
        length = c4.selectbox("Output length", LENGTHS, index=2)
        target = st.date_input("Reference date", value=df.date.max().date(),
                               min_value=df.date.min().date(), max_value=df.date.max().date())
        if st.button("Run GreenProof", type="primary"):
            st.session_state.gp = evaluate_switch(df, cur, cand, task, length, policy, target)
        r = st.session_state.get("gp")
        if r:
            box = st.success if r["status"] == PASS else st.error if r["status"] == FAIL else st.warning
            box(f"**{r['status']}** — {r['current']} → {r['candidate']} · {r['task']} · {r['length']}")
            st.write(r["explanation"])
            for name, ok, txt in r["checks"]:
                st.write(("✅ " if ok else "❌ ") + f"**{name}**: {txt}")
            for m in r.get("missing", []):
                st.write(f"❔ missing evidence — {m}")
            for a in r["tradeoffs"]:
                st.warning(f"WaterTrap: {a}")
            if r["metrics"] is not None:
                st.dataframe(r["metrics"].round(3), hide_index=True, width="stretch")
                q = pd.DataFrame(r["quality_detail"]).T
                st.caption("Task benchmarks used (same date):")
                st.dataframe(q, width="stretch")
            st.caption(FOOT)

    with t2:
        r = st.session_state.get("gp")
        col = {"energy": "energy_wh", "carbon": "carbon_g", "water": "water_ml"}
        c1, c2, c3 = st.columns(3)
        metric = c1.selectbox("Metric", list(col), index=list(col).index(policy.objective))
        n0 = c2.number_input("Current requests / month", value=1_000_000, step=100_000)
        g = c3.slider("Expected usage growth after the switch (×)", 1.0, 6.0, 1.5, 0.25)
        if r and r["metrics"] is not None:
            m = r["metrics"].set_index("metric").loc[metric]
            e0, e1 = float(m.current), float(m.candidate)
            st.caption(f"From GreenProof: {r['current']} → {r['candidate']} ({r['date_used']}, {r['length']})")
        else:
            e0 = st.number_input("Per-request impact before", value=21.31)
            e1 = st.number_input("Per-request impact after", value=6.38)
        rb = rebound(e0, e1, n0, sorted({1, 1.5, 2, 3, 4, 5, g}))
        k1, k2 = st.columns(2)
        k1.metric("Break-even growth factor", f"{rb['break_even_factor']:.2f}×")
        new = n0 * g * e1
        k2.metric(f"Total {metric} at {g:g}× usage vs today", f"{100 * (new / (n0 * e0) - 1):+.1f}%")
        if g > rb["break_even_factor"]:
            st.error(f"Rebound: at {g:g}× usage the switch emits MORE {metric} in total than today.")
        st.dataframe(rb["table"].round(1), hide_index=True)
        if r and r["metrics"] is not None:
            st.markdown("**Break-even for energy, carbon and water** (N_max = N_current × E_current / E_candidate; "
                        "per-request vs total impact at the chosen growth)")
            ra = rebound_all(r["metrics"], n0, g)
            st.dataframe(ra.round(3), hide_index=True, width="stretch")
            for _, x in ra[ra.rebound].iterrows():
                st.error(f"Rebound on {x.metric}: break-even {x.break_even_factor:.2f}× < {g:g}× growth "
                         f"→ total {x.metric} {x['total_change_%']:+.1f}% vs today.")

    with t3:
        with st.form("policy"):
            p = asdict(policy)
            base = st.selectbox("Baseline (current company default)", ALL, index=ALL.index(p["baseline_config"]))
            allowed = st.multiselect("Allowed configurations", ALL, default=p["allowed_configs"])
            objective = st.selectbox("Objective to minimise", ["energy", "carbon", "water"],
                                     index=["energy", "carbon", "water"].index(p["objective"]))
            c1, c2 = st.columns(2)
            drop = c1.number_input("GreenProof max quality drop (pts)", value=float(p["max_quality_drop"]))
            sla = c2.number_input("Latency SLA: max time to first token (s)", value=float(p["max_ttft_s"]))
            gaps = p["quality_gap_by_difficulty"]
            g1, g2, g3 = st.columns(3)
            gl = g1.number_input("Allowed gap — low difficulty", value=float(gaps["low"]))
            gm = g2.number_input("Allowed gap — medium", value=float(gaps["medium"]))
            gh = g3.number_input("Allowed gap — high", value=float(gaps["high"]))
            block = st.checkbox("WaterTrap blocks switches (FAIL instead of warning)", value=p["block_on_tradeoff"])
            live = st.checkbox("Live mode (real API calls when a defensible match exists)", value=p["live_mode"],
                               help=f"GEMINI_API_KEY detected: {live_available('gemini')}")
            if st.form_submit_button("Save policy", type="primary"):
                save_policy(Policy(**{**p, "version": p["version"] + 1, "baseline_config": base,
                                      "allowed_configs": allowed, "objective": objective,
                                      "max_quality_drop": drop, "max_ttft_s": sla,
                                      "quality_gap_by_difficulty": {"low": gl, "medium": gm, "high": gh},
                                      "block_on_tradeoff": block, "live_mode": live}))
                st.success("Policy saved — the Employee workspace uses it on the next request.")
                st.rerun()

    with t4:
        log = [json.loads(x) for x in USAGE.read_text(encoding="utf-8").splitlines()] if USAGE.exists() else []
        if not log:
            st.info("No employee requests yet.")
        else:
            L = pd.DataFrame(log)
            c = st.columns(4)
            c[0].metric("Requests", len(L))
            c[1].metric("LLM calls avoided", int((L.route.isin(["LOCAL", "CACHE"])).sum()))
            for i, m in enumerate(["energy_avoided_Wh", "carbon_avoided_g"]):
                c[2 + i].metric(m.replace("_", " "), f"{L[m].sum():.1f}")
            st.dataframe(L, hide_index=True, width="stretch")
            st.caption(FOOT)

# ----------------------------------------------------------------------------- EMPLOYEE
def receipt_details(rc):
    """Full EcoReceipt (hidden by default in the Employee view)."""
    c = st.columns(4)
    c[0].metric("Route", rc.route)
    c[1].metric("Execution", rc.execution)
    c[2].metric("Configuration", rc.config or "none")
    c[3].metric("LLM calls", rc.llm_calls)
    st.write(f"**Classification** (local rules, 0 LLM calls): task `{rc.task}`, difficulty `{rc.difficulty}`, "
             f"output bucket `{rc.length}` · confidence {rc.classifier['confidence']:.0%}")
    st.write(f"**Footprint basis:** {rc.footprint_basis}")
    al = rc.alignment or {}
    if rc.baseline:
        st.write(f"**Baseline A** = {al.get('baseline_config')} at {al.get('length_A')} "
                 f"(snapshot {al.get('date_A')})" +
                 (f" · **Baseline B** = {al.get('baseline_config')} at {al.get('length_B')} "
                  f"(snapshot {al.get('date_B')}) · chosen {al.get('chosen_config')} at "
                  f"{al.get('length_chosen')} (snapshot {al.get('date_estimate')})" if rc.baseline_b else "") +
                 (" · ✅ aligned (same date)" if al.get("aligned") else " · ⚠️ dates not aligned"))
        cols = st.columns(3)
        for i, m in enumerate(["energy", "carbon", "water"]):
            used = rc.estimate[m] if rc.estimate else None
            pct = rc.avoided[m]["pct"] if rc.avoided else None
            cols[i].metric(m.capitalize(), fmt_fp(used) if used else "0 LLM inference",
                           delta=f"{-pct:+.0f}% vs Baseline A" if pct is not None else None,
                           delta_color="inverse")
            cols[i].caption(f"Baseline A {fmt_fp(rc.baseline[m])}")
            if rc.baseline_b:
                cols[i].caption(f"Baseline B {fmt_fp(rc.baseline_b[m])}")
        if rc.savings:
            sv = pd.DataFrame(rc.savings).T[["unit", "vs_A", "vs_A_pct", "length_part", "config_part",
                                             "vs_B", "vs_B_pct"]]
            st.caption("Savings split: vs_A = length_part (A − B) + config_part (B − EcoMind).")
            st.dataframe(sv.round(3), width="stretch")
    for n in rc.notes:
        st.caption(n)
    if rc.candidates:
        st.write("**Why this configuration?** (candidates on the same date)")
        st.dataframe(pd.DataFrame(rc.candidates), hide_index=True, width="stretch")
    st.caption(FOOT)


if role == "Employee":
    st.title("AI Assistant")
    st.caption("Ask anything. EcoMind answers locally when it can, and otherwise uses the lightest approved AI.")
    with st.form("ask", clear_on_submit=False):
        prompt = st.text_area("Your request", height=110, placeholder="e.g. Draft a short email confirming Tuesday's meeting")
        sent = st.form_submit_button("Send", type="primary")
    if sent and prompt.strip():
        with st.spinner("Thinking…"):
            rc = route_request(prompt, policy, df, st.session_state.cache)
        st.session_state.last = rc
        av = rc.avoided or {}
        USAGE.parent.mkdir(parents=True, exist_ok=True)
        with USAGE.open("a", encoding="utf-8") as f:
            f.write(json.dumps({
                "route": rc.route, "execution": rc.execution, "task": rc.task, "difficulty": rc.difficulty,
                "length": rc.length, "config": rc.config, "llm_calls": rc.llm_calls, "policy_v": policy.version,
                "energy_avoided_Wh": av.get("energy", {}).get("abs", 0.0),
                "carbon_avoided_g": av.get("carbon", {}).get("abs", 0.0),
                "water_avoided_mL": av.get("water", {}).get("abs", 0.0)}) + "\n")
    rc = st.session_state.get("last")
    if rc:
        if rc.route in ("NO ELIGIBLE CONFIGURATION", "INSUFFICIENT DATA"):
            st.warning("No approved AI can answer this within your company's rules (quality, speed or data). "
                       "Nothing was sent to an AI. Please contact your AI Manager.")
        elif rc.execution == "LIVE ERROR":
            st.error("The AI service did not answer. Please try again later.")
        elif rc.execution == "SIMULATION":
            st.info(f"SIMULATION (demo mode): no AI was called because no API key is set. EcoMind would have used **{rc.config}**.")
        else:
            st.markdown(rc.answer)
        pct = (rc.avoided or {}).get(policy.objective, {}).get("pct")
        if rc.route == "LOCAL":
            st.success("⚡ Answered instantly on our side, without any AI.")
        elif rc.route == "CACHE":
            st.success("♻️ Same question as before: answer reused, no new AI call.")
        elif rc.route == "LLM" and pct is not None and rc.proxy:
            st.caption(f"🌱 Answered by {rc.answered_by} · routed as {rc.config}: about {pct:.0f}% less "
                       f"{policy.objective} than the company default (proxy estimate, see Details)")
        elif rc.route == "LLM" and pct is not None:
            st.caption(f"🌱 {rc.config} · about {pct:.0f}% less {policy.objective} than the company default "
                       "(dataset estimate)")
        if rc.tip:
            st.caption(f"💡 {rc.tip}")
        with st.expander("Details (EcoReceipt)"):
            receipt_details(rc)
