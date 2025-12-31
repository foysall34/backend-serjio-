# accounts/serializers.py
from rest_framework import serializers
from .models import User

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "full_name",
            "email",
            "organization_name",
            "role",
            "primary_language",
            "whatsapp_number",
            "terms_accepted",
            "password",
            "confirm_password",
        ]

    def validate(self, attrs):
        if attrs["password"] != attrs["confirm_password"]:
            raise serializers.ValidationError(
                {"password": "Password and confirm password do not match"}
            )

        if not attrs.get("terms_accepted"):
            raise serializers.ValidationError(
                {"terms_accepted": "You must agree to the Terms & Privacy Policy"}
            )

        return attrs

    def create(self, validated_data):
        validated_data.pop("confirm_password")

        user = User(
            email=validated_data["email"],
            full_name=validated_data["full_name"],
            organization_name=validated_data["organization_name"],
            role=validated_data["role"],
            primary_language=validated_data["primary_language"],
            whatsapp_number=validated_data.get("whatsapp_number"),
            terms_accepted=True,
            is_active=False,  
        )

        user.set_password(validated_data["password"])
        user.save()
        return user




# accounts/serializers.py
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework.exceptions import AuthenticationFailed


class LoginSerializer(TokenObtainPairSerializer):

    def validate(self, attrs):
        data = super().validate(attrs)

        user = self.user  


        if not user.is_approved:
            raise AuthenticationFailed(
                "Your account is pending admin approval."
            )

      
        data["email"] = user.email
        data["full_name"] = user.full_name
        data["message"] = "Login successful"

        return data















from rest_framework import serializers
from .models import BotProfile, KnowledgeBase


from rest_framework import serializers
from .models import BotProfile, KnowledgeBase


class BotSettingsSerializer(serializers.ModelSerializer):
    chatbot_name = serializers.CharField(
        required=False,
        allow_blank=True
    )
    first_message = serializers.CharField(
        required=False,
        allow_blank=True
    )
    conversation_style = serializers.ChoiceField(
        choices=BotProfile.CONVERSATION_STYLE,
        required=False
    )

    knowledge_pdf = serializers.FileField(
        required=False,
        write_only=True
    )

    class Meta:
        model = BotProfile
        fields = [
            "chatbot_name",
            "first_message",
            "conversation_style",
            "is_active",
            "knowledge_pdf",
        ]

    # -------------------------
    # GLOBAL CLEANING (IMPORTANT)
    # -------------------------
    def validate(self, attrs):
        """
        Ignore empty strings on update (partial=True)
        """
        for field in ["chatbot_name", "first_message"]:
            if field in attrs and attrs[field] == "":
                attrs.pop(field)

        return attrs

    # -------------------------
    # CREATE
    # -------------------------
    def create(self, validated_data):
        pdf = validated_data.pop("knowledge_pdf", None)

        #  Strict create validation
        if not validated_data.get("chatbot_name"):
            raise serializers.ValidationError({
                "chatbot_name": "This field is required."
            })

        if not validated_data.get("first_message"):
            raise serializers.ValidationError({
                "first_message": "This field is required."
            })

        bot = BotProfile.objects.create(**validated_data)

        if pdf:
            KnowledgeBase.objects.create(
                bot=bot,
                title=pdf.name,
                file=pdf
            )

        return bot

    # -------------------------
    # UPDATE
    # -------------------------
    def update(self, instance, validated_data):
        pdf = validated_data.pop("knowledge_pdf", None)

        instance = super().update(instance, validated_data)

        if pdf:
            KnowledgeBase.objects.create(
                bot=instance,
                title=pdf.name,
                file=pdf
            )

        return instance


from rest_framework import serializers
from .models import User


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "email",
            "full_name",
            "profile_image",
        ]
