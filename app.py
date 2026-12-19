"""ReviewMemory - Streamlit UI.   Run with:  streamlit run app.py"""
from __future__ import annotations

import dataclasses
from html import escape as esc

import altair as alt
import pandas as pd
import streamlit as st

from reviewmemory.agent import review
from reviewmemory.config import Settings
from reviewmemory.data.loader import load_pull_requests
from reviewmemory.feedback import feedback_text, learned_rules, stats_from
from reviewmemory.memory import make_memory
from reviewmemory.simulator import run_step
from reviewmemory.taxonomy import CATEGORIES

st.set_page_config(page_title="ReviewMemory", page_icon="🧠", layout="wide")
PRS = load_pull_requests()

CSS = """
<style>
.block-container{padding-top:2rem;max-width:1200px}
#MainMenu,footer{visibility:hidden}
.hero{background:linear-gradient(135deg,#5b4bdb 0%,#8a63f0 55%,#c06cf5 100%);color:#fff;border-radius:18px;padding:28px 32px;margin-bottom:18px;box-shadow:0 10px 30px rgba(91,75,219,.25)}
.hero-title{font-size:2.1rem;font-weight:800;letter-spacing:-.02em;line-height:1.15}
.hero-sub{opacity:.92;margin-top:6px;font-size:1.02rem;max-width:760px}
.pills{display:flex;gap:8px;flex-wrap:wrap;margin-top:14px}
.pill{background:rgba(255,255,255,.18);border:1px solid rgba(255,255,255,.3);padding:3px 12px;border-radius:99px;font-size:.82rem;font-weight:600}
.stepper{display:flex;gap:10px;margin:2px 0 18px;flex-wrap:wrap}
.step{flex:1;min-width:150px;background:#fff;border:1px solid #e6e6f0;border-radius:12px;padding:10px 14px;font-size:.88rem}
.step b{display:block;color:#5b4bdb;font-size:.8rem;text-transform:uppercase;letter-spacing:.06em}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:6px 0 14px}
@media(max-width:900px){.kpis{grid-template-columns:repeat(2,1fr)}}
.kpi{background:#fff;border:1px solid #e6e6f0;border-radius:14px;padding:14px 16px}
.kpi .v{font-size:1.9rem;font-weight:800;line-height:1.1}
.kpi .l{color:#6b6b80;font-size:.82rem;margin-top:2px}
.kpi .d{font-size:.8rem;font-weight:700;margin-top:4px}
.up{color:#16a34a}.down{color:#dc2626}.flat{color:#6b6b80}
.panel{background:#fff;border:1px solid #e6e6f0;border-radius:14px;padding:16px 18px;margin-bottom:14px}
.panel h4{margin:0 0 10px;font-size:1.02rem}
.chip{display:inline-block;padding:3px 11px;border-radius:99px;font-size:.8rem;font-weight:600;margin:0 6px 6px 0}
.chip.good{background:#dcfce7;color:#166534}.chip.bad{background:#fee2e2;color:#991b1b}.chip.mix{background:#fef3c7;color:#92400e}
.chip.cat{background:#eef0ff;color:#4338ca}
.card{border-left:5px solid #ccc;background:#fff;border:1px solid #e6e6f0;border-left-width:5px;border-radius:10px;padding:10px 14px;margin-bottom:8px}
.card.ok{border-left-color:#16a34a}.card.no{border-left-color:#dc2626}.card.plain{border-left-color:#8a63f0}
.card .top{display:flex;gap:8px;align-items:center;flex-wrap:wrap;font-size:.8rem;color:#6b6b80}
.card .txt{margin:4px 0 2px;font-size:.93rem}
.card .why{font-size:.82rem;color:#6b6b80;font-style:italic}
.star{color:#7c3aed;font-weight:700}
.empty{background:#fff;border:1px dashed #cfcfe0;border-radius:14px;padding:26px;text-align:center;color:#6b6b80}
.good-box{background:#ecfdf5;border:1px solid #a7f3d0;color:#065f46;border-radius:10px;padding:10px 14px}
.colhead{font-weight:700;margin-bottom:8px}
div.stButton>button{border-radius:10px;font-weight:600}
div[data-testid="stVerticalBlockBorderWrapper"]{background:#fff;border-radius:14px}
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# ------------------------------- state ------------------------------------ #
def reset_team(settings: Settings) -> None:
    ss = st.session_state
    settings = dataclasses.replace(settings, run_id=Settings().run_id)  # fresh memory bank
    ss.settings = settings
    ss.memory, ss.mem_warning = make_memory(settings)
    ss.steps, ss.baseline_cache = [], {}
    ss.rules_text = ""
    ss.manual_comments, ss.manual_pr = [], None


if "settings" not in st.session_state:
    reset_team(Settings.from_env())
ss = st.session_state


def run_pr(idx: int) -> None:
    step = run_step(idx, PRS[idx], ss.memory, ss.settings, ss.baseline_cache)
    ss.steps.append(step)
    ss.rules_text = learned_rules(ss.memory.recall(), ss.settings)


# ------------------------------- helpers ---------------------------------- #
def card(c: dict, show_verdict: bool = True) -> str:
    cls = "plain"
    verdict = ""
    if show_verdict and "accepted" in c:
        cls = "ok" if c["accepted"] else "no"
        verdict = "👍 accepted" if c["accepted"] else "👎 rejected"
    star = '<span class="star">⭐ learned preference</span>' if c.get("learned") else ""
    why = f'<div class="why">Reviewer: {esc(c["reason"])}</div>' if c.get("reason") else ""
    return (
        f'<div class="card {cls}"><div class="top"><span class="chip cat">{esc(c["category"])}</span>'
        f'<span>line {c["line"]}</span><span>{verdict}</span>{star}</div>'
        f'<div class="txt">{esc(c["comment"])}</div>{why}</div>'
    )


def kpi(value: str, label: str, delta: str = "", cls: str = "flat") -> str:
    d = f'<div class="d {cls}">{delta}</div>' if delta else ""
    return f'<div class="kpi"><div class="v">{value}</div><div class="l">{label}</div>{d}</div>'


def pct(x) -> str:
    return "n/a" if x is None else f"{x:g}%"


# ------------------------------- sidebar ---------------------------------- #
with st.sidebar:
    st.markdown("## 🧠 ReviewMemory")
    st.caption("A code reviewer that learns what your team actually cares about.")
    mem = ss.memory
    st.markdown("**Memory**")
    st.write("Hindsight bank" if mem.kind == "hindsight" else "Local demo memory")
    st.markdown("**Reviewer**")
    st.write(f"Groq · {ss.settings.groq_model}" if ss.settings.use_llm else "Built-in demo reviewer")
    if ss.mem_warning:
        st.warning(ss.mem_warning)
    if mem.last_error:
        st.warning(mem.last_error)
    ss.settings.run_baseline = st.toggle("Compare with a no-memory agent", value=ss.settings.run_baseline)
    if st.button("🔄 Reset team memory", key="reset", use_container_width=True):
        reset_team(ss.settings)
        st.rerun()
    with st.expander("Advanced (optional)"):
        s = dataclasses.replace(ss.settings)
        s.hindsight_api_key = st.text_input("Hindsight API key", s.hindsight_api_key, type="password")
        s.hindsight_base_url = st.text_input("Hindsight base URL", s.hindsight_base_url)
        s.groq_api_key = st.text_input("Groq API key", s.groq_api_key, type="password")
        s.force_demo = st.checkbox("Force demo mode", s.force_demo)
        if st.button("Apply and restart", key="apply"):
            reset_team(s)
            st.rerun()

backend = "Hindsight memory" if ss.memory.kind == "hindsight" else "Local demo memory"
reviewer = "LLM reviewer" if ss.settings.use_llm else "Demo reviewer"
st.markdown(
    f"""<div class="hero"><div class="hero-title">🧠 ReviewMemory</div>
<div class="hero-sub">Most review bots follow rules you wrote down. ReviewMemory learns the <b>unwritten</b> ones:
every accepted or rejected comment is remembered and used to make the next review sharper.</div>
<div class="pills"><span class="pill">{backend}</span><span class="pill">{reviewer}</span>
<span class="pill">{len(PRS)} sample pull requests</span></div></div>""",
    unsafe_allow_html=True,
)

tab_sim, tab_manual, tab_how = st.tabs(["📈 Learning curve", "📝 Teach it yourself", "ℹ️ How it works"])

# --------------------------- tab 1: simulation ----------------------------- #
with tab_sim:
    st.markdown(
        '<div class="stepper"><div class="step"><b>1 · Recall</b>What did this team accept before?</div>'
        '<div class="step"><b>2 · Review</b>Write comments, skip the noise</div>'
        '<div class="step"><b>3 · Feedback</b>Reviewer accepts or rejects</div>'
        '<div class="step"><b>4 · Retain</b>Save it to memory</div></div>',
        unsafe_allow_html=True,
    )
    nxt = len(ss.steps)
    done = nxt >= len(PRS)
    b1, b2, b3 = st.columns([1.2, 1.2, 3])
    if b1.button(f"▶  Review next PR ({min(nxt + 1, len(PRS))}/{len(PRS)})", key="run_next", disabled=done, type="primary"):
        with st.spinner("Recalling memories and reviewing..."):
            run_pr(nxt)
        st.rerun()
    if b2.button("⏩  Run all remaining", key="run_all", disabled=done):
        bar = st.progress(0.0, text="Reviewing pull requests...")
        for i in range(nxt, len(PRS)):
            run_pr(i)
            bar.progress((i + 1) / len(PRS), text=f"Reviewed PR {i + 1} of {len(PRS)}")
        st.rerun()
    b3.caption(
        "A simulated reviewer with a hidden taste profile reacts to every comment. "
        "The agent never sees that profile. It only has memory."
    )
    if ss.steps:
        st.progress(nxt / len(PRS), text=f"{nxt} of {len(PRS)} pull requests reviewed")

    if not ss.steps:
        st.markdown(
            '<div class="empty"><div style="font-size:2rem">👋</div><b>Nothing reviewed yet</b><br>'
            "Press <b>Review next PR</b> to watch the agent start from zero, then <b>Run all remaining</b> "
            "to see the learning curve climb.</div>",
            unsafe_allow_html=True,
        )
    else:
        first, last = ss.steps[0], ss.steps[-1]
        f, l = first.with_memory_rate, last.with_memory_rate
        gain = None if None in (f, l) else round(l - f, 1)
        base_n = len(last.baseline) if last.baseline is not None else None
        noise = None if base_n in (None, 0) else round(100 * (base_n - len(last.results)) / base_n)
        n_rules = len(stats_from(ss.memory.recall()))
        st.markdown(
            '<div class="kpis">'
            + kpi(pct(f), "PR 1 acceptance")
            + kpi(pct(l), f"PR {last.index + 1} acceptance", f"{'▲' if (gain or 0) > 0 else '▬'} {gain:+g} pts" if gain is not None else "", "up" if (gain or 0) > 0 else "flat")
            + kpi(str(len(last.results)), "comments on latest PR", f"▼ {noise}% less noise" if noise else "", "up")
            + kpi(str(n_rules), "preferences learned")
            + "</div>",
            unsafe_allow_html=True,
        )

        df = pd.DataFrame(
            {
                "PR": [s.index + 1 for s in ss.steps],
                "With memory": [s.with_memory_rate for s in ss.steps],
                "Without memory": [s.baseline_rate for s in ss.steps],
            }
        )
        long = df.melt("PR", var_name="Agent", value_name="Accepted").dropna()
        colors = alt.Scale(domain=["With memory", "Without memory"], range=["#5b4bdb", "#9ca3af"])
        chart = (
            alt.Chart(long)
            .mark_line(point=alt.OverlayMarkDef(size=90, filled=True), strokeWidth=3)
            .encode(
                x=alt.X("PR:O", title="Pull request", axis=alt.Axis(labelAngle=0)),
                y=alt.Y("Accepted:Q", title="Comments accepted (%)", scale=alt.Scale(domain=[0, 100])),
                color=alt.Color("Agent:N", scale=colors, legend=alt.Legend(orient="top", title=None)),
                tooltip=["PR", "Agent", "Accepted"],
            )
            .properties(height=300, width="container")
        )
        with st.container(border=True):
            st.markdown("#### Comment acceptance per pull request")
            st.altair_chart(chart)

        left, right = st.columns([2, 3], gap="large")
        with left:
            with st.container(border=True):
                st.markdown("#### 🧠 What I've learned about this team")
                stats = stats_from(ss.memory.recall())
                if stats:
                    wants = [k for k, (a, r) in sorted(stats.items()) if a > r]
                    rejects = [k for k, (a, r) in sorted(stats.items()) if r > a]
                    mixed = [k for k, (a, r) in sorted(stats.items()) if a == r]
                    if wants:
                        st.markdown("**✅ Wants comments about**")
                        st.markdown("".join(f'<span class="chip good" title="{esc(CATEGORIES.get(k, k))}">{esc(k)}</span>' for k in wants), unsafe_allow_html=True)
                    if rejects:
                        st.markdown("**🚫 Rejects comments about**")
                        st.markdown("".join(f'<span class="chip bad" title="{esc(CATEGORIES.get(k, k))}">{esc(k)}</span>' for k in rejects), unsafe_allow_html=True)
                    if mixed:
                        st.markdown("**❔ Still unclear**")
                        st.markdown("".join(f'<span class="chip mix">{esc(k)}</span>' for k in mixed), unsafe_allow_html=True)
                elif ss.rules_text:
                    st.markdown(ss.rules_text)
            with st.expander("Raw memory store"):
                for m in ss.memory.recall():
                    st.text(m)
        with right:
            st.markdown("#### Before vs after on the latest PR")
            st.caption(f"PR {last.index + 1}: {last.title} · `{last.pr['filename']}`")
            c_off, c_on = st.columns(2)
            with c_off:
                n = len(last.baseline) if last.baseline is not None else 0
                st.markdown(f'<div class="colhead">Without memory · {n} comments</div>', unsafe_allow_html=True)
                if last.baseline is None:
                    st.caption("Turn on the comparison in the sidebar.")
                for c in last.baseline or []:
                    st.markdown(card(c), unsafe_allow_html=True)
            with c_on:
                st.markdown(f'<div class="colhead">With memory · {len(last.results)} comments</div>', unsafe_allow_html=True)
                if not last.results:
                    st.markdown('<div class="good-box">Agent stayed quiet: nothing this team would care about.</div>', unsafe_allow_html=True)
                for c in last.results:
                    st.markdown(card(c), unsafe_allow_html=True)

        st.markdown("#### Full review log")
        for step in reversed(ss.steps):
            rate_txt = pct(step.with_memory_rate)
            with st.expander(f"PR {step.index + 1}: {step.title}  ·  {len(step.results)} comments  ·  {rate_txt} accepted"):
                if step.note:
                    st.warning(step.note)
                if not step.results:
                    st.markdown('<div class="good-box">Agent stayed quiet on this PR.</div>', unsafe_allow_html=True)
                st.markdown("".join(card(c) for c in step.results), unsafe_allow_html=True)
                st.code(step.pr["diff"], language="diff")

# --------------------------- tab 2: manual --------------------------------- #
with tab_manual:
    st.markdown("Pick a pull request, let the agent review it, then **accept or reject each comment**. Review again and watch it adapt.")
    options = ["Custom diff (needs an LLM key)"] + [f"Sample: {p['title']}" for p in PRS]
    top_l, top_r = st.columns([3, 1])
    choice = top_l.selectbox("Pull request", options, index=1, key="manual_choice")
    use_mem = top_r.toggle("Use memory", value=True, key="manual_mem")
    if choice.startswith("Custom"):
        diff = st.text_area("Paste a diff", height=200, key="manual_diff")
        pr_in = {"title": "Custom PR", "filename": "custom.py", "diff": diff, "issues": None}
    else:
        pr_in = PRS[options.index(choice) - 1]
        with st.expander("Show diff", expanded=True):
            st.code(pr_in["diff"], language="diff")

    if st.button("🔍 Review", key="manual_review", type="primary"):
        memories = ss.memory.recall() if use_mem else []
        comments, note = review(pr_in, memories, use_mem, ss.settings)
        ss.manual_comments, ss.manual_pr = comments, pr_in
        if note:
            st.warning(note)
        elif not comments:
            st.markdown('<div class="good-box">Agent stayed quiet: nothing this team would care about.</div>', unsafe_allow_html=True)

    if ss.manual_comments:
        verdicts = {}
        for i, c in enumerate(ss.manual_comments):
            st.markdown(card(c, show_verdict=False), unsafe_allow_html=True)
            r1, r2 = st.columns([2, 3])
            v = r1.radio("Your reaction", ["👍 Accept", "👎 Reject", "Skip"], index=2, horizontal=True, key=f"mv_{i}")
            why = r2.text_input("Why? (optional)", key=f"mr_{i}", placeholder="e.g. we run black in CI")
            verdicts[i] = (v, why)
        if st.button("✅ Submit feedback", key="manual_submit", type="primary"):
            results = [
                {**c, "accepted": verdicts[i][0].startswith("👍"), "reason": verdicts[i][1]}
                for i, c in enumerate(ss.manual_comments)
                if verdicts[i][0] != "Skip"
            ]
            if results:
                ss.memory.retain(feedback_text(ss.manual_pr["title"], results))
                ss.rules_text = learned_rules(ss.memory.recall(), ss.settings)
                st.success("Feedback saved to memory. Press Review again to see the agent adapt.")
            else:
                st.info("Nothing to submit; every comment was skipped.")
            ss.manual_comments = []

# --------------------------- tab 3: how it works --------------------------- #
with tab_how:
    h1, h2 = st.columns(2, gap="large")
    with h1:
        st.markdown(
            """
<div class="panel"><h4>The loop for every pull request</h4>
<ol>
<li><b>Recall</b>: the agent asks memory what this team accepted or rejected before.</li>
<li><b>Review</b>: it writes comments, skipping rejected categories and prioritising accepted ones.</li>
<li><b>Feedback</b>: a reviewer accepts or rejects each comment, optionally with a reason.</li>
<li><b>Retain</b>: the full feedback log, reasons included, is stored in memory.</li>
<li><b>Repeat</b>: the next review starts smarter.</li>
</ol></div>
<div class="panel"><h4>Why memory is the star</h4>
Without memory the agent repeats the same noisy comments forever (flat grey line).
With memory the acceptance rate climbs and the number of comments drops.</div>
""",
            unsafe_allow_html=True,
        )
    with h2:
        from reviewmemory.taxonomy import HIDDEN_PROFILE

        with st.container(border=True):
            st.markdown("#### The team's hidden taste profile")
            st.caption("Used only by the simulated reviewer. The agent has to discover it.")
            st.markdown(
                "".join(f'<span class="chip {"good" if ok else "bad"}">{"✅" if ok else "🚫"} {esc(k)}</span>' for k, (ok, _) in HIDDEN_PROFILE.items()),
                unsafe_allow_html=True,
            )