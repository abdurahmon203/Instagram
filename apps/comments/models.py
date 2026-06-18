from django.conf import settings
from django.db import models

from apps.posts.models import Post


class Comment(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="comments", db_index=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comments", db_index=True)
    content = models.TextField()

    parent = models.ForeignKey(
        "self",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="replies",
        db_index=True,
    )

    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["post"]),
            models.Index(fields=["parent"]),
            models.Index(fields=["author"]),
        ]
        ordering = ["created_at"]

    def __str__(self) -> str:
        return f"Comment(id={self.id}, post_id={self.post_id}, author_id={self.author_id})"
