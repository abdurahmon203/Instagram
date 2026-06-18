from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.posts.models import Post
from apps.posts.serializers import PostSerializer

from .models import Repost


class RepostToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, post_id: int):
        post = get_object_or_404(Post.objects, pk=post_id)
        repost, created = Repost.objects.get_or_create(user=request.user, post=post)
        return Response({"reposted": created, "post_id": post_id}, status=status.HTTP_201_CREATED)

    def delete(self, request, post_id: int):
        post = get_object_or_404(Post.objects, pk=post_id)
        Repost.objects.filter(user=request.user, post=post).delete()
        return Response({"reposted": False}, status=status.HTTP_204_NO_CONTENT)


class RepostsListView(ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = PostSerializer

    def get_queryset(self):
        return (
            Post.objects.filter(reposted_by__user=self.request.user)
            .select_related("author")
            .prefetch_related("images")
            .annotate(
                likes_count=Count("post_likes", distinct=True),
                reposts_count=Count("reposted_by", distinct=True),
            )
            .order_by("-created_at")
        )

