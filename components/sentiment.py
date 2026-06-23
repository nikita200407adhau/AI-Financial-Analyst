import plotly.graph_objects as go
import streamlit as st


def render_sentiment(analysis: dict):
    st.markdown('<div class="section-title"><h2>Sentiment Analysis</h2><span>Signals extracted from report language</span></div>', unsafe_allow_html=True)

    if not analysis:
        st.info("Upload a report first to view sentiment analytics.")
        return

    score = analysis.get("sentiment_score", 50)
    label = analysis.get("sentiment_label", "Neutral")

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=score,
            title={"text": f"{label} Sentiment", "font": {"color": "#E5E7EB", "size": 18}},
            number={"font": {"color": "#F8FAFC", "size": 42}},
            gauge={
                "axis": {"range": [0, 100], "tickcolor": "#94A3B8"},
                "bar": {"color": "#3B82F6"},
                "bgcolor": "rgba(15,23,42,0.2)",
                "borderwidth": 1,
                "bordercolor": "rgba(148,163,184,0.25)",
                "steps": [
                    {"range": [0, 40], "color": "rgba(239,68,68,0.28)"},
                    {"range": [40, 65], "color": "rgba(245,158,11,0.24)"},
                    {"range": [65, 100], "color": "rgba(34,197,94,0.24)"},
                ],
            },
        )
    )
    fig.update_layout(
        height=360,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font={"color": "#CBD5E1"},
        margin=dict(l=30, r=30, t=40, b=10),
    )

    left, right = st.columns([1.25, 1])
    with left:
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.markdown(
            f"""
            <div class="glass-card">
                <div class="status-dot" style="--dot-color:#22C55E;">Positive signals: {analysis.get("positive_count", 0)}</div>
                <div style="height:.7rem;"></div>
                <div class="status-dot" style="--dot-color:#F59E0B;">Neutral signals: {analysis.get("neutral_count", 0)}</div>
                <div style="height:.7rem;"></div>
                <div class="status-dot" style="--dot-color:#EF4444;">Negative signals: {analysis.get("negative_count", 0)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown('<div class="section-title"><h2>Evidence</h2><span>Matched report statements</span></div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Positive Evidence**")
        for item in analysis.get("positive_evidence", [])[:5]:
            st.markdown(f"- {item}")
    with col2:
        st.markdown("**Risk Evidence**")
        for item in analysis.get("negative_evidence", [])[:5]:
            st.markdown(f"- {item}")
