# bot/services/language.py
from langdetect import detect
from accounts.constants import SUPPORTED_LANGS, DEFAULT_LANG


def detect_language(text: str) -> str:
    try:
        lang = detect(text)
        return lang if lang in SUPPORTED_LANGS else DEFAULT_LANG
    except Exception:
        return DEFAULT_LANG


def translate(text: str, target_lang: str) -> str:
    # 🔹 placeholder (later use Gemini / Google Translate)
    return text
