# bot/services/quiz.py
from accounts.models import QuizQuestion, UserState


def start_quiz(user: UserState):
    question = QuizQuestion.objects.filter(language=user.language).order_by("?").first()
    if not question:
        return "❌ No quiz available."

    user.current_quiz_id = question.id
    user.save()

    return f"""
🎯 Quiz Time!

{question.question}

A) {question.option_a}
B) {question.option_b}
C) {question.option_c}

Reply with A / B / C
"""


def check_answer(user: UserState, answer: str):
    if not user.current_quiz_id:
        return "ℹ️ No active quiz. Type *quiz* to start."

    question = QuizQuestion.objects.get(id=user.current_quiz_id)

    if answer.upper() == question.correct:
        user.score += 1
        msg = "✅ Correct!"
    else:
        msg = f"❌ Wrong! Correct answer was {question.correct}"

    user.current_quiz_id = None
    user.save()

    return f"{msg}\n🎯 Your Score: {user.score}"
