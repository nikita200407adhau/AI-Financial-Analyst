import streamlit as st

from utils.financial_analyzer import local_question_answer
from utils.llm_helper import ask_gemini


def _render_message(role: str, content: str):
    css_class = "chat-user" if role == "user" else "chat-ai"
    label = "You" if role == "user" else "FinSight AI"
    st.markdown(
        f"""
        <div class="chat-bubble {css_class}">
            <div style="font-weight:800;color:#F8FAFC;margin-bottom:.3rem;">{label}</div>
            <div>{content}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat(report_text: str):
    st.markdown('<div class="section-title"><h2>AI Q&A Assistant</h2><span>Ask report-specific questions</span></div>', unsafe_allow_html=True)

    if not report_text:
        st.info("Upload a report first to activate the assistant.")
        return

    st.markdown('<div class="glass-card"><div class="chat-window">', unsafe_allow_html=True)
    for message in st.session_state.chat_history[-12:]:
        _render_message(message["role"], message["content"])
    st.markdown("</div></div>", unsafe_allow_html=True)

    with st.form("qa_form", clear_on_submit=True):
        question = st.text_input("Ask a financial question", placeholder="What are the biggest margin risks in this report?")
        submitted = st.form_submit_button("Ask FinSight AI", use_container_width=True)

    if submitted and question.strip():
        st.session_state.chat_history.append({"role": "user", "content": question.strip()})
        context = report_text[: st.session_state.get("context_window", 6000)]
        prompt = f"""
        You are FinSight AI, a concise financial analyst. Answer using only the report context below.
        If the report does not contain the answer, say what evidence is missing.

        Report context:
        {context}

        Question:
        {question}
        """

        with st.spinner("FinSight AI is reviewing the report..."):
            if st.session_state.get("use_gemini", True):
                answer = ask_gemini(prompt)
                if answer.startswith("Error:") or answer.startswith("Missing"):
                    answer = local_question_answer(question, report_text)
            else:
                answer = local_question_answer(question, report_text)

        st.session_state.chat_history.append({"role": "assistant", "content": answer})
        st.rerun()
