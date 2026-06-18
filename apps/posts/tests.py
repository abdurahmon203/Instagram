from io import BytesIO

from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.posts.models import Post, PostImage


def make_test_png_bytes(color=(255, 0, 0)) -> bytes:
    img = Image.new("RGB", (10, 10), color=color)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


class PostContentTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    def auth_headers(self, user: User) -> dict[str, str]:
        refresh = RefreshToken.for_user(user)
        return {"HTTP_AUTHORIZATION": f"Bearer {str(refresh.access_token)}"}

    def create_user(self, *, email: str, username: str, password: str = "strongpassword") -> User:
        return User.objects.create_user(
            email=email,
            password=password,
            username=username,
            first_name=username.capitalize(),
            last_name="User",
            is_email_verified=True,
        )

    def create_post(self, *, author: User, caption: str = "hello") -> Post:
        return Post.objects.create(author=author, caption=caption)

    def create_image(self, *, order: int, post: Post):
        png = make_test_png_bytes()
        image_file = SimpleUploadedFile("test.png", png, content_type="image/png")
        return PostImage.objects.create(post=post, image=image_file, order=order)

    def test_post_image_ordering_in_detail_response(self):
        user = self.create_user(email="u1@example.com", username="u1")
        post = self.create_post(author=user, caption="caps")

        self.create_image(order=10, post=post)
        self.create_image(order=0, post=post)
        self.create_image(order=5, post=post)

        res = self.client.get(
            reverse("post-detail", kwargs={"pk": post.pk}),
            **self.auth_headers(user),
        )
        self.assertEqual(res.status_code, 200)
        orders = [img["order"] for img in res.data["images"]]
        self.assertEqual(orders, [0, 5, 10])

    def test_soft_delete_and_restore(self):
        user = self.create_user(email="u1@example.com", username="u1")
        post = self.create_post(author=user)

        # Soft delete
        del_res = self.client.delete(
            reverse("post-detail", kwargs={"pk": post.pk}),
            **self.auth_headers(user),
        )
        self.assertEqual(del_res.status_code, 204)

        list_res = self.client.get(reverse("post-list"), **self.auth_headers(user))
        self.assertEqual(list_res.status_code, 200)
        returned_ids = {p["id"] for p in list_res.data.get("results", list_res.data)}
        self.assertNotIn(post.pk, returned_ids)

        # Restore
        restore_res = self.client.post(
            reverse("post-restore", kwargs={"pk": post.pk}),
            {},
            **self.auth_headers(user),
        )
        self.assertEqual(restore_res.status_code, 200)
        post.refresh_from_db()
        self.assertFalse(post.is_deleted)

    def test_post_like_toggle_and_counts(self):
        user1 = self.create_user(email="u1@example.com", username="u1")
        user2 = self.create_user(email="u2@example.com", username="u2")
        post = self.create_post(author=user1)

        # Like
        like_res = self.client.post(
            reverse("post-like-toggle", kwargs={"post_id": post.pk}),
            {},
            **self.auth_headers(user2),
        )
        self.assertIn(like_res.status_code, {200, 201})
        self.assertEqual(like_res.data["likes_count"], 1)

        # Count reflected on detail
        detail_res = self.client.get(reverse("post-detail", kwargs={"pk": post.pk}), **self.auth_headers(user1))
        self.assertEqual(detail_res.status_code, 200)
        self.assertEqual(detail_res.data["likes_count"], 1)

        # Unlike
        unlike_res = self.client.delete(
            reverse("post-like-toggle", kwargs={"post_id": post.pk}),
            **self.auth_headers(user2),
        )
        self.assertEqual(unlike_res.status_code, 204)

        detail_res2 = self.client.get(reverse("post-detail", kwargs={"pk": post.pk}), **self.auth_headers(user1))
        self.assertEqual(detail_res2.data["likes_count"], 0)
