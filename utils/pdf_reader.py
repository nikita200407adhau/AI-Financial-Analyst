from utils.pdf_parser import parse_pdf


def extract_text(pdf_file):
    parsed = parse_pdf(pdf_file)
    return parsed.text
