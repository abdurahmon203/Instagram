from django.db.models import Count, Q
from rest_framework import permissions
from rest_framework.generics import RetrieveUpdateAPIView
from rest_framework.parsers import FormParser, MultiPartParser

from .models import Profile
from .serializers import ProfileSerializer


class ProfileMeView(RetrieveUpdateAPIView):
    serializer_class = ProfileSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]

    def get_object(self):
        qs = (
            Profile.objects.select_related("user")
            .annotate(
                posts_count=Count("user__posts", filter=Q(user__posts__is_deleted=False), distinct=True),
                reels_count=Count("user__reels", distinct=True),
                followers_count=Count("user__followers", distinct=True),
                following_count=Count("user__following", distinct=True),
                saved_posts_count=Count(
                    "user__saved_posts",
                    filter=Q(user__saved_posts__post__is_deleted=False),
                    distinct=True,
                ),
                reposts_count=Count(
                    "user__reposts",
                    filter=Q(user__reposts__post__is_deleted=False),
                    distinct=True,
                ),
            )
        )
        return qs.get(user=self.request.user)
