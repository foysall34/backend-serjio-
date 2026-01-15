# bot/services/router.py
from .language import detect_language
from .quiz import start_quiz, check_answer
from .feedback import handle_feedback
from accounts.models import UserState


def route_message(sender: str, text: str):
    user, _ = UserState.objects.get_or_create(phone=sender)

    if not user.language:
        user.language = detect_language(text)
        user.save()

    lower = text.lower().strip()

    if lower in ["hi", "hello"]:
        return "👋 Hello! Type *quiz* to play."

    if lower == "quiz":
        return start_quiz(user)

    if lower in ["a", "b", "c"]:
        return check_answer(user, lower)

    feedback_reply = handle_feedback(lower, sender)
    if feedback_reply:
        return feedback_reply

    return f"Echo: {text}"
