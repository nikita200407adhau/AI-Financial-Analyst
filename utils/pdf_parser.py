from dataclasses import dataclass
from io import BytesIO

import pdfplumber


@dataclass
class ParsedPDF:
    text: str
    page_count: int


def parse_pdf(uploaded_file) -> ParsedPDF:
    if uploaded_file is None:
        raise ValueError("Empty upload. Please choose a PDF annual report.")

    raw = uploaded_file.getvalue()
    if not raw:
        raise ValueError("Empty upload. Please choose a valid PDF file.")

    text_parts = []
    with pdfplumber.open(BytesIO(raw)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            if page_text:
                text_parts.append(page_text.strip())

        return ParsedPDF(text="\n\n".join(text_parts), page_count=len(pdf.pages))
