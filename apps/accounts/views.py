from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import OpenApiExample, extend_schema
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from django.contrib.auth import get_user_model
from django.db.models import Q
from rest_framework import generics

from .serializers import (
    ChangePasswordSerializer,
    ForgotPasswordSerializer,
    LoginSerializer,
    ResetPasswordSerializer,
    RegisterSerializer,
    SearchHistorySerializer,
    UserSearchSerializer,
    VerifyEmailSerializer,
)
from .services import record_search_history
from .models import SearchHistory

User = get_user_model()


class RegisterView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=RegisterSerializer, responses={201: None})
    def post(self, request):
        serializer = RegisterSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(
            {"id": user.pk, "email": user.email, "is_email_verified": user.is_email_verified},
            status=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(
        request=LoginSerializer,
        responses={200: None},
        examples=[OpenApiExample("Login example", value={"email": "user@example.com", "password": "password123"})],
    )
    def post(self, request):
        serializer = LoginSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data, status=status.HTTP_200_OK)


class VerifyEmailView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=VerifyEmailSerializer, responses={200: None})
    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response({"detail": _("Email verified successfully.")})


class ForgotPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=ForgotPasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": _("If that email exists, we sent a reset code.")}, status=status.HTTP_200_OK)


class ResetPasswordView(APIView):
    permission_classes = [permissions.AllowAny]

    @extend_schema(request=ResetPasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": _("Password reset successful.")}, status=status.HTTP_200_OK)


class ChangePasswordView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(request=ChangePasswordSerializer, responses={200: None})
    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response({"detail": _("Password changed successfully.")}, status=status.HTTP_200_OK)


class LogoutView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=None,
        responses={205: None},
        description="Blacklist the provided refresh token.",
        examples=[OpenApiExample("Logout example", value={"refresh": "REFRESH_TOKEN_HERE"})],
    )
    def post(self, request):
        refresh_token = request.data.get("refresh")
        if refresh_token:
            token = RefreshToken(refresh_token)
            token.blacklist()
            return Response(status=status.HTTP_205_RESET_CONTENT)

        # Fallback: blacklist all outstanding refresh tokens for current user.
        for outstanding in OutstandingToken.objects.filter(user=request.user):
            try:
                BlacklistedToken.objects.get_or_create(token=outstanding)
            except Exception:
                # Ignore malformed/expired entries and continue logout.
                continue

        return Response(status=status.HTTP_205_RESET_CONTENT)


class RefreshTokenView(TokenRefreshView):
    permission_classes = [permissions.AllowAny]


class UsersSearchView(generics.ListAPIView):
    serializer_class = UserSearchSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = User.objects.all()
        q = (self.request.query_params.get("q") or "").strip()
        username = self.request.query_params.get("username")
        full_name = self.request.query_params.get("full_name") or self.request.query_params.get("name")

        if username:
            qs = qs.filter(username__icontains=username)
        elif q:
            # Username search or full-name search fallback.
            terms = q.split()
            if len(terms) >= 2:
                qs = qs.filter(first_name__icontains=terms[0], last_name__icontains=terms[1])
            else:
                qs = qs.filter(Q(username__icontains=q) | Q(first_name__icontains=q) | Q(last_name__icontains=q))
        elif full_name:
            parts = full_name.split()
            if len(parts) >= 2:
                qs = qs.filter(first_name__icontains=parts[0], last_name__icontains=parts[1])
            else:
                qs = qs.filter(first_name__icontains=full_name) | qs.filter(last_name__icontains=full_name)

        final_qs = qs.distinct().order_by("id")
        q_for_history = (username or full_name or q or "").strip()
        if q_for_history:
            record_search_history(user=self.request.user, search_type=SearchHistory.SearchType.USERS, query=q_for_history)
        return final_qs


class SearchHistoryListView(generics.ListAPIView):
    serializer_class = SearchHistorySerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        qs = SearchHistory.objects.filter(user=self.request.user)
        search_type = (self.request.query_params.get("type") or "").strip().lower()
        if search_type in {SearchHistory.SearchType.USERS, SearchHistory.SearchType.POSTS, SearchHistory.SearchType.REELS}:
            qs = qs.filter(search_type=search_type)
        return qs


class SearchHistoryDeleteView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request, history_id: int):
        deleted, _ = SearchHistory.objects.filter(id=history_id, user=request.user).delete()
        if not deleted:
            return Response({"detail": _("Search history item not found.")}, status=status.HTTP_404_NOT_FOUND)
        return Response(status=status.HTTP_204_NO_CONTENT)


class SearchHistoryClearView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        SearchHistory.objects.filter(user=request.user).delete()
        return Response(status=status.HTTP_204_NO_CONTENT)
