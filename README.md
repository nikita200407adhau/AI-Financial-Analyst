# FinSight AI

FinSight AI is a premium Streamlit SaaS-style platform for AI-powered annual report analysis. Upload a PDF and get executive summaries, sentiment analytics, financial KPI cards, interactive charts, and a report-aware Q&A assistant.

## Features

- Modern dark SaaS interface with glassmorphism cards
- Sidebar navigation across dashboard, upload, summaries, sentiment, metrics, Q&A, history, and settings
- PDF extraction with `pdfplumber`
- Gemini-powered executive summary and Q&A when `GOOGLE_API_KEY` is available
- Local fallback analysis for quota, missing key, or API errors
- Plotly gauge, donut, line, bar, and area charts
- ChatGPT-style report Q&A interface

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
```

Add your Gemini API key to `.env`:

```bash
GOOGLE_API_KEY=your_google_api_key_here
```

Run the app:

```bash
streamlit run app.py
```

## Project Structure

```text
AI-Financial-Analyst/
├── app.py
├── assets/
│   ├── logo.png
│   └── hero.png
├── components/
├── utils/
├── .streamlit/
├── requirements.txt
└── README.md
```
