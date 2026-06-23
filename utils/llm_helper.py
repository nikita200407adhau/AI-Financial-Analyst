import os

import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")


def _get_model(model_name: str | None = None):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        return None, "Missing GOOGLE_API_KEY. Add it to your local .env file to enable Gemini."

    genai.configure(api_key=api_key)
    return genai.GenerativeModel(model_name or DEFAULT_MODEL), None


def ask_gemini(prompt: str, model_name: str | None = None) -> str:
    model, error = _get_model(model_name)
    if error:
        return error

    try:
        response = model.generate_content(prompt)
        return getattr(response, "text", "") or "Error: Gemini returned an empty response."
    except Exception as e:
        message = str(e)
        if "quota" in message.lower() or "429" in message:
            return "Error: Gemini API quota exceeded. Please wait, upgrade quota, or use local analysis."
        return f"Error: {message}"
