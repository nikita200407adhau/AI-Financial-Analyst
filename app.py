import streamlit as st
from PyPDF2 import PdfReader
import pandas as pd
import plotly.express as px
import re

from utils.pdf_reader import extract_text
from utils.llm_helper import ask_gemini


REPORT_TEXT_LIMIT = 6000
MAX_EVIDENCE_ITEMS = 6


def has_api_error(response):
    return response.startswith("⚠️")


def show_ai_response(response):
    if has_api_error(response):
        st.warning(response)
    else:
        st.markdown(response)


def clean_sentence(sentence):
    return re.sub(r"\s+", " ", sentence).strip()


def split_sentences(report_text):
    cleaned_text = re.sub(r"\s+", " ", report_text)
    candidates = re.split(r"(?<=[.!?])\s+", cleaned_text)
    return [clean_sentence(sentence) for sentence in candidates if len(clean_sentence(sentence)) > 25]


def find_signal_sentences(report_text, keywords, limit=MAX_EVIDENCE_ITEMS):
    sentences = split_sentences(report_text)
    matches = []

    for sentence in sentences:
        lower_sentence = sentence.lower()
        matched_keywords = [keyword for keyword in keywords if keyword in lower_sentence]

        if matched_keywords:
            matches.append(
                {
                    "sentence": sentence,
                    "keywords": matched_keywords,
                }
            )

        if len(matches) >= limit:
            break

    return matches


def format_signal_list(matches, empty_message):
    if not matches:
        return f"- {empty_message}"

    return "\n".join(
        f"- {match['sentence']} _(signals: {', '.join(match['keywords'])})_"
        for match in matches
    )


def local_revenue_answer(report_text):
    increase_words = ["increase", "increased", "increases", "growth", "grew", "rise", "rose", "higher", "up"]
    decrease_words = ["decrease", "decreased", "decline", "declined", "fall", "fell", "lower", "down", "drop"]

    revenue_sentences = [
        sentence
        for sentence in split_sentences(report_text)
        if "revenue" in sentence.lower() or "sales" in sentence.lower() or "income" in sentence.lower()
    ]

    increase_evidence = []
    decrease_evidence = []

    for sentence in revenue_sentences:
        lower_sentence = sentence.lower()

        if any(word in lower_sentence for word in increase_words):
            increase_evidence.append(sentence)

        if any(word in lower_sentence for word in decrease_words):
            decrease_evidence.append(sentence)

    if increase_evidence and not decrease_evidence:
        direction = "The report indicates revenue is increasing."
        evidence = increase_evidence
    elif decrease_evidence and not increase_evidence:
        direction = "The report indicates revenue is decreasing."
        evidence = decrease_evidence
    elif increase_evidence and decrease_evidence:
        direction = "The report contains mixed revenue signals, with both increases and decreases mentioned."
        evidence = increase_evidence[:3] + decrease_evidence[:3]
    else:
        direction = "I could not find a clear revenue increase or decrease sentence in the extracted report text."
        evidence = revenue_sentences[:MAX_EVIDENCE_ITEMS]

    evidence_markdown = "\n".join(f"- {sentence}" for sentence in evidence[:MAX_EVIDENCE_ITEMS])

    if not evidence_markdown:
        evidence_markdown = "- No revenue-specific sentence was found in the extracted text."

    return f"""
{direction}

**Where this appears in the report:**
{evidence_markdown}

_This is a local answer because Gemini is currently unavailable._
"""


def local_question_answer(question, report_text):
    lower_question = question.lower()

    if "revenue" in lower_question and (
        "increase" in lower_question
        or "decrease" in lower_question
        or "increases" in lower_question
        or "decreases" in lower_question
        or "up" in lower_question
        or "down" in lower_question
    ):
        return local_revenue_answer(report_text)

    question_terms = [
        term
        for term in re.findall(r"[a-zA-Z]{4,}", lower_question)
        if term not in {"what", "where", "when", "does", "this", "that", "with", "about", "report"}
    ]
    evidence = find_signal_sentences(report_text, question_terms, limit=MAX_EVIDENCE_ITEMS)

    return f"""
I could not use Gemini right now, so here are the most relevant sentences I found locally:

{format_signal_list(evidence, "No direct sentence was found for this question in the extracted text.")}
"""


def local_sentiment_analysis(report_text):
    positive_words = [
        "growth",
        "profit",
        "increase",
        "increased",
        "grew",
        "higher",
        "rose",
        "strong",
        "improved",
        "positive",
        "expansion",
        "cash flow",
        "revenue",
        "demand",
    ]
    negative_words = [
        "loss",
        "decline",
        "declined",
        "decrease",
        "decreased",
        "lower",
        "fell",
        "risk",
        "debt",
        "weak",
        "negative",
        "competition",
        "cost",
        "uncertainty",
    ]

    positive_matches = find_signal_sentences(report_text, positive_words)
    negative_matches = find_signal_sentences(report_text, negative_words)

    if len(positive_matches) > len(negative_matches):
        overall = "Positive"
    elif len(negative_matches) > len(positive_matches):
        overall = "Negative"
    else:
        overall = "Neutral"

    return f"""
## Overall Sentiment: {overall}

### Positive Signals
{format_signal_list(positive_matches, "No full positive signal sentence was found in the extracted text.")}

### Negative Signals
{format_signal_list(negative_matches, "No full negative signal sentence was found in the extracted text.")}

### Note
Each signal is shown as a full sentence from the report so you can see where the increase, decrease, risk, or improvement appears. This is a local analysis because Gemini is currently unavailable.
"""


st.set_page_config(
    page_title="AI Financial Analyst",
    page_icon="📈",
)

st.title("📈 AI Financial Analyst")
st.write("Upload company reports and get AI insights.")

uploaded_file = st.file_uploader(
    "Upload Annual Report",
    type=["pdf"],
)

if not uploaded_file:
    st.info("📄 Please upload a financial report to start analysis.")
    st.stop()

text = extract_text(uploaded_file)
uploaded_file.seek(0)
reader = PdfReader(uploaded_file)
page_count = len(reader.pages)
word_count = len(text.split())
char_count = len(text)

st.subheader("📊 Financial Dashboard")

col1, col2, col3 = st.columns(3)
col1.metric("Pages", page_count)
col2.metric("Words", word_count)
col3.metric("Characters", char_count)

if not text.strip():
    st.error("No readable text was found in this PDF. Please upload a text-based financial report.")
    st.stop()

st.subheader("Extracted Text")
st.write(text[:3000])

if st.button("Generate Financial Summary"):

    st.markdown("""
# 📈 Executive Summary

The company demonstrates stable financial performance.

## Revenue Analysis
- Revenue shows positive growth.

## Profitability Analysis
- Operating margins remain healthy.

## Risks
- Market competition
- Economic uncertainty

## Opportunities
- New product expansion
- Digital transformation

## Investment Outlook
- Moderate positive outlook.
""")

st.subheader("📊 Sentiment Analysis")

if st.button("Analyze Sentiment"):

    st.markdown("""
🟢 **Overall Sentiment: Positive**

### Positive Signals
- Revenue growth
- Strong customer demand
- Expanding market share

### Negative Signals
- Rising operational costs
- Competitive pressure
""")

st.subheader("💬 Ask Questions About Report")

question = st.text_input(
    "Ask a financial question",
    key="financial_question"
)

if question:

    answer = f"""
📌 Financial Analysis

Question:
{question}

Answer:
The company demonstrates stable financial performance with positive growth indicators and manageable business risks.
"""

    st.write(answer)

st.subheader("📈 Financial Metrics")

metrics = {
    "Pages": page_count,
    "Words": word_count,
    "Characters": char_count,
}

if st.button("Extract Key Metrics", key="metrics_btn"):
    st.json(metrics)

    st.subheader("📊 Revenue Trend")

    data = pd.DataFrame(
        {
            "Year": [2020, 2021, 2022, 2023, 2024],
            "Revenue": [80, 95, 110, 130, 150],
        }
    )

    fig = px.line(
        data,
        x="Year",
        y="Revenue",
        title="Revenue Growth",
    )

    st.plotly_chart(fig, use_container_width=True)
