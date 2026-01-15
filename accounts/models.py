# accounts/models.py
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):

    ROLE_CHOICES = (
        ("admin", "Administrator"),
        ("manager", "Manager"),
        ("staff", "Staff"),
    )

    LANGUAGE_CHOICES = (
        ("en", "English"),
        ("bn", "Bangla"),
    )

    email = models.EmailField(unique=True)
    profile_image = models.ImageField(
        upload_to="profiles/",
        null=True,
        blank=True
    )

    full_name = models.CharField(max_length=100)
    organization_name = models.CharField(max_length=255)

    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="admin")
    primary_language = models.CharField(max_length=10, choices=LANGUAGE_CHOICES, default="en")

    whatsapp_number = models.CharField(max_length=20, blank=True, null=True)
    terms_accepted = models.BooleanField(default=False)

    is_active = models.BooleanField(default=True)      # Django auth
    is_approved = models.BooleanField(default=False)   # Admin approval
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)

    date_joined = models.DateTimeField(auto_now_add=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def __str__(self):
        return self.email




class BotProfile(models.Model):
    CONVERSATION_STYLE = [
        ("friendly", "Friendly"),
        ("formal", "Formal"),
        ("teacher", "Teacher"),
        ("coach", "Coach"),
    ]

    owner = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="bot" ,null=True
    )
 
    chatbot_name = models.CharField(max_length=100)
    first_message = models.TextField()
    conversation_style = models.CharField(
        max_length=20,
        choices=CONVERSATION_STYLE,
        default="friendly"
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.chatbot_name} ({self.owner.email})"


class KnowledgeBase(models.Model):
    bot = models.ForeignKey(
        BotProfile,
        on_delete=models.CASCADE,
        related_name="knowledge_files"
    )

    title = models.CharField(max_length=255)
    file = models.FileField(upload_to="knowledge_base/")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title




# -------------------------------------  For BOT --------------------------------

from django.db import models

class WhatsAppUser(models.Model):
    phone = models.CharField(max_length=30, unique=True)
    has_received_welcome = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.phone


class ChatMessage(models.Model):
    ROLE_CHOICES = (
        ("user", "User"),
        ("assistant", "Assistant"),
    )

    user = models.ForeignKey(WhatsAppUser, on_delete=models.CASCADE)
    role = models.CharField(max_length=10, choices=ROLE_CHOICES)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)





# subscription models ---------------------------


class SubscriptionPlan(models.Model):
    PLAN_CHOICES = (
        ("free", "Free"),
        ("starter", "Starter"),
        ("pro", "Pro"),
    )

    BILLING_CHOICES = (
        ("lifetime", "Lifetime"),
        ("monthly", "Monthly"),
        ("yearly", "Yearly"),
    )

    name = models.CharField(max_length=20, choices=PLAN_CHOICES, unique=True)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    billing_cycle = models.CharField(max_length=20, choices=BILLING_CHOICES)
    question_limit = models.IntegerField(null=True, blank=True)  
    stripe_checkout_url = models.URLField(
        blank=True,
        null=True,
        help_text="Stripe Checkout payment link"
    )


    def __str__(self):
        return f"{self.name} (${self.price})"


class WhatsAppUserSubscription(models.Model):
    user = models.OneToOneField(
        WhatsAppUser,
        on_delete=models.CASCADE,
        related_name="subscription"
    )

    plan = models.ForeignKey(
        SubscriptionPlan,
        on_delete=models.PROTECT
    )

    questions_used = models.PositiveIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    start_date = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(null=True, blank=True)

    def has_questions_left(self):
        if self.plan.question_limit is None:
            return True
        return self.questions_used < self.plan.question_limit

    def __str__(self):
        return f"{self.user.phone} - {self.plan.name}"






# wasender model 


# bot/models.py
from django.db import models


class UserState(models.Model):
    phone = models.CharField(max_length=30, unique=True)
    language = models.CharField(max_length=10, default="en")
    current_quiz_id = models.IntegerField(null=True, blank=True)
    score = models.IntegerField(default=0)

    def __str__(self):
        return self.phone


class QuizQuestion(models.Model):
    question = models.TextField()
    option_a = models.CharField(max_length=255)
    option_b = models.CharField(max_length=255)
    option_c = models.CharField(max_length=255)
    correct = models.CharField(max_length=1)  # A/B/C
    language = models.CharField(max_length=10, default="en")

    def __str__(self):
        return self.question[:40]


class Feedback(models.Model):
    phone = models.CharField(max_length=30)
    rating = models.IntegerField(null=True, blank=True)
    comment = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
