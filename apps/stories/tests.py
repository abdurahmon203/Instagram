from io import BytesIO
from datetime import timedelta

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from django.core.management import call_command
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from apps.accounts.models import User
from apps.stories.models import Story


def make_test_png_bytes(color=(0, 255, 0)) -> bytes:
    img = Image.new("RGB", (10, 10), color=color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class StoryExpiryTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    def auth_headers(self, user: User) -> dict[str, str]:
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {str(refresh.access_token)}"}

    def create_user(self, *, email: str, username: str) -> User:
        return User.objects.create_user(
            email=email,
            password="strongpassword",
            username=username,
            first_name=username.capitalize(),
            last_name="User",
            is_email_verified=True,
        )

    def create_story(self, *, user: User) -> Story:
        png = make_test_png_bytes()
        media = SimpleUploadedFile("story.png", png, content_type="image/png")
        return Story.objects.create(user=user, media=media)

    def test_story_expires_at_set_on_save(self):
        user = self.create_user(email="u1@example.com", username="u1")
        story = self.create_story(user=user)
        expected = story.created_at + timedelta(hours=24)
        self.assertAlmostEqual(story.expires_at.timestamp(), expected.timestamp(), delta=60)

    def test_expired_story_not_returned_and_cleanup(self):
        user = self.create_user(email="u1@example.com", username="u1")
        story = self.create_story(user=user)

        # Force expiry without triggering Story.save() recomputation.
        Story.all_objects.filter(pk=story.pk).update(expires_at=timezone.now() - timedelta(hours=2))

        res = self.client.get(reverse("story-list"), **self.auth_headers(user))
        self.assertEqual(res.status_code, 200)
        returned_ids = {s["id"] for s in res.data.get("results", res.data)}
        self.assertNotIn(story.pk, returned_ids)

        call_command("cleanup_stories")
        self.assertFalse(Story.all_objects.filter(pk=story.pk).exists())

