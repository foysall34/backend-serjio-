from django.urls import path
from .views import (
    BotSettingsView,
    RegisterView,
    LoginView,
    TwilioWhatsAppWebhook,
    admin_dashboard,
    create_stripe_payment,
    stripe_success,
    user_profile,

)

urlpatterns = [
    path("register/", RegisterView.as_view()),
    path("login/", LoginView.as_view()),
    path("twilio/whatsapp/webhook/", TwilioWhatsAppWebhook.as_view()),
    path("stripe/create-payment/", create_stripe_payment, name="create_stripe_payment"),
    path('stripe/webhook/', create_stripe_payment, name='stripe_webhook'),
    path("admin/dashboard/", admin_dashboard , name="admin_dashboard"),
    path("bot/settings/", BotSettingsView.as_view()),
    path("user/profile/", user_profile),
    path("stripe/success/", stripe_success),

 
]





