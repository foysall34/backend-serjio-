
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from accounts.models import WhatsAppUser
from .serializers import RegisterSerializer

class RegisterView(APIView):
    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(
                {
                    "message": "Registration successful. Please wait for admin approval."
                },
                status=status.HTTP_201_CREATED,
            )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)





from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.exceptions import AuthenticationFailed


from rest_framework_simplejwt.views import TokenObtainPairView
from .serializers import LoginSerializer


class LoginView(TokenObtainPairView):
    serializer_class = LoginSerializer












# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import AllowAny

# class TwilioWhatsAppWebhook(APIView):
#     permission_classes = [AllowAny]

#     def post(self, request):
#         from_number = request.data.get("From")   
#         body = request.data.get("Body")       

#         print("FROM:", from_number)
#         print("TEXT:", body)

        
#         reply = f"You said: {body}"

        
#         return Response(
#             f"""
#             <Response>
#                 <Message>{reply}</Message>
#             </Response>
#             """,
#             content_type="application/xml"
#         )


from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
import os, threading, traceback

from .services import process_whatsapp_message
from .stt import voice_to_text
from .voice import text_to_voice
from .twilio_sender import send_whatsapp_voice

from django.http import HttpResponse
from rest_framework.views import APIView
from rest_framework.permissions import AllowAny
import os
import threading
import traceback

from .services import process_whatsapp_message
from .stt import voice_to_text
from .voice import text_to_voice
from .twilio_sender import send_whatsapp_voice

class TwilioWhatsAppWebhook(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        print("\n========== 🔔 WEBHOOK HIT ==========")
        try:
            from_number = request.data.get("From")
            body = (request.data.get("Body") or "").strip()

            num_media = int(request.data.get("NumMedia", 0))
            media_type = request.data.get("MediaContentType0")
            media_url = request.data.get("MediaUrl0")

            print("📞 FROM RAW:", from_number)
            print("💬 BODY RAW:", body)
            print("📎 NUM MEDIA:", num_media)
            print("🎧 MEDIA TYPE:", media_type)
            print("🔗 MEDIA URL:", media_url)

            if not from_number:
                print("⚠️ NO FROM NUMBER – EMPTY RESPONSE")
                return self.empty_response()

            phone = from_number.replace("whatsapp:", "")
            print("📱 CLEAN PHONE:", phone)

            # ---------- AUDIO MESSAGE ----------
            if num_media > 0 and media_type and media_type.startswith("audio"):
                print("🎤 AUDIO MESSAGE DETECTED")

                response = self.text_response(
                    "I received your voice message. Processing it now."
                )

                print("🚀 STARTING ASYNC VOICE THREAD")
                threading.Thread(
                    target=self.process_voice_async,
                    args=(phone, media_url),
                    daemon=True
                ).start()

                return response

            # ---------- /voice COMMAND ----------
            if body.lower().startswith("/voice"):
                print("🗣️ /voice COMMAND")

                clean_text = body.replace("/voice", "", 1).strip()
                print("✂️ CLEAN TEXT:", clean_text)

                chatbot_name, reply_text = process_whatsapp_message(
                    phone, clean_text
                )

                print("🤖 BOT NAME:", chatbot_name)
                print("🤖 BOT REPLY:", reply_text)

                voice_path = text_to_voice(reply_text)
                print("📂 VOICE PATH:", voice_path)

                voice_url = self.public_voice_url(voice_path)
                print("🌍 VOICE URL:", voice_url)

                return self.voice_response(voice_url)

            # ---------- NORMAL TEXT ----------
            print("📝 NORMAL TEXT FLOW")

            chatbot_name, reply_text = process_whatsapp_message(phone, body)
            print("🤖 BOT NAME:", chatbot_name)
            print("🤖 BOT REPLY:", reply_text)

            if not reply_text:
                print("❌ EMPTY BOT REPLY")
                reply_text = "Sorry, I couldn't generate a reply."

            user = WhatsAppUser.objects.get(phone=phone)
            print("👤 USER FOUND:", user.phone)
            print("👋 HAS RECEIVED WELCOME:", user.has_received_welcome)

            if user.has_received_welcome is False:
                final_reply = f"{chatbot_name}:\n{reply_text}"
                print("✨ FIRST MESSAGE – ADDING BOT NAME")
            else:
                final_reply = reply_text

            print("📤 FINAL TEXT RESPONSE:", final_reply)
            print("========== ✅ RESPONSE SENT ==========\n")

            return self.text_response(final_reply)

        except Exception as e:
            print("❌ WEBHOOK ERROR:", e)
            traceback.print_exc()
            return self.text_response(
                "Sorry, something went wrong. Please try again."
            )

    # -------------------------------------------------

    def process_voice_async(self, phone, media_url):
        print("\n========== 🎧 VOICE ASYNC START ==========")
        try:
            sid = os.getenv("TWILIO_SID")
            token = os.getenv("TWILIO_AUTH_TOKEN")

            # 🔐 Debug prints (SAFE)
            print("🔐 TWILIO SID:", sid)
            print("🔐 TWILIO AUTH TOKEN:", token[:6] + "****" if token else None)

            user_text = voice_to_text(
                media_url,
                auth=(sid, token),  # ✅ ONLY (sid, token)
            )

            print("📝 VOICE → TEXT:", user_text)

            chatbot_name, reply_text = process_whatsapp_message(phone, user_text)
            print("🤖 BOT REPLY (VOICE):", reply_text)

            voice_path = text_to_voice(reply_text)
            print("📂 VOICE PATH:", voice_path)

            voice_url = self.public_voice_url(voice_path)
            print("🌍 VOICE URL:", voice_url)

            send_whatsapp_voice(phone, voice_url)
            print("✅ VOICE SENT")

        except Exception as e:
            print("❌ VOICE ASYNC ERROR:", e)
            traceback.print_exc()

        print("========== 🎧 VOICE ASYNC END ==========\n")


    # -------------------------------------------------

    def public_voice_url(self, path: str) -> str:
        url = f"https://fed-where-theater-las.trycloudflare.com/{path}"
        print("🌐 PUBLIC URL GENERATED:", url)
        return url

    def text_response(self, text: str):
        print("📨 RETURNING TEXT XML")
        return HttpResponse(
            f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>
        <Body>{text}</Body>
    </Message>
</Response>
""",
            content_type="text/xml",
            status=200,
        )

    def voice_response(self, url: str):
        print("📨 RETURNING VOICE XML")
        return HttpResponse(
            f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
    <Message>
        <Media>{url}</Media>
    </Message>
</Response>
""",
            content_type="text/xml",
            status=200,
        )

    def empty_response(self):
        print("📭 EMPTY RESPONSE SENT")
        return HttpResponse(
            "<Response></Response>",
            content_type="text/xml",
            status=200,
        )




import stripe
from django.conf import settings
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import (
    WhatsAppUser,
    SubscriptionPlan,
    WhatsAppUserSubscription,
)

stripe.api_key = settings.STRIPE_SECRET_KEY


import stripe
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .models import SubscriptionPlan

stripe.api_key = settings.STRIPE_SECRET_KEY


@api_view(["POST"])
def create_stripe_payment(request):
    """
    Body:
    {
        "phone": "8801743418894",
        "plan": "starter" | "pro"
    }
    """

    phone = request.data.get("phone")
    plan_name = request.data.get("plan")

    if not phone or not plan_name:
        return Response({"error": "phone and plan required"}, status=400)

    plan = SubscriptionPlan.objects.get(name=plan_name)

    session = stripe.checkout.Session.create(
        mode="payment",
        payment_method_types=["card"],
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "unit_amount": int(plan.price * 100),
                    "product_data": {
                        "name": f"{plan.name.title()} Plan",
                        "description": f"{plan.billing_cycle} subscription",
                    },
                },
                "quantity": 1,
            }
        ],
        metadata={
            "phone": phone,
            "plan": plan.name,
        },
        success_url=settings.STRIPE_SUCCESS_URL,
        cancel_url=settings.STRIPE_CANCEL_URL,
    )

    return Response({
        "checkout_url": session.url
    })





from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
import stripe

from .models import WhatsAppUser, SubscriptionPlan, WhatsAppUserSubscription

stripe.api_key = settings.STRIPE_SECRET_KEY


@csrf_exempt
def stripe_webhook(request):
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

    try:
        event = stripe.Webhook.construct_event(
            payload,
            sig_header,
            settings.STRIPE_WEBHOOK_SECRET
        )
    except Exception as e:
        print("❌ Webhook signature error:", e)
        return HttpResponse(status=400)

    # CORRECT EVENT FOR CHECKOUT
    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]

        phone = session["metadata"].get("phone")
        plan_name = session["metadata"].get("plan")

        print("✅ Checkout completed:", phone, plan_name)

        if phone and plan_name:
            user, _ = WhatsAppUser.objects.get_or_create(phone=phone)
            plan = SubscriptionPlan.objects.get(name=plan_name)

            sub, _ = WhatsAppUserSubscription.objects.get_or_create(user=user)
            sub.plan = plan
            sub.questions_used = 0
            sub.is_active = True
            sub.save()

    return HttpResponse(status=200)







from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils.timezone import now
from datetime import timedelta
from django.db.models import Count


from .models import ChatMessage
from .models import (
    WhatsAppUser,
    WhatsAppUserSubscription,
)
from .utils import time_ago
@api_view(["GET"])
# @permission_classes([IsAuthenticated])
def admin_dashboard(request):
    today = now().date()

    # ===============================
    # 1️⃣ ACTIVE LEARNERS
    # ===============================
    total_users = WhatsAppUser.objects.count()

    last_7 = WhatsAppUser.objects.filter(
        created_at__date__gte=today - timedelta(days=7)
    ).count()

    prev_7 = WhatsAppUser.objects.filter(
        created_at__date__range=(
            today - timedelta(days=14),
            today - timedelta(days=7),
        )
    ).count()

    growth = (
        int(((last_7 - prev_7) / prev_7) * 100)
        if prev_7 > 0 else 0
    )

    # ===============================
    # 2️⃣ WEEKLY ACTIVITY
    # ===============================
    week_data = []

    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        count = (
            ChatMessage.objects
            .filter(created_at__date=day, role="user")
            .values("user")
            .distinct()
            .count()
        )
        week_data.append({
            "day": day.strftime("%a"),
            "count": count
        })

    # ===============================
    # 3️⃣ RECENT SUBSCRIBERS
    # ===============================
    subs = (
        WhatsAppUserSubscription.objects
        .filter(plan__name__in=["starter", "pro"], is_active=True)
        .select_related("user", "plan")
        .order_by("-start_date")[:5]
    )

    recent = []
    for s in subs:
        recent.append({
            "name": "WhatsApp User",
            "phone": s.user.phone[:5] + "****" + s.user.phone[-2:],
            "plan": s.plan.name.title(),
            "joined_ago": time_ago(s.start_date),
             "ends_on": (
            s.expires_at.strftime("%Y-%m-%d")
            if s.expires_at else "30 jan 2026"
        ),
          
        })

    return Response({
        "active_learners": {
            "count": total_users,
            "growth_percent": growth,
        },
        "weekly_activity": week_data,
        "recent_subscribers": recent,
    })



from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.shortcuts import get_object_or_404

from .models import BotProfile
from .serializers import BotSettingsSerializer


from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from django.shortcuts import get_object_or_404

from .models import BotProfile
from .serializers import BotSettingsSerializer


class BotSettingsView(APIView):
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get(self, request):
        """
        Load current bot settings
        """
        bot = BotProfile.objects.filter(owner=request.user).first()
        if not bot:
            return Response({}, status=204)

        serializer = BotSettingsSerializer(bot)
        return Response(serializer.data)

    def post(self, request):
        """
        Create OR Update bot (UPSERT)
        """
        bot = BotProfile.objects.filter(owner=request.user).first()

        if bot:
         
            serializer = BotSettingsSerializer(
                bot,
                data=request.data,
                partial=True
            )
            serializer.is_valid(raise_exception=True)
            serializer.save()

            return Response({
                "message": "Bot updated successfully",
                "data": serializer.data
            }, status=200)


        serializer = BotSettingsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        bot = serializer.save(owner=request.user)

        return Response({
            "message": "Bot created and published successfully",
            "data": BotSettingsSerializer(bot).data
        }, status=201)

    def put(self, request):
        """
        Explicit update bot settings
        """
        bot = get_object_or_404(BotProfile, owner=request.user)

        serializer = BotSettingsSerializer(
            bot,
            data=request.data,
            partial=True
        )
        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response({
            "message": "Bot settings updated successfully",
            "data": serializer.data
        })



from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .serializers import UserProfileSerializer
@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def user_profile(request):
    user = request.user

    # -------- GET --------
    if request.method == "GET":
        serializer = UserProfileSerializer(user)
        return Response(serializer.data)

    # -------- PATCH --------
    serializer = UserProfileSerializer(
        user,
        data=request.data,
        partial=True
    )

    if serializer.is_valid():
        serializer.save()
        return Response(serializer.data)

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )





from django.shortcuts import render
from django.http import HttpResponse


def stripe_success(request):
    """
    Stripe payment success landing page
    """
    return render(request, "stripe_success.html")
