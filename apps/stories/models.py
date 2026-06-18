from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class ActiveStoryManager(models.Manager):
    def get_queryset(self):
        return super().get_queryset().filter(expires_at__gt=timezone.now())


class Story(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="stories", db_index=True)
    media = models.ImageField(upload_to="story_media/")

    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField(db_index=True)

    objects = ActiveStoryManager()
    all_objects = models.Manager()

    class Meta:
        indexes = [models.Index(fields=["user"]), models.Index(fields=["expires_at"])]
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        # Enforce expiry at the model layer (clients cannot set expires_at directly).
        if not self.created_at:
            # Ensure created_at exists for the expiry calculation.
            self.created_at = timezone.now()
        self.expires_at = self.created_at + timedelta(hours=24)
        return super().save(*args, **kwargs)

    def __str__(self) -> str:
        return f"Story(user_id={self.user_id}, id={self.id})"
