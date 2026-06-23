import base64
from pathlib import Path

import streamlit as st


def _asset_url(path: Path) -> str:
    encoded = base64.b64encode(path.read_bytes()).decode("utf-8")
    return f"url(data:image/png;base64,{encoded})"


def render_hero(hero_path: Path):
    st.markdown(
        f"""
        <div class="hero-shell" style="--hero-image:{_asset_url(hero_path)};">
            <div class="hero-content">
                <div class="eyebrow">Enterprise financial intelligence</div>
                <h1 class="hero-title">FinSight AI</h1>
                <p class="hero-copy">Upload annual reports and get AI-powered financial insights in seconds.</p>
                <div class="pill-row">
                    <span class="pill">PDF intelligence</span>
                    <span class="pill">Executive-ready summaries</span>
                    <span class="pill">Gemini-powered Q&A</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_upload(expanded: bool = False):
    if expanded:
        st.markdown('<div class="section-title"><h2>Upload Report</h2><span>PDF annual reports only</span></div>', unsafe_allow_html=True)

    st.markdown('<div class="upload-panel">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drag and drop a financial report PDF",
        type=["pdf"],
        accept_multiple_files=False,
        help="Upload a text-based annual report, quarterly filing, or investor report.",
    )

    if uploaded_file:
        progress = st.progress(0, text="Reading PDF")
        progress.progress(42, text="Extracting text")
        progress.progress(76, text="Running local analytics")
        progress.progress(100, text="Upload complete")
        st.success(f"{uploaded_file.name} uploaded successfully.")
    else:
        st.caption("No report uploaded yet. The dashboard will populate after a valid PDF is added.")

    st.markdown("</div>", unsafe_allow_html=True)
    return uploaded_file


def _kpi(label: str, value: str, delta: str):
    st.markdown(
        f"""
        <div class="glass-card kpi-card">
            <div class="kpi-label">{label}</div>
            <div class="kpi-value">{value}</div>
            <div class="kpi-delta">{delta}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dashboard(stats: dict, analysis: dict):
    st.markdown('<div class="section-title"><h2>Dashboard</h2><span>Portfolio-grade report snapshot</span></div>', unsafe_allow_html=True)

    pages = stats.get("page_count", 0)
    words = stats.get("word_count", 0)
    sentiment = analysis.get("sentiment_score", 50)
    health = analysis.get("health_score", 50)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        _kpi("Total Pages", f"{pages:,}", "Parsed from uploaded PDF")
    with col2:
        _kpi("Word Count", f"{words:,}", "Readable report text")
    with col3:
        _kpi("Sentiment Score", f"{sentiment}/100", analysis.get("sentiment_label", "Neutral"))
    with col4:
        _kpi("Financial Health Score", f"{health}/100", analysis.get("health_label", "Developing"))

    if not stats:
        st.info("Upload a PDF report to activate KPIs, summaries, charts, and AI Q&A.")
