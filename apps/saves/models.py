from django.conf import settings
from django.db import models

from apps.posts.models import Post


class SavedPost(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="saved_posts", db_index=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="saved_by", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "post"], name="unique_saved_post")]
        indexes = [models.Index(fields=["post"]), models.Index(fields=["user"]), models.Index(fields=["created_at"])]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"SavedPost(user_id={self.user_id}, post_id={self.post_id})"
