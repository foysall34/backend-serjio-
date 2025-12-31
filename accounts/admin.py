
from django.contrib import admin
from django.core.mail import send_mail
from .models import User  , ChatMessage , WhatsAppUser , WhatsAppUserSubscription , SubscriptionPlan
from .models import (

    WhatsAppUser,
    ChatMessage,
    BotProfile,
    KnowledgeBase
)
admin.site.register(SubscriptionPlan)
admin.site.register(WhatsAppUserSubscription)
admin.site.register(WhatsAppUser)
admin.site.register(ChatMessage)
admin.site.register(BotProfile)
admin.site.register(KnowledgeBase)




@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = (
        "email",
        "full_name",
        "is_approved",
        "is_staff",
    )

    list_filter = ("is_approved", "role")
    search_fields = ("email", "full_name")
    readonly_fields = ("date_joined",)

    def save_model(self, request, obj, form, change):

        was_approved = False
        if obj.pk:
            was_approved = User.objects.get(pk=obj.pk).is_approved

        super().save_model(request, obj, form, change)


        if not was_approved and obj.is_approved:
            send_mail(
                subject="Your account has been approved 🎉",
                message=(
                    f"Hello {obj.full_name},\n\n"
                    "Your account has been approved by the admin.\n"
                    "You can now log in to your dashboard.\n\n"
                    "Best regards,\n"
                    "Team Serjio"
                ),
                from_email="no-reply@serjio.com",
                recipient_list=[obj.email],
                fail_silently=True,
            )
