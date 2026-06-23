from pathlib import Path

import streamlit as st

from components.chat import render_chat
from components.dashboard import render_dashboard, render_hero, render_upload
from components.metrics import render_metrics
from components.sentiment import render_sentiment
from components.sidebar import render_sidebar
from components.summary import render_summary
from utils.financial_analyzer import (
    analyze_document,
    build_executive_summary,
    build_report_record,
    calculate_document_stats,
)
from utils.pdf_parser import parse_pdf


APP_ROOT = Path(__file__).parent


def load_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --bg: #0F172A;
            --panel: rgba(15, 23, 42, 0.72);
            --panel-strong: rgba(30, 41, 59, 0.88);
            --border: rgba(148, 163, 184, 0.18);
            --text: #E5E7EB;
            --muted: #94A3B8;
            --accent: #3B82F6;
            --accent-2: #22D3EE;
            --success: #22C55E;
            --warning: #F59E0B;
            --danger: #EF4444;
        }

        html, body, [class*="css"] {
            font-family: 'Inter', sans-serif;
        }

        .stApp {
            background:
                radial-gradient(circle at 20% 0%, rgba(59, 130, 246, 0.16), transparent 26rem),
                radial-gradient(circle at 84% 12%, rgba(34, 211, 238, 0.10), transparent 25rem),
                linear-gradient(180deg, #0F172A 0%, #111827 55%, #020617 100%);
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: rgba(2, 6, 23, 0.92);
            border-right: 1px solid var(--border);
        }

        .main .block-container {
            max-width: 1440px;
            padding-top: 1.5rem;
            padding-bottom: 3rem;
        }

        h1, h2, h3 {
            letter-spacing: 0;
        }

        .glass-card {
            background: linear-gradient(145deg, rgba(30, 41, 59, 0.84), rgba(15, 23, 42, 0.68));
            border: 1px solid var(--border);
            border-radius: 8px;
            box-shadow: 0 24px 60px rgba(2, 6, 23, 0.26);
            padding: 1.15rem;
            transition: transform 180ms ease, border-color 180ms ease, background 180ms ease;
            backdrop-filter: blur(16px);
        }

        .glass-card:hover {
            transform: translateY(-2px);
            border-color: rgba(59, 130, 246, 0.42);
            background: linear-gradient(145deg, rgba(30, 41, 59, 0.92), rgba(15, 23, 42, 0.78));
        }

        .hero-shell {
            position: relative;
            overflow: hidden;
            min-height: 420px;
            border-radius: 8px;
            padding: clamp(1.25rem, 4vw, 3rem);
            border: 1px solid rgba(96, 165, 250, 0.24);
            background:
                linear-gradient(90deg, rgba(15, 23, 42, 0.96) 0%, rgba(15, 23, 42, 0.82) 43%, rgba(15, 23, 42, 0.20) 100%),
                var(--hero-image);
            background-size: cover;
            background-position: center right;
            box-shadow: inset 0 1px 0 rgba(255,255,255,0.08), 0 28px 80px rgba(2, 6, 23, 0.36);
            display: flex;
            align-items: center;
        }

        .hero-content {
            max-width: 620px;
            position: relative;
            z-index: 2;
        }

        .eyebrow {
            color: #93C5FD;
            font-size: 0.78rem;
            font-weight: 700;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            margin-bottom: 0.7rem;
        }

        .hero-title {
            font-size: clamp(2.4rem, 6vw, 5.4rem);
            line-height: 0.98;
            font-weight: 800;
            margin: 0 0 1rem;
            color: white;
        }

        .hero-copy {
            color: #CBD5E1;
            font-size: clamp(1rem, 2vw, 1.2rem);
            line-height: 1.7;
            max-width: 520px;
        }

        .pill-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.6rem;
            margin-top: 1.25rem;
        }

        .pill {
            border: 1px solid rgba(148, 163, 184, 0.22);
            color: #BFDBFE;
            background: rgba(15, 23, 42, 0.58);
            border-radius: 999px;
            padding: 0.45rem 0.7rem;
            font-size: 0.82rem;
            font-weight: 600;
        }

        .section-title {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
            margin: 1.4rem 0 0.85rem;
        }

        .section-title h2 {
            font-size: 1.35rem;
            margin: 0;
            color: #F8FAFC;
        }

        .section-title span {
            color: var(--muted);
            font-size: 0.9rem;
        }

        .kpi-card {
            min-height: 132px;
        }

        .kpi-label {
            color: var(--muted);
            font-size: 0.82rem;
            font-weight: 600;
            margin-bottom: 0.45rem;
        }

        .kpi-value {
            color: #F8FAFC;
            font-size: clamp(1.75rem, 4vw, 2.45rem);
            font-weight: 800;
            margin-bottom: 0.35rem;
        }

        .kpi-delta {
            color: #93C5FD;
            font-size: 0.84rem;
            font-weight: 600;
        }

        .summary-card h3 {
            color: #F8FAFC;
            font-size: 1.03rem;
            margin: 0 0 0.6rem;
        }

        .summary-card p {
            color: #CBD5E1;
            line-height: 1.65;
            margin: 0;
        }

        .status-dot {
            display: inline-flex;
            align-items: center;
            gap: 0.45rem;
            color: #CBD5E1;
            padding: 0.7rem 0.8rem;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.54);
            font-weight: 650;
        }

        .status-dot::before {
            content: "";
            width: 0.65rem;
            height: 0.65rem;
            border-radius: 50%;
            background: var(--dot-color, #94A3B8);
        }

        .upload-panel {
            border: 1px dashed rgba(96, 165, 250, 0.42);
            border-radius: 8px;
            background: rgba(15, 23, 42, 0.55);
            padding: 1.25rem;
        }

        .chat-window {
            max-height: 440px;
            overflow-y: auto;
            padding: 0.5rem 0.25rem;
        }

        .chat-bubble {
            padding: 0.85rem 1rem;
            border-radius: 8px;
            margin: 0.65rem 0;
            line-height: 1.62;
            border: 1px solid var(--border);
        }

        .chat-user {
            background: rgba(59, 130, 246, 0.20);
            margin-left: 14%;
            color: #DBEAFE;
        }

        .chat-ai {
            background: rgba(30, 41, 59, 0.78);
            margin-right: 14%;
            color: #E5E7EB;
        }

        div.stButton > button, div.stDownloadButton > button {
            border-radius: 8px;
            border: 1px solid rgba(96, 165, 250, 0.35);
            background: linear-gradient(135deg, #2563EB, #3B82F6);
            color: white;
            font-weight: 700;
            transition: transform 160ms ease, box-shadow 160ms ease;
        }

        div.stButton > button:hover, div.stDownloadButton > button:hover {
            transform: translateY(-1px);
            box-shadow: 0 14px 30px rgba(37, 99, 235, 0.28);
            border-color: rgba(147, 197, 253, 0.72);
        }

        div[data-testid="stFileUploader"] {
            background: rgba(15, 23, 42, 0.35);
            border-radius: 8px;
        }

        .stProgress > div > div {
            background-color: #3B82F6;
        }

        @media (max-width: 800px) {
            .hero-shell {
                min-height: 560px;
                align-items: flex-start;
                background-position: center bottom;
            }

            .chat-user, .chat-ai {
                margin-left: 0;
                margin-right: 0;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def initialize_state():
    defaults = {
        "report_text": "",
        "report_name": "",
        "report_stats": {},
        "analysis": {},
        "executive_summary": {},
        "chat_history": [],
        "report_history": [],
    }

    for key, value in defaults.items():
        st.session_state.setdefault(key, value)


def process_upload(uploaded_file):
    if uploaded_file is None:
        return

    try:
        parsed = parse_pdf(uploaded_file)
    except ValueError as exc:
        st.error(str(exc))
        return
    except Exception as exc:
        st.error(f"Invalid PDF or unreadable file: {exc}")
        return

    if not parsed.text.strip():
        st.error("No readable text was found in this PDF. Please upload a text-based annual report.")
        return

    stats = calculate_document_stats(parsed.text, parsed.page_count)
    analysis = analyze_document(parsed.text)
    summary = build_executive_summary(parsed.text, analysis)

    st.session_state.report_text = parsed.text
    st.session_state.report_name = uploaded_file.name
    st.session_state.report_stats = stats
    st.session_state.analysis = analysis
    st.session_state.executive_summary = summary

    record = build_report_record(uploaded_file.name, stats, analysis)
    history = [item for item in st.session_state.report_history if item["name"] != uploaded_file.name]
    st.session_state.report_history = [record] + history[:5]


def render_settings():
    st.markdown('<div class="section-title"><h2>Settings</h2><span>Runtime configuration</span></div>', unsafe_allow_html=True)
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.toggle("Use Gemini when available", value=True, key="use_gemini")
    st.selectbox("Gemini model", ["gemini-2.0-flash", "gemini-1.5-flash"], key="gemini_model")
    st.slider("Report context window", min_value=2000, max_value=12000, value=6000, step=500, key="context_window")
    st.info("Set GOOGLE_API_KEY in your local .env file. The app will keep working with local analysis when Gemini is unavailable.")
    st.markdown("</div>", unsafe_allow_html=True)


def render_history():
    st.markdown('<div class="section-title"><h2>Report History</h2><span>Recent uploads</span></div>', unsafe_allow_html=True)

    if not st.session_state.report_history:
        st.info("Upload a PDF report to start building history.")
        return

    for record in st.session_state.report_history:
        st.markdown(
            f"""
            <div class="glass-card">
                <div style="display:flex;justify-content:space-between;gap:1rem;flex-wrap:wrap;">
                    <div>
                        <h3 style="margin:0;color:#F8FAFC;">{record["name"]}</h3>
                        <p style="margin:.35rem 0 0;color:#94A3B8;">{record["uploaded_at"]}</p>
                    </div>
                    <div style="color:#DBEAFE;font-weight:700;">Health {record["health_score"]}/100</div>
                </div>
                <p style="color:#CBD5E1;margin:.8rem 0 0;">
                    {record["pages"]} pages · {record["words"]:,} words · {record["sentiment_label"]} sentiment
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def main():
    st.set_page_config(
        page_title="FinSight AI",
        page_icon=str(APP_ROOT / "assets" / "logo.png"),
        layout="wide",
        initial_sidebar_state="expanded",
    )

    initialize_state()
    load_css()

    page = render_sidebar(APP_ROOT / "assets" / "logo.png")
    hero_path = APP_ROOT / "assets" / "hero.png"

    if page == "Dashboard":
        render_hero(hero_path)
        uploaded_file = render_upload()
        process_upload(uploaded_file)
        render_dashboard(st.session_state.report_stats, st.session_state.analysis)
    elif page == "Upload Report":
        uploaded_file = render_upload(expanded=True)
        process_upload(uploaded_file)
        render_dashboard(st.session_state.report_stats, st.session_state.analysis)
    elif page == "Executive Summary":
        render_summary(st.session_state.executive_summary, st.session_state.report_text)
    elif page == "Sentiment Analysis":
        render_sentiment(st.session_state.analysis)
    elif page == "Financial Metrics":
        render_metrics(st.session_state.analysis)
    elif page == "AI Q&A Assistant":
        render_chat(st.session_state.report_text)
    elif page == "Report History":
        render_history()
    elif page == "Settings":
        render_settings()


if __name__ == "__main__":
    main()
