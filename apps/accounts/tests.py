from unittest.mock import patch

from django.conf import settings
from django.test import TestCase
from django.test.utils import override_settings
from django.urls import reverse
from rest_framework.test import APIClient

from apps.accounts.models import EmailVerification, PasswordReset, SearchHistory, User
from apps.profiles.models import Profile


class AuthAndProfileTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()

    @patch("apps.accounts.services.send_code_email")
    def test_registration_creates_profile_signal(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=False):
            res = self.client.post(
                reverse("auth-register"),
                data={
                    "username": "john",
                    "email": "john@example.com",
                    "first_name": "John",
                    "last_name": "Doe",
                    "password": "strongpassword",
                },
                format="json",
            )
            self.assertEqual(res.status_code, 201)

            user = User.objects.get(email="john@example.com")
            self.assertTrue(user.is_email_verified)
            self.assertTrue(Profile.objects.filter(user=user).exists())

    @patch("apps.accounts.services.send_code_email")
    def test_email_verification_required_before_login(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=True):
            register_res = self.client.post(
                reverse("auth-register"),
                data={
                    "username": "jane",
                    "email": "jane@example.com",
                    "first_name": "Jane",
                    "last_name": "Doe",
                    "password": "strongpassword",
                },
                format="json",
            )
            self.assertEqual(register_res.status_code, 201)

            user = User.objects.get(email="jane@example.com")
            self.assertFalse(user.is_email_verified)

            login_res = self.client.post(
                reverse("auth-login"),
                data={"email": "jane@example.com", "password": "strongpassword"},
                format="json",
            )
            self.assertEqual(login_res.status_code, 400)

            code = EmailVerification.objects.filter(user=user, is_used=False).latest("created_at").code
            verify_res = self.client.post(
                reverse("auth-verify-email"),
                data={"email": "jane@example.com", "code": code},
                format="json",
            )
            self.assertEqual(verify_res.status_code, 200)
            user.refresh_from_db()
            self.assertTrue(user.is_email_verified)

            login_res2 = self.client.post(
                reverse("auth-login"),
                data={"email": "jane@example.com", "password": "strongpassword"},
                format="json",
            )
            self.assertEqual(login_res2.status_code, 200)
            self.assertIn("refresh", login_res2.data)
            self.assertIn("access", login_res2.data)

    @patch("apps.accounts.services.send_code_email")
    def test_logout_blacklists_refresh_token(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=False):
            self.client.post(
                reverse("auth-register"),
                data={
                    "username": "bob",
                    "email": "bob@example.com",
                    "first_name": "Bob",
                    "last_name": "Smith",
                    "password": "strongpassword",
                },
                format="json",
            )

            login_res = self.client.post(
                reverse("auth-login"),
                data={"email": "bob@example.com", "password": "strongpassword"},
                format="json",
            )
            self.assertEqual(login_res.status_code, 200)
            refresh = login_res.data["refresh"]
            access = login_res.data["access"]
            self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

            logout_res = self.client.post(reverse("auth-logout"), data={"refresh": refresh}, format="json")
            self.assertEqual(logout_res.status_code, 205)

            refresh_res = self.client.post(reverse("auth-refresh"), data={"refresh": refresh}, format="json")
            self.assertIn(refresh_res.status_code, {400, 401})

    @patch("apps.accounts.services.send_code_email")
    def test_logout_without_refresh_body_works_for_authenticated_user(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=False):
            self.client.post(
                reverse("auth-register"),
                data={
                    "username": "nobody",
                    "email": "nobody@example.com",
                    "first_name": "No",
                    "last_name": "Body",
                    "password": "strongpassword",
                },
                format="json",
            )
            login_res = self.client.post(
                reverse("auth-login"),
                data={"email": "nobody@example.com", "password": "strongpassword"},
                format="json",
            )
            access = login_res.data["access"]
            self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

            logout_res = self.client.post(reverse("auth-logout"), data={}, format="json")
            self.assertEqual(logout_res.status_code, 205)

    @patch("apps.accounts.services.send_code_email")
    def test_forgot_and_reset_password(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=False):
            self.client.post(
                reverse("auth-register"),
                data={
                    "username": "alice",
                    "email": "alice@example.com",
                    "first_name": "Alice",
                    "last_name": "Jones",
                    "password": "oldpassword",
                },
                format="json",
            )

            forgot_res = self.client.post(
                reverse("auth-forgot-password"),
                data={"email": "alice@example.com"},
                format="json",
            )
            self.assertEqual(forgot_res.status_code, 200)

            user = User.objects.get(email="alice@example.com")
            pr = PasswordReset.objects.filter(user=user).latest("created_at")

            reset_res = self.client.post(
                reverse("auth-reset-password"),
                data={"email": "alice@example.com", "code": pr.code, "new_password": "newstrongpassword"},
                format="json",
            )
            self.assertEqual(reset_res.status_code, 200)

            login_res = self.client.post(
                reverse("auth-login"),
                data={"email": "alice@example.com", "password": "newstrongpassword"},
                format="json",
            )
            self.assertEqual(login_res.status_code, 200)

    @patch("apps.accounts.services.send_code_email")
    def test_search_history_list_and_clear(self, _mock_send_email):
        with override_settings(EMAIL_VERIFICATION_REQUIRED=False):
            self.client.post(
                reverse("auth-register"),
                data={
                    "username": "searcher",
                    "email": "searcher@example.com",
                    "first_name": "Search",
                    "last_name": "User",
                    "password": "strongpassword",
                },
                format="json",
            )
            login_res = self.client.post(
                reverse("auth-login"),
                data={"email": "searcher@example.com", "password": "strongpassword"},
                format="json",
            )
            access = login_res.data["access"]
            self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {access}")

            # trigger user search history
            search_res = self.client.get(reverse("users-search"), {"q": "search"})
            self.assertEqual(search_res.status_code, 200)
            self.assertTrue(SearchHistory.objects.filter(user__email="searcher@example.com").exists())

            list_res = self.client.get(reverse("search-history-list"))
            self.assertEqual(list_res.status_code, 200)
            self.assertGreaterEqual(len(list_res.data.get("results", list_res.data)), 1)

            clear_res = self.client.delete(reverse("search-history-clear"))
            self.assertEqual(clear_res.status_code, 204)
            self.assertEqual(SearchHistory.objects.filter(user__email="searcher@example.com").count(), 0)

