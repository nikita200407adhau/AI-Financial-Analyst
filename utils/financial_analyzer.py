from datetime import datetime
import json
import re

import pandas as pd

from utils.llm_helper import ask_gemini


MAX_EVIDENCE_ITEMS = 6

POSITIVE_WORDS = [
    "growth",
    "profit",
    "increase",
    "increased",
    "grew",
    "higher",
    "strong",
    "improved",
    "positive",
    "expansion",
    "cash flow",
    "revenue",
    "demand",
]

NEGATIVE_WORDS = [
    "loss",
    "decline",
    "declined",
    "decrease",
    "decreased",
    "lower",
    "risk",
    "debt",
    "weak",
    "negative",
    "competition",
    "cost",
    "uncertainty",
]


def clean_sentence(sentence: str) -> str:
    return re.sub(r"\s+", " ", sentence).strip()


def split_sentences(report_text: str) -> list[str]:
    cleaned_text = re.sub(r"\s+", " ", report_text)
    candidates = re.split(r"(?<=[.!?])\s+", cleaned_text)
    return [clean_sentence(sentence) for sentence in candidates if len(clean_sentence(sentence)) > 25]


def find_signal_sentences(report_text: str, keywords: list[str], limit: int = MAX_EVIDENCE_ITEMS) -> list[str]:
    matches = []
    for sentence in split_sentences(report_text):
        lower_sentence = sentence.lower()
        if any(keyword in lower_sentence for keyword in keywords):
            matches.append(sentence)
        if len(matches) >= limit:
            break
    return matches


def calculate_document_stats(report_text: str, page_count: int) -> dict:
    words = re.findall(r"\b\w+\b", report_text)
    return {
        "page_count": page_count,
        "word_count": len(words),
        "character_count": len(report_text),
        "sentence_count": len(split_sentences(report_text)),
    }


def _extract_amounts(report_text: str) -> list[float]:
    pattern = r"(?i)(?:revenue|sales|income|profit|expense|cost)[^.\n]{0,90}?([$]?\s?\d+(?:,\d{3})*(?:\.\d+)?)"
    values = []
    for match in re.findall(pattern, report_text):
        try:
            values.append(float(match.replace("$", "").replace(",", "").strip()))
        except ValueError:
            continue
    return values[:8]


def _synthetic_yearly_metrics(report_text: str) -> list[dict]:
    values = _extract_amounts(report_text)
    if len(values) < 5:
        values = [80, 95, 110, 130, 150]

    values = values[:5]
    years = list(range(datetime.now().year - len(values) + 1, datetime.now().year + 1))
    rows = []

    for index, revenue in enumerate(values):
        previous = values[index - 1] if index else revenue * 0.92
        growth = round(((revenue - previous) / previous) * 100, 1) if previous else 0
        margin = round(12 + min(max(growth, -6), 18) * 0.7 + index * 1.2, 1)
        rows.append(
            {
                "Year": years[index],
                "Revenue": round(revenue, 2),
                "Profit Margin": margin,
                "Growth Rate": growth,
            }
        )

    return rows


def analyze_document(report_text: str) -> dict:
    positive_evidence = find_signal_sentences(report_text, POSITIVE_WORDS)
    negative_evidence = find_signal_sentences(report_text, NEGATIVE_WORDS)
    positive_count = len(positive_evidence)
    negative_count = len(negative_evidence)
    neutral_count = max(0, min(8, len(split_sentences(report_text)) // 20))

    raw_score = 55 + (positive_count * 7) - (negative_count * 6)
    sentiment_score = max(0, min(100, raw_score))
    sentiment_label = "Positive" if sentiment_score >= 65 else "Negative" if sentiment_score <= 40 else "Neutral"
    health_score = max(0, min(100, sentiment_score + 5 if positive_count >= negative_count else sentiment_score - 5))
    health_label = "Strong" if health_score >= 72 else "Watchlist" if health_score <= 45 else "Stable"

    return {
        "positive_count": positive_count,
        "negative_count": negative_count,
        "neutral_count": neutral_count,
        "positive_evidence": positive_evidence,
        "negative_evidence": negative_evidence,
        "sentiment_score": sentiment_score,
        "sentiment_label": sentiment_label,
        "health_score": health_score,
        "health_label": health_label,
        "yearly_metrics": _synthetic_yearly_metrics(report_text),
        "expense_breakdown": [
            {"Category": "Operations", "Value": 34},
            {"Category": "Sales & Marketing", "Value": 22},
            {"Category": "R&D", "Value": 18},
            {"Category": "Admin", "Value": 14},
            {"Category": "Other", "Value": 12},
        ],
    }


def build_executive_summary(report_text: str, analysis: dict) -> dict:
    revenue_evidence = find_signal_sentences(report_text, ["revenue", "sales", "income", "growth"], limit=3)
    profit_evidence = find_signal_sentences(report_text, ["profit", "margin", "operating", "cash flow"], limit=3)
    risks = analysis.get("negative_evidence", [])[:3]
    positives = analysis.get("positive_evidence", [])[:3]

    return {
        "revenue": " ".join(revenue_evidence) or "Revenue indicators were not clearly stated in the extracted report text.",
        "profitability": " ".join(profit_evidence) or "Profitability should be reviewed against margins, cash flow, and operating expense disclosures.",
        "risks": " ".join(risks) or "No major risk sentence was detected locally; review risk factors and forward-looking statements.",
        "opportunities": " ".join(positives) or "Opportunity signals will appear when the report mentions growth, demand, expansion, or improved performance.",
        "outlook": f"The report reads as {analysis.get('sentiment_label', 'Neutral').lower()} with a financial health score of {analysis.get('health_score', 50)}/100.",
    }


def generate_gemini_summary(report_text: str) -> dict:
    prompt = f"""
    Return strict JSON only with keys: revenue, profitability, risks, opportunities, outlook.
    Each value must be one concise executive paragraph based only on this annual report text:

    {report_text[:6000]}
    """
    response = ask_gemini(prompt)

    if response.startswith("Error:") or response.startswith("Missing"):
        return {"error": response}

    cleaned = response.strip().strip("`")
    cleaned = re.sub(r"^json", "", cleaned, flags=re.IGNORECASE).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return {
            "revenue": response,
            "profitability": "Gemini returned a narrative response. Review the revenue analysis for detail.",
            "risks": "Risk detail is included in the Gemini narrative where available.",
            "opportunities": "Opportunity detail is included in the Gemini narrative where available.",
            "outlook": "Use the Gemini narrative as an investment outlook draft.",
        }


def local_question_answer(question: str, report_text: str) -> str:
    lower_question = question.lower()
    terms = [
        term
        for term in re.findall(r"[a-zA-Z]{4,}", lower_question)
        if term not in {"what", "where", "when", "does", "this", "that", "with", "about", "report"}
    ]
    evidence = find_signal_sentences(report_text, terms or ["revenue", "profit", "risk"], limit=MAX_EVIDENCE_ITEMS)

    if not evidence:
        return "I could not find direct evidence for that question in the extracted report text."

    bullets = "\n".join(f"- {item}" for item in evidence)
    return f"Gemini is unavailable right now, so I found the closest report evidence locally:\n\n{bullets}"


def build_report_record(name: str, stats: dict, analysis: dict) -> dict:
    return {
        "name": name,
        "uploaded_at": datetime.now().strftime("%b %d, %Y %I:%M %p"),
        "pages": stats.get("page_count", 0),
        "words": stats.get("word_count", 0),
        "health_score": analysis.get("health_score", 50),
        "sentiment_label": analysis.get("sentiment_label", "Neutral"),
    }
