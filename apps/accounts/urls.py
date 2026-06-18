from django.urls import path

from .views import (
    ChangePasswordView,
    ForgotPasswordView,
    LoginView,
    LogoutView,
    RegisterView,
    RefreshTokenView,
    ResetPasswordView,
    SearchHistoryClearView,
    SearchHistoryDeleteView,
    SearchHistoryListView,
    VerifyEmailView,
)

urlpatterns = [
    path("register/", RegisterView.as_view(), name="auth-register"),
    path("login/", LoginView.as_view(), name="auth-login"),
    path("logout/", LogoutView.as_view(), name="auth-logout"),
    path("refresh/", RefreshTokenView.as_view(), name="auth-refresh"),
    path("verify-email/", VerifyEmailView.as_view(), name="auth-verify-email"),
    path("change-password/", ChangePasswordView.as_view(), name="auth-change-password"),
    path("forgot-password/", ForgotPasswordView.as_view(), name="auth-forgot-password"),
    path("reset-password/", ResetPasswordView.as_view(), name="auth-reset-password"),
    path("search-history/", SearchHistoryListView.as_view(), name="search-history-list"),
    path("search-history/<int:history_id>/", SearchHistoryDeleteView.as_view(), name="search-history-delete"),
    path("search-history/clear/", SearchHistoryClearView.as_view(), name="search-history-clear"),
]

