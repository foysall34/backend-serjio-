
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












from django.http import HttpResponse

from django.views.decorators.csrf import csrf_exempt
 
VERIFY_TOKEN = "serjio_whatsapp_verify_2025"
 
@csrf_exempt

def meta_webhook(request):

    if request.method == "GET":

        mode = request.GET.get("hub.mode")

        token = request.GET.get("hub.verify_token")

        challenge = request.GET.get("hub.challenge")
 
        if mode == "subscribe" and token == VERIFY_TOKEN:

            return HttpResponse(challenge, status=200)
        else:

            return HttpResponse("Verification failed", status=403)

    if request.method == "POST":
        return HttpResponse("EVENT_RECEIVED", status=200)





#  AI language chatbot --------------------------------------
def send_text_message(phone, text):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/messages"

    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": phone,
        "type": "text",
        "text": {"body": text}
    }

    requests.post(url, headers=headers, json=payload)


import json
import time
import requests
import os

from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from dotenv import load_dotenv

# Load env vars
load_dotenv()




# API_TOKEN='384d8c439f6c80d9d3a16fa2f26ab415f939da5a42ab4391cf9a44af6edebc9a'
# API_BASE_URL='https://wasenderapi.com/api'
# VERIFY_TOKEN='e3292b903698b1eeb6735d14c272c7f5'

# simple in-memory dedup (same as Flask)
processed_messages = set()








def handle_bot_logic(sender, text):
    lower_text = text.lower().strip()
    print("🤖 Processing logic for:", lower_text)

    if lower_text in ["hi", "hello"]:
        reply_text = "Hello from Python! 🐍 Your bot is now running on Django."
    elif lower_text == "status":
        reply_text = "Python bot is online and working! ✅"
    else:
        reply_text = f"Echo: {text}"

    send_text_message(sender, reply_text)



import requests
import json
import time





API_BASE_URL = os.getenv("API_BASE_URL")
API_TOKEN = os.getenv("API_TOKEN")


def send_text_message(recipient: str, text: str):
    url = f"{API_BASE_URL}/send-message"

    headers = {
        "Authorization": f"Bearer {API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "to": recipient,
        "text": text,
    }

    print("\n================= 📤 SENDING MESSAGE =================")
    print("⏰ Time      :", time.strftime("%Y-%m-%d %H:%M:%S"))
    print("📞 Recipient :", recipient)
    print("📝 Text      :", text)
    print("🌐 URL       :", url)
    print("🔐 Headers   :", headers)
    print("📦 Payload   :", json.dumps(payload, indent=2))
    print("======================================================")

    try:
        res = requests.post(url, json=payload, headers=headers, timeout=10)

        print("\n================= 📥 API RESPONSE ====================")
        print("📡 Status    :", res.status_code)
        print("📄 Response  :", res.text)
        print("======================================================")

        if res.status_code in (200, 201):
            print("✅ Message sent successfully\n")
        else:
            print("❌ API returned error\n")

    except requests.exceptions.Timeout:
        print("⏱️ ERROR: Request timed out\n")
    except requests.exceptions.ConnectionError:
        print("🌐 ERROR: Network connection issue\n")
    except Exception as e:
        print("🔥 UNKNOWN ERROR:", str(e), "\n")


# bot/views.py
import json
from django.http import HttpResponse
from django.views.decorators.csrf import csrf_exempt
from accounts.services.router import route_message
from accounts.services.sender import send_text_message


@csrf_exempt
def meta_webhook(request):
    if request.method != "POST":
        return HttpResponse("OK")

    try:
        data = json.loads(request.body.decode())
        incoming = data.get("data", {}).get("messages", {})

        text = incoming.get("messageBody")
        sender = incoming.get("remoteJid")

        if not text or not sender:
            return HttpResponse("NO_MESSAGE")

        reply = route_message(sender, text)
        send_text_message(sender, reply)

    except Exception as e:
        print("🔥 WEBHOOK ERROR:", str(e))

    return HttpResponse("EVENT_RECEIVED")



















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
