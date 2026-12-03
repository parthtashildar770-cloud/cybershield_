"""CyberShield - Streamlit web app.   Run:  streamlit run app.py"""
import html

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.gauge import gauge_html
from src.predict import analyze_message, analyze_url

st.set_page_config(page_title="CyberShield", page_icon="🛡️", layout="centered")

CSS = """<style>
#MainMenu, footer {visibility: hidden;}
.block-container {padding-top: 1.4rem; max-width: 820px;}
.hero {background: linear-gradient(135deg,#0f2a5c 0%,#2563eb 60%,#06b6d4 100%); color: white;
  padding: 26px 28px; border-radius: 18px; margin-bottom: 18px; box-shadow: 0 8px 24px rgba(37,99,235,.25);}
.hero .ttl {font-size: 34px; font-weight: 800; letter-spacing: .3px;}
.hero .sub {margin-top: 6px; opacity: .93; font-size: 16px;}
.hero .pills span {display: inline-block; background: rgba(255,255,255,.18); padding: 4px 12px;
  border-radius: 999px; margin: 12px 8px 0 0; font-size: 13px;}
.verdict {border-radius: 16px; padding: 18px 22px; color: white; margin: 10px 0 12px;
  display: flex; gap: 16px; align-items: center; box-shadow: 0 6px 18px rgba(0,0,0,.15);}
.verdict .ic {font-size: 44px; line-height: 1;}
.verdict .t {font-size: 22px; font-weight: 800;}
.verdict .s {font-size: 14px; opacity: .96; margin-top: 3px;}
.chip {display: inline-block; background: #fff1f2; color: #9f1239; border: 1px solid #fecdd3;
  padding: 6px 12px; border-radius: 999px; margin: 4px 6px 4px 0; font-size: 13.5px;}
.chip.ok {background: #f0fdf4; color: #166534; border-color: #bbf7d0;}
.legend div {margin: 6px 0; font-size: 14px;}
.dot {display: inline-block; width: 12px; height: 12px; border-radius: 50%; margin-right: 8px;}
.stButton > button {border-radius: 10px;}
.stTabs [data-baseweb="tab"] {font-size: 16px; font-weight: 600;}
</style>"""

VERDICTS = {
    "Low": {"icon": "✅", "title": "SAFE - no major warning signs",
            "bg": "linear-gradient(135deg,#15803d,#22c55e)"},
    "Medium": {"icon": "⚠️", "title": "CAUTION - looks a bit suspicious",
               "bg": "linear-gradient(135deg,#b45309,#f59e0b)"},
    "High": {"icon": "🚫", "title": "NOT SAFE - likely scam / phishing",
             "bg": "linear-gradient(135deg,#c2410c,#fb923c)"},
    "Critical": {"icon": "🚨", "title": "DANGEROUS - almost certainly a scam",
                 "bg": "linear-gradient(135deg,#991b1b,#ef4444)"},
}
MSG_EXAMPLES = {
    "🚨 Scam SMS": "URGENT: Your SBI account has been suspended. Verify your KYC immediately at "
                   "http://sbi-secure-login.xyz/verify to avoid permanent block.",
    "💬 Normal chat": "Hey, are we meeting for the mini project review at 5 pm? Repo: https://github.com/team/mini-project",
    "🔐 Real bank OTP": "Your OTP for HDFC login is 482913. Do not share it with anyone.",
}
URL_EXAMPLES = {
    "🎣 Fake bank": "http://sbi-secure-login.xyz/verify",
    "🕵️ Look-alike": "http://www.amaz0n-verify.com/account/confirm",
    "🌐 Real site": "https://www.google.com/",
}

st.markdown(CSS, unsafe_allow_html=True)
st.session_state.setdefault("history", [])
st.session_state.setdefault("msg_text", "")
st.session_state.setdefault("url_text", "")


def set_text(key, value):
    st.session_state[key] = value


def show(res):
    cat = res["risk_category"]
    v = VERDICTS[cat]
    st.markdown(
        f'<div class="verdict" style="background:{v["bg"]}"><div class="ic">{v["icon"]}</div>'
        f'<div><div class="t">{v["title"]}</div><div class="s">{html.escape(res["advice"])}</div></div></div>',
        unsafe_allow_html=True)

    with st.container(border=True):
        components.html(gauge_html(res["risk_score"], cat), height=375)

    with st.container(border=True):
        st.markdown("#### 🧾 Explanation")
        st.write(res["explanation"].split(" Main reasons")[0])
        if cat == "Low":
            st.markdown('<span class="chip ok">✔ No scam patterns found</span>', unsafe_allow_html=True)
        else:
            st.markdown("**Warning signs**")
            st.markdown("".join(f'<span class="chip">⚑ {html.escape(r)}</span>' for r in res["reasons"]),
                        unsafe_allow_html=True)

    if res.get("links_found"):
        with st.container(border=True):
            st.markdown("#### 🔗 Links found in the message")
            st.dataframe(pd.DataFrame(res["links_found"]), hide_index=True)
    st.caption(f"ML scam probability (TF-IDF model): {res['ml_probability']:.0%}")


def run(kind, text):
    try:
        with st.spinner("Analyzing..."):
            res = analyze_message(text) if kind == "message" else analyze_url(text)
    except ValueError as e:
        st.warning(str(e))
        return
    st.session_state.history.insert(0, {
        "Type": kind.title(), "Checked": (text[:55] + "...") if len(text) > 55 else text,
        "Risk %": res["risk_score"], "Result": res["risk_category"]})
    show(res)


# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.markdown("### 🛡️ CyberShield")
    st.write("Checks messages and links for scam / phishing risk using **TF-IDF machine learning** "
             "plus rule checks.")
    st.markdown("**Risk levels**")
    st.markdown(
        '<div class="legend">'
        '<div><span class="dot" style="background:#2e7d32"></span>Low (0-24)</div>'
        '<div><span class="dot" style="background:#f9a825"></span>Medium (25-49)</div>'
        '<div><span class="dot" style="background:#ef6c00"></span>High (50-74)</div>'
        '<div><span class="dot" style="background:#c62828"></span>Critical (75-100)</div></div>',
        unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Got scammed?** Report at cybercrime.gov.in or call **1930** (India).")
    st.markdown("**Golden rule:** never share your OTP, PIN or password with anyone.")

# --------------------------------------------------------------------- main
st.markdown(
    '<div class="hero"><div class="ttl">🛡️ CyberShield</div>'
    '<div class="sub">Paste a message or a link - find out if it is safe or a scam in seconds.</div>'
    '<div class="pills"><span>📩 Message check</span><span>🔗 URL check</span>'
    '<span>📊 Risk meter</span></div></div>', unsafe_allow_html=True)

tab_msg, tab_url = st.tabs(["📩 Check Message", "🔗 Check URL"])

with tab_msg:
    st.caption("Try an example:")
    cols = st.columns(len(MSG_EXAMPLES))
    for col, (label, text) in zip(cols, MSG_EXAMPLES.items()):
        col.button(label, key="m_" + label, on_click=set_text, args=("msg_text", text), use_container_width=True)
    st.text_area("Paste the SMS / WhatsApp / email text", key="msg_text", height=140,
                 placeholder="Paste a suspicious message here...")
    if st.button("🔍 Analyze message", type="primary", key="go_msg"):
        run("message", st.session_state.msg_text)

with tab_url:
    st.caption("Try an example:")
    cols = st.columns(len(URL_EXAMPLES))
    for col, (label, text) in zip(cols, URL_EXAMPLES.items()):
        col.button(label, key="u_" + label, on_click=set_text, args=("url_text", text), use_container_width=True)
    st.text_input("Paste a URL", key="url_text", placeholder="http://sbi-secure-login.xyz/verify")
    if st.button("🔍 Analyze URL", type="primary", key="go_url"):
        run("url", st.session_state.url_text)

if st.session_state.history:
    with st.expander(f"🕘 Recent checks ({len(st.session_state.history)})"):
        st.dataframe(pd.DataFrame(st.session_state.history[:8]), hide_index=True)

st.divider()
st.caption("Mini project demo. Results are a risk estimate, not a guarantee - when unsure, verify using the "
           "official app or website.")
