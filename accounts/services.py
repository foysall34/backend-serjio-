from .models import (
    WhatsAppUser,
    ChatMessage,
    BotProfile,
    SubscriptionPlan,
    WhatsAppUserSubscription,
)
from .chatbot import ChatBot

STARTER_LINK = "https://genuine-cascaron-4ecdd6.netlify.app/pricing/"
PRO_LINK = "https://genuine-cascaron-4ecdd6.netlify.app/"


def get_or_create_subscription(user):
    sub, _ = WhatsAppUserSubscription.objects.get_or_create(
        user=user,
        defaults={
            "plan": SubscriptionPlan.objects.get(name="free")
        }
    )
    return sub


def process_whatsapp_message(phone: str, text: str):
    user, _ = WhatsAppUser.objects.get_or_create(phone=phone)
    subscription = get_or_create_subscription(user)

    bot_profile = BotProfile.objects.filter(is_active=True).first()
    chatbot_name = bot_profile.chatbot_name if bot_profile else "English Bot"

    # ===============================
    #  FREE PLAN LIMIT LOGIC
    # ===============================
    if subscription.plan.name == "free":

        # HARD BLOCK (after 10)
        if subscription.questions_used >= 10:
            return (
                chatbot_name,
                " You have reached your free limit (10 questions).\n\n"
                "Upgrade to continue learning:\n"
                f"Starter ($19/month): {STARTER_LINK}\n"
                f"Pro ($59/year): {PRO_LINK}"
            )

        #  SOFT WARNING at 7
        if subscription.questions_used == 7:
            warning_msg = (
                "You are close to your free limit.\n\n"
                "Upgrade now for unlimited learning:\n"
                f"Starter ($19/month): {STARTER_LINK}\n"
                f"Pro ($59/year): {PRO_LINK}"
            )

            subscription.questions_used += 1
            subscription.save(update_fields=["questions_used"])

            ChatMessage.objects.create(
                user=user,
                role="assistant",
                message=warning_msg
            )

            return chatbot_name, warning_msg

    # ===============================
    #  FIRST MESSAGE (ONLY ONCE)
    # ===============================
    if not user.has_received_welcome and bot_profile:
        user.has_received_welcome = True
        user.save(update_fields=["has_received_welcome"])

        subscription.questions_used += 1
        subscription.save(update_fields=["questions_used"])

        ChatMessage.objects.create(
            user=user,
            role="assistant",
            message=bot_profile.first_message
        )

        return chatbot_name, bot_profile.first_message

    # ===============================
    #  NORMAL CHAT FLOW
    # ===============================
    history = [
        {"role": m.role, "text": m.message}
        for m in ChatMessage.objects.filter(user=user).order_by("-id")[:20][::-1]
    ]

    bot = ChatBot()
    reply = bot.chat(text, {
        "name": "Student",
        "target_language": "English",
        "progress": "beginner",
        "topics": [],
        "history": history,
    })

    ChatMessage.objects.create(user=user, role="user", message=text)
    ChatMessage.objects.create(user=user, role="assistant", message=reply)

    subscription.questions_used += 1
    subscription.save(update_fields=["questions_used"])

    return chatbot_name, reply
