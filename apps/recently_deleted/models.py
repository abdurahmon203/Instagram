from django.conf import settings
from django.db import models
from django.utils import timezone


class RecentlyDeleted(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recently_deleted", db_index=True)
    post = models.ForeignKey("posts.Post", on_delete=models.CASCADE, related_name="recently_deleted_records", db_index=True)
    deleted_at = models.DateTimeField()
    expires_at = models.DateTimeField(db_index=True)

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["user", "post"], name="unique_recently_deleted_user_post"),
        ]
        indexes = [models.Index(fields=["expires_at"])]

    def __str__(self) -> str:
        return f"RecentlyDeleted(user_id={self.user_id}, post_id={self.post_id}, expires_at={self.expires_at})"

