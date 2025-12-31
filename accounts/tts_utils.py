import re

def clean_text_for_tts(text: str) -> str:
    """
    Remove markdown, stars, emojis, and weird symbols
    so TTS sounds natural
    """

    if not text:
        return ""


    text = re.sub(r"\*+", "", text)


    text = re.sub(r"[`_]", "", text)


    text = re.sub(
        r"[^\w\s.,?!']", 
        "", 
        text,
        flags=re.UNICODE
    )

 
    text = re.sub(r"\s+", " ", text).strip()

    return text
