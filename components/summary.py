import streamlit as st

from utils.financial_analyzer import generate_gemini_summary


SUMMARY_KEYS = [
    ("Revenue Analysis", "revenue"),
    ("Profitability Analysis", "profitability"),
    ("Risks", "risks"),
    ("Opportunities", "opportunities"),
    ("Investment Outlook", "outlook"),
]


def render_summary(summary: dict, report_text: str):
    st.markdown('<div class="section-title"><h2>Executive Summary</h2><span>Board-ready narrative</span></div>', unsafe_allow_html=True)

    if not report_text:
        st.info("Upload a report first to generate an executive summary.")
        return

    if st.session_state.get("use_gemini", True):
        if st.button("Refresh with Gemini", use_container_width=True):
            with st.spinner("Gemini is preparing a sharper executive summary..."):
                gemini_summary = generate_gemini_summary(report_text)
                if gemini_summary.get("error"):
                    st.warning(gemini_summary["error"])
                else:
                    st.session_state.executive_summary.update(gemini_summary)
                    summary = st.session_state.executive_summary

    cols = st.columns(2)
    for index, (title, key) in enumerate(SUMMARY_KEYS):
        with cols[index % 2]:
            st.markdown(
                f"""
                <div class="glass-card summary-card">
                    <h3>{title}</h3>
                    <p>{summary.get(key, "Analysis will appear after upload.")}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
