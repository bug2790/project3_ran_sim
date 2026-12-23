"""Interactive live control panel for the Controlled File Security Simulator.

A local, offline Streamlit app that drives the existing sandboxed modules
and shows events happening live — files being generated, encrypted,
recovered and verified, with the activity log and mock security-event
journal updating in real time.

Run (inside the isolated VM):
    streamlit run app.py

Everything operates ONLY on synthetic data inside lab_workspace/. This is a
local demonstration tool — do not deploy it as a public web service.
"""

from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from src.common.config import LabConfig
from src.common.paths import SandboxGuard
from src import setup_env, discovery, demo_engine, events_sim
from recovery import recover as recovery_mod

# --------------------------------------------------------------------------
st.set_page_config(page_title="File Security Simulator — Live Control Panel",
                   page_icon="🛡️", layout="wide")

CSS = """
<style>
  .block-container {padding-top: 1.4rem; padding-bottom: 2rem; max-width: 1500px;}
  .stButton>button {width:100%; border-radius:10px; font-weight:600; padding:0.55rem 0.2rem;}
  div[data-testid="stMetric"] {background:#F4F7FB; border:1px solid #D8E0EA;
            border-radius:12px; padding:12px 14px;}
  div[data-testid="stMetricValue"] {color:#17233F;}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)

# Banner styles kept inline (not CSS classes) so they always render with the
# right contrast regardless of theme or style-injection quirks.
HERO_HTML = (
    '<div style="background:linear-gradient(135deg,#17233F 0%,#22345C 100%);'
    'border-radius:14px;padding:18px 26px;margin-bottom:8px;">'
    '<div style="color:#ffffff;font-size:25px;font-weight:700;line-height:1.2;">'
    '&#128737;&#65039; Controlled File Security Simulator </div>'
    '<div style="color:#CADCFC;font-size:14px;margin-top:5px;">Watch discovery, '
    'encryption, security events and verified recovery happen in real time '
    
)
SAFEBAR_HTML = (

'<div> </div>'
    # '<div style="background:#FFF6E5;border:1px solid #E8C271;color:#6B4E00;'
    # 'border-radius:10px;padding:10px 14px;font-size:13px;margin:10px 0 4px 0;">'
    # '&#9888;&#65039; <b>Academic simulation.</b> Operates only on application-generated '
    # 'synthetic files inside <code style="background:#F3E6C8;color:#6B4E00;'
    # 'padding:1px 5px;border-radius:4px;">lab_workspace/</code>. '
    # 'No real files are touched &middot; no network &middot; fully reversible.</div>'
)

# --------------------------------------------------------------------------
config = LabConfig.load()
guard = SandboxGuard(config.workspace)
guard.ensure_layout()

if "events_log" not in st.session_state:
    st.session_state.events_log = []
if "last_notice" not in st.session_state:
    st.session_state.last_notice = None


def ev(msg: str, kind: str = "info") -> None:
    st.session_state.events_log.insert(
        0, (datetime.now().strftime("%H:%M:%S"), kind, msg))
    st.session_state.events_log = st.session_state.events_log[:60]


def fmt_bytes(n: int) -> str:
    if n < 1024:
        return f"{n} B"
    if n < 1048576:
        return f"{n/1024:.1f} KB"
    return f"{n/1048576:.2f} MB"


def list_dir(path: Path):
    if not path.exists():
        return []
    return [(p.name, p.stat().st_size) for p in sorted(path.iterdir()) if p.is_file()]


def read_jsonl(path: Path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def read_json(path: Path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


# --------------------------------------------------------------------------
# Header
st.markdown(HERO_HTML, unsafe_allow_html=True)
st.markdown(SAFEBAR_HTML, unsafe_allow_html=True)

# --------------------------------------------------------------------------
# Sidebar: config + live event feed
with st.sidebar:
    st.subheader("Experiment configuration")
    st.markdown(f"**Experiment ID:** `{config.experiment_id}`")
    st.markdown(f"**Campaign ID:** `{config.demo.campaign_id}`")
    st.markdown(f"**Algorithm:** `{config.demo.algorithm}`")
    st.markdown(f"**Output ext:** `{config.demo.output_extension}`")
    st.caption(f"Workspace: {guard.workspace}")
    st.divider()
    st.subheader("🔴 Live event feed")
    if st.session_state.events_log:
        for t, kind, msg in st.session_state.events_log:
            icon = {"ok": "✅", "warn": "⚠️", "info": "•", "run": "⚙️"}.get(kind, "•")
            st.markdown(
                f'<div style="font-family:ui-monospace,Consolas,monospace;'
                f'font-size:12px;margin:2px 0;">{icon} <b>{t}</b> {msg}</div>',
                unsafe_allow_html=True)
    else:
        st.caption("No activity yet — run a step to see events here.")

# --------------------------------------------------------------------------
# Control buttons
st.markdown("#### Control panel")
c1, c2, c3, c4, c5, c6 = st.columns(6)

with c1:
    gen = st.button("① Generate data", help="Create synthetic documents, images, archives, source files")
with c2:
    disc = st.button("② Discover", help="Read-only system & file assessment")
with c3:
    enc = st.button("③ Encrypt", type="primary", help="Encrypt synthetic samples to .enc copies")
with c4:
    evt = st.button("④ Security events", help="Append mock security-event journal entries")
with c5:
    rec = st.button("⑤ Recover", help="Decrypt, rebuild and SHA-256 verify")
with c6:
    rst = st.button("⑥ Reset", help="Clear the sandbox workspace")

live = st.container()

# ---- actions ----
if gen:
    with live:
        with st.status("Generating synthetic data…", expanded=True) as s:
            m = setup_env.generate(config, guard)
            st.write(f"Created {len(m['files'])} synthetic files with SHA-256 manifest.")
            s.update(label=f"Generated {len(m['files'])} synthetic files", state="complete")
    ev(f"Generated {len(m['files'])} synthetic files", "ok")

if disc:
    st.session_state.discovery = discovery.full_report(guard)
    ev("Ran read-only system discovery", "ok")

if enc:
    files = list_dir(guard.synthetic)
    if not files:
        st.warning("No synthetic data yet — click ① Generate data first.")
    else:
        with live:
            st.markdown("**Encrypting — watch each file become a separate `.enc` copy:**")
            bar = st.progress(0.0)
            line = st.empty()

            def cb(name, idx, total, status):
                bar.progress(idx / total)
                line.markdown(f"🔒 `{name}`  →  `{name}{config.demo.output_extension}`  "
                              f"**{status}**  ({idx}/{total})")
                time.sleep(0.02)

            result = demo_engine.run_demo(config, guard, progress=cb)
            bar.progress(1.0)
            st.success(f"Encrypted {result['processed']} files · "
                       f"algorithm {result['algorithm']} · "
                       f"key id {result['key_identifier']}  — originals preserved.")
            st.session_state.last_notice = result.get("notice_text")
        ev(f"Encrypted {result['processed']} files ({result['algorithm']})", "warn")

if evt:
    events = events_sim.simulate(config, guard)
    ev(f"Logged {len(events)} mock security events", "warn")
    with live:
        st.info(f"Appended {len(events)} simulated security events to the journal.")

if rec:
    key_file = guard.demo_output / "session_key.json"
    if not key_file.exists():
        st.warning("Nothing to recover yet — click ③ Encrypt first.")
    else:
        with live:
            st.markdown("**Recovering — watch each file rebuilt and SHA-256 verified:**")
            bar = st.progress(0.0)
            line = st.empty()

            def cb2(name, idx, total, status):
                bar.progress(idx / total)
                tick = "✅" if status == "VERIFIED" else "⚠️"
                line.markdown(f"{tick} `{name}` — **{status}** ({idx}/{total})")
                time.sleep(0.02)

            report = recovery_mod.recover(config, guard, progress=cb2)
            bar.progress(1.0)
            s = report["summary"]
            if s["failed"] == 0:
                st.success(f"Recovered {s['recovered']} files · "
                           f"{s['verified']} SHA-256 verified · 0 failures.")
            else:
                st.error(f"Recovered {s['recovered']} · verified {s['verified']} · "
                         f"failed {s['failed']}.")
        ev(f"Recovered {s['recovered']}, verified {s['verified']}", "ok")

if rst:
    import shutil
    if guard.workspace.exists():
        shutil.rmtree(guard.workspace)
    guard.ensure_layout()
    st.session_state.events_log = []
    st.session_state.last_notice = None
    st.session_state.pop("discovery", None)
    ev("Workspace reset to clean state", "info")
    st.rerun()

# --------------------------------------------------------------------------
# Current state metrics
syn = list_dir(guard.synthetic)
enc_files = [f for f in list_dir(guard.demo_output)
             if f[0].endswith(config.demo.output_extension)]
rec_files = [f for f in list_dir(guard.recovered) if not f[0].endswith(".json")]
activity = read_jsonl(guard.logs / "activity.jsonl")
events = read_jsonl(guard.logs / "mock_events.jsonl")
manifest = read_json(guard.manifest_path)
rep = read_json(guard.recovered / "recovery_report.json")
rsum = rep.get("summary", {})

st.divider()
m1, m2, m3, m4, m5, m6 = st.columns(6)
m1.metric("Synthetic files", len(syn))
m2.metric("Total data", fmt_bytes(sum(s for _, s in syn)))
m3.metric("Encrypted (.enc)", len(enc_files))
m4.metric("Recovered", rsum.get("recovered", len(rec_files)))
m5.metric("Verified", rsum.get("verified", 0))
m6.metric("Failures", rsum.get("failed", 0))

# --------------------------------------------------------------------------
tabs = st.tabs(["📂 Files & changes", "📊 Charts", "📝 Activity log",
                "🚨 Security events",
                "✅ Recovery report", "🖥️ System discovery"])

with tabs[0]:
    a, b, c = st.columns(3)
    with a:
        st.markdown("**Originals** (`synthetic/`) — preserved")
        st.dataframe(pd.DataFrame([(n, fmt_bytes(s)) for n, s in syn],
                     columns=["file", "size"]), width="stretch", height=340)
    with b:
        st.markdown("**Encrypted** (`demo_output/`)")
        st.dataframe(pd.DataFrame([(n, fmt_bytes(s)) for n, s in enc_files],
                     columns=["file", "size"]), width="stretch", height=340)
    with c:
        st.markdown("**Recovered** (`recovered/`)")
        st.dataframe(pd.DataFrame([(n, fmt_bytes(s)) for n, s in rec_files],
                     columns=["file", "size"]), width="stretch", height=340)

with tabs[1]:
    a, b = st.columns(2)
    with a:
        st.markdown("**Synthetic files by category**")
        cats = {}
        for f in manifest.get("files", []):
            cats[f.get("category", "other")] = cats.get(f.get("category", "other"), 0) + 1
        if cats:
            st.bar_chart(pd.DataFrame({"count": cats}))
        else:
            st.caption("Generate data to see categories.")
    with b:
        st.markdown("**Mock events by severity**")
        sev = {}
        for e in events:
            sev[e.get("severity", "?")] = sev.get(e.get("severity", "?"), 0) + 1
        if sev:
            st.bar_chart(pd.DataFrame({"count": sev}))
        else:
            st.caption("Run security events to see severities.")

with tabs[2]:
    if activity:
        df = pd.DataFrame(activity)
        cols = [c for c in ["timestamp", "sample_filename", "original_extension",
                "output_extension", "algorithm", "key_identifier",
                "processing_status", "integrity_status"] if c in df.columns]
        st.dataframe(df[cols], width="stretch", height=420)
        st.caption("Keys are never logged — only a non-reversible key identifier.")
    else:
        st.caption("No activity yet — run ③ Encrypt.")

with tabs[3]:
    if events:
        df = pd.DataFrame(events)
        cols = [c for c in ["timestamp", "event_id", "event_type", "severity", "message"]
                if c in df.columns]
        st.dataframe(df[cols], width="stretch", height=420)
        st.caption('Every record is tagged "simulated": true — no real system state changes.')
    else:
        st.caption("No events yet — run ④ Security events.")

# with tabs[4]:
#     notice_text = st.session_state.get("last_notice")
#     if not notice_text:
#         nf = guard.demo_output / "README_RECOVERY_NOTICE.txt"
#         notice_text = nf.read_text(encoding="utf-8") if nf.exists() else None
#     if notice_text:
#         st.warning("This mirrors a ransom note — clearly labelled a simulation, "
#                    "with no payment demand or threat.")
#         st.code(notice_text, language=None)
#         nh = guard.workspace / "notice.html"
#         if nh.exists():
#             st.caption(f"An HTML notice screen is also generated at: {nh}")
#     else:
#         st.caption("No notice yet — run ③ Encrypt.")

with tabs[5]:
    if rep:
        s = rep.get("summary", {})
        x, y, z = st.columns(3)
        x.metric("Recovered", s.get("recovered", 0))
        y.metric("Verified", s.get("verified", 0))
        z.metric("Failed", s.get("failed", 0))
        if rep.get("results"):
            st.dataframe(pd.DataFrame(rep["results"]), width="stretch", height=360)
    else:
        st.caption("No recovery report yet — run ⑤ Recover.")

with tabs[6]:
    d = st.session_state.get("discovery")
    if d:
        a, b = st.columns(2)
        with a:
            st.markdown("**System (read-only)**")
            st.table(pd.DataFrame(d["system"].items(), columns=["field", "value"]))
        with b:
            st.markdown("**Access & data**")
            st.write({"drives": d["drives"], "user_profiles": d["user_profiles"]})
            st.write(d["access"])
            st.write(d["synthetic"])
    else:
        st.caption("Run ② Discover to view read-only system information.")
