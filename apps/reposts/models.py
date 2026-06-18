from django.conf import settings
from django.db import models

from apps.posts.models import Post


class Repost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="reposts", db_index=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="reposted_by", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "post"], name="unique_repost")]
        indexes = [models.Index(fields=["post"]), models.Index(fields=["user"]), models.Index(fields=["created_at"])]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Repost(user_id={self.user_id}, post_id={self.post_id})"
