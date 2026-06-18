from __future__ import annotations

from django.conf import settings
from django.contrib.auth import authenticate, get_user_model
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import EmailVerification, PasswordReset, SearchHistory
from .services import generate_numeric_code, send_code_email

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["username", "email", "first_name", "last_name", "password"]

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError(_("A user with this email already exists."))
        return value

    def create(self, validated_data):
        password = validated_data.pop("password")
        is_verification_required = settings.EMAIL_VERIFICATION_REQUIRED
        user = User.objects.create_user(
            password=password,
            is_email_verified=not is_verification_required,
            **validated_data,
        )

        if is_verification_required:
            code = generate_numeric_code()
            EmailVerification.objects.create(user=user, code=code)
            send_code_email(
                to_email=user.email,
                subject="Verify your email",
                code=code,
            )

        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    require_email_verification = serializers.BooleanField(read_only=True)

    def validate(self, attrs):
        email = attrs.get("email")
        password = attrs.get("password")
        user = authenticate(request=self.context.get("request"), username=email, password=password)
        if not user:
            raise serializers.ValidationError(_("Invalid email or password."))
        if settings.EMAIL_VERIFICATION_REQUIRED and not user.is_email_verified:
            raise serializers.ValidationError(_("Email verification is required before login."))

        refresh = RefreshToken.for_user(user)
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user_id": user.pk,
        }

    def to_representation(self, instance):
        return instance


class VerifyEmailSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=12)

    def validate(self, attrs):
        email = attrs["email"]
        code = attrs["code"]
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(_("Invalid code or email."))

        ev = (
            EmailVerification.objects.select_related("user")
            .filter(user=user, code=code, is_used=False)
            .order_by("-created_at")
            .first()
        )
        if not ev:
            raise serializers.ValidationError(_("Invalid code or email."))

        if user.is_email_verified:
            return {"user": user}

        ev.is_used = True
        ev.save(update_fields=["is_used"])
        user.is_email_verified = True
        user.save(update_fields=["is_email_verified"])
        return {"user": user}


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()

    def create(self, validated_data):
        email = validated_data["email"]
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            # Avoid account enumeration.
            return None

        code = generate_numeric_code()
        PasswordReset.objects.create(user=user, code=code)
        send_code_email(
            to_email=user.email,
            subject="Your password reset code",
            code=code,
        )
        return user


class ResetPasswordSerializer(serializers.Serializer):
    email = serializers.EmailField()
    code = serializers.CharField(max_length=12)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate(self, attrs):
        email = attrs["email"]
        code = attrs["code"]
        try:
            user = User.objects.get(email__iexact=email)
        except User.DoesNotExist:
            raise serializers.ValidationError(_("Invalid code or email."))

        pr = (
            PasswordReset.objects.filter(user=user, code=code, is_used=False)
            .order_by("-created_at")
            .first()
        )
        if not pr:
            raise serializers.ValidationError(_("Invalid code or email."))

        pr.is_used = True
        pr.save(update_fields=["is_used"])
        # Keep `new_password` in validated_data for `save()`.
        return {**attrs, "user": user}

    def save(self, **kwargs):
        user = self.validated_data["user"]
        new_password = self.validated_data["new_password"]
        user.set_password(new_password)
        user.save(update_fields=["password"])
        return user


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True)
    new_password = serializers.CharField(write_only=True, min_length=8)

    def validate_old_password(self, value: str) -> str:
        request = self.context["request"]
        user = request.user
        if not user.check_password(value):
            raise serializers.ValidationError(_("Old password is incorrect."))
        return value

    def save(self, **kwargs):
        request = self.context["request"]
        user = request.user
        user.set_password(self.validated_data["new_password"])
        user.save(update_fields=["password"])
        return user


class UserSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "first_name", "last_name"]


class SearchHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = SearchHistory
        fields = ["id", "search_type", "query", "created_at"]

