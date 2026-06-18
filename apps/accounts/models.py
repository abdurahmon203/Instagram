from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.contrib.auth.models import PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_email_verified", True)
        return self.create_user(email=email, password=password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=30, blank=False)
    email = models.EmailField(unique=True, blank=False)
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)

    is_email_verified = models.BooleanField(default=False)

    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self) -> str:
        return f"{self.email}"


class EmailVerification(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="email_verifications")
    code = models.CharField(max_length=12)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=["user", "code"]),
            models.Index(fields=["code"]),
        ]

    def __str__(self) -> str:
        return f"EmailVerification(user_id={self.user_id}, is_used={self.is_used})"


class PasswordReset(models.Model):
    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="password_resets")
    code = models.CharField(max_length=12)
    created_at = models.DateTimeField(auto_now_add=True)
    is_used = models.BooleanField(default=False)

    class Meta:
        indexes = [
            models.Index(fields=["user", "code"]),
            models.Index(fields=["code"]),
        ]

    def __str__(self) -> str:
        return f"PasswordReset(user_id={self.user_id}, is_used={self.is_used})"


class SearchHistory(models.Model):
    class SearchType(models.TextChoices):
        USERS = "users", "Users"
        POSTS = "posts", "Posts"
        REELS = "reels", "Reels"

    user = models.ForeignKey("accounts.User", on_delete=models.CASCADE, related_name="search_history")
    search_type = models.CharField(max_length=20, choices=SearchType.choices)
    query = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "-created_at"]),
            models.Index(fields=["user", "search_type", "-created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"SearchHistory(user_id={self.user_id}, type={self.search_type}, query={self.query})"
