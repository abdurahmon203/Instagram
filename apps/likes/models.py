from django.conf import settings
from django.db import models

from apps.comments.models import Comment
from apps.posts.models import Post


class PostLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="post_likes", db_index=True)
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="post_likes", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "post"], name="unique_post_like")]
        indexes = [models.Index(fields=["post"]), models.Index(fields=["user"]), models.Index(fields=["created_at"])]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"PostLike(user_id={self.user_id}, post_id={self.post_id})"


class CommentLike(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="comment_likes", db_index=True)
    comment = models.ForeignKey(Comment, on_delete=models.CASCADE, related_name="comment_likes", db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["user", "comment"], name="unique_comment_like")]
        indexes = [
            models.Index(fields=["comment"]),
            models.Index(fields=["user"]),
            models.Index(fields=["created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"CommentLike(user_id={self.user_id}, comment_id={self.comment_id})"
