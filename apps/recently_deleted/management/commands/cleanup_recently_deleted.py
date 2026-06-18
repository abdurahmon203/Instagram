from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.posts.models import Post
from apps.recently_deleted.models import RecentlyDeleted


class Command(BaseCommand):
    help = "Permanently delete Posts whose RecentlyDeleted entries have expired."

    def handle(self, *args, **options):
        now = timezone.now()
        expired = RecentlyDeleted.objects.filter(expires_at__lte=now).select_related("post")
        if not expired.exists():
            self.stdout.write(self.style.NOTICE("No recently-deleted posts to clean up."))
            return

        with transaction.atomic():
            post_ids = list(expired.values_list("post_id", flat=True))
            Post.all_objects.filter(id__in=post_ids).delete()
            expired.delete()

        self.stdout.write(self.style.SUCCESS(f"Cleanup complete for {len(post_ids)} post(s)."))
