from datetime import timedelta

from django.conf import settings
from django.db import models
from django.db.models import Manager, QuerySet
from django.utils import timezone


class PostQuerySet(QuerySet):
    def active(self):
        return self.filter(is_deleted=False)

    def deleted(self):
        return self.filter(is_deleted=True)


class ActivePostManager(Manager):
    def get_queryset(self):
        return PostQuerySet(self.model, using=self._db).active()


class Post(models.Model):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="posts", db_index=True)
    caption = models.TextField()

    is_deleted = models.BooleanField(default=False, db_index=True)
    deleted_at = models.DateTimeField(null=True, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Default manager: only active posts
    objects = ActivePostManager()
    # Secondary manager: includes soft-deleted posts
    all_objects = PostQuerySet.as_manager()

    class Meta:
        indexes = [
            models.Index(fields=["author"]),
            models.Index(fields=["created_at"]),
        ]
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Post(id={self.id}, author_id={self.author_id})"

    def delete_soft(self):
        """
        Soft-delete the post and create a RecentlyDeleted record.
        """
        from apps.recently_deleted.models import RecentlyDeleted

        now = timezone.now()
        if not self.is_deleted:
            self.is_deleted = True
            self.deleted_at = now
            self.save(update_fields=["is_deleted", "deleted_at"])
            RecentlyDeleted.objects.create(user=self.author, post=self, deleted_at=now, expires_at=now + timedelta(days=30))

    def restore(self):
        from apps.recently_deleted.models import RecentlyDeleted

        self.is_deleted = False
        self.deleted_at = None
        self.save(update_fields=["is_deleted", "deleted_at"])
        RecentlyDeleted.objects.filter(user=self.author, post=self).delete()


class PostImage(models.Model):
    post = models.ForeignKey(Post, on_delete=models.CASCADE, related_name="images", db_index=True)
    image = models.ImageField(upload_to="post_images/")
    order = models.PositiveIntegerField(default=0, db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["order", "created_at"]
        indexes = [
            models.Index(fields=["post", "order"]),
        ]

    def __str__(self) -> str:
        return f"PostImage(post_id={self.post_id}, order={self.order})"
