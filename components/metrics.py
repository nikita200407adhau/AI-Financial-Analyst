import pandas as pd
import plotly.express as px
import streamlit as st


def _style_fig(fig):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,23,42,0.18)",
        font={"color": "#CBD5E1"},
        margin=dict(l=20, r=20, t=46, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    fig.update_xaxes(gridcolor="rgba(148,163,184,0.12)")
    fig.update_yaxes(gridcolor="rgba(148,163,184,0.12)")
    return fig


def render_metrics(analysis: dict):
    st.markdown('<div class="section-title"><h2>Financial Metrics</h2><span>Interactive analytics dashboard</span></div>', unsafe_allow_html=True)

    if not analysis:
        st.info("Upload a report first to view financial metrics.")
        return

    yearly = pd.DataFrame(analysis.get("yearly_metrics", []))
    expenses = pd.DataFrame(analysis.get("expense_breakdown", []))

    c1, c2 = st.columns(2)
    with c1:
        fig = px.line(yearly, x="Year", y="Revenue", markers=True, title="Revenue Trend", color_discrete_sequence=["#3B82F6"])
        st.plotly_chart(_style_fig(fig), use_container_width=True)
    with c2:
        fig = px.pie(expenses, values="Value", names="Category", hole=0.58, title="Expense Breakdown", color_discrete_sequence=["#3B82F6", "#22D3EE", "#22C55E", "#F59E0B", "#EF4444"])
        st.plotly_chart(_style_fig(fig), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.bar(yearly, x="Year", y="Profit Margin", title="Profit Margin", color="Profit Margin", color_continuous_scale=["#EF4444", "#F59E0B", "#22C55E"])
        st.plotly_chart(_style_fig(fig), use_container_width=True)
    with c4:
        fig = px.area(yearly, x="Year", y="Growth Rate", title="Growth Rate", color_discrete_sequence=["#22D3EE"])
        st.plotly_chart(_style_fig(fig), use_container_width=True)
