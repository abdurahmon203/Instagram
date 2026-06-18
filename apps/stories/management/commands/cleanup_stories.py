from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.stories.models import Story


class Command(BaseCommand):
    help = "Delete expired stories."

    def handle(self, *args, **options):
        now = timezone.now()
        expired_qs = Story.all_objects.filter(expires_at__lte=now)
        count = expired_qs.count()
        expired_qs.delete()
        self.stdout.write(self.style.SUCCESS(f"Deleted {count} expired story(s)."))
