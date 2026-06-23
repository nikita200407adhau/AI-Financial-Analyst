import base64
from pathlib import Path

import streamlit as st
from streamlit_option_menu import option_menu


def _image_as_base64(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode("utf-8")


def render_sidebar(logo_path: Path) -> str:
    with st.sidebar:
        logo = _image_as_base64(logo_path)
        st.markdown(
            f"""
            <div style="display:flex;align-items:center;gap:.8rem;margin:.55rem 0 1.3rem;">
                <img src="data:image/png;base64,{logo}" style="width:42px;height:42px;border-radius:8px;" />
                <div>
                    <div style="font-weight:800;color:#F8FAFC;font-size:1.1rem;">FinSight AI</div>
                    <div style="color:#94A3B8;font-size:.78rem;">Financial intelligence</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        selected = option_menu(
            menu_title=None,
            options=[
                "Dashboard",
                "Upload Report",
                "Executive Summary",
                "Sentiment Analysis",
                "Financial Metrics",
                "AI Q&A Assistant",
                "Report History",
                "Settings",
            ],
            icons=[
                "speedometer2",
                "cloud-arrow-up",
                "file-earmark-text",
                "activity",
                "bar-chart-line",
                "chat-dots",
                "clock-history",
                "gear",
            ],
            menu_icon="cast",
            default_index=0,
            styles={
                "container": {"padding": "0", "background-color": "transparent"},
                "icon": {"color": "#93C5FD", "font-size": "16px"},
                "nav-link": {
                    "font-size": "0.94rem",
                    "font-weight": "650",
                    "color": "#CBD5E1",
                    "border-radius": "8px",
                    "margin": "0.18rem 0",
                    "padding": "0.78rem 0.9rem",
                },
                "nav-link-selected": {
                    "background": "linear-gradient(135deg, rgba(37,99,235,.95), rgba(59,130,246,.82))",
                    "color": "white",
                },
            },
        )

        st.markdown(
            """
            <div class="glass-card" style="margin-top:1.25rem;padding:.9rem;">
                <div style="color:#93C5FD;font-weight:800;font-size:.78rem;text-transform:uppercase;">Workspace</div>
                <div style="color:#E5E7EB;font-weight:700;margin-top:.35rem;">Investor Review</div>
                <div style="color:#94A3B8;font-size:.82rem;margin-top:.25rem;">Secure local PDF analysis</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    return selected
