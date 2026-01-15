# bot/services/feedback.py
from accounts.models import Feedback


def handle_feedback(text: str, phone: str):
    if text.startswith("rate"):
        try:
            rating = int(text.split()[-1])
            Feedback.objects.create(phone=phone, rating=rating)
            return "⭐ Thanks for rating us!"
        except:
            return "❌ Usage: rate 1-5"

    if text.startswith("feedback"):
        comment = text.replace("feedback", "").strip()
        Feedback.objects.create(phone=phone, comment=comment)
        return "🙏 Thanks for your feedback!"

    return None
