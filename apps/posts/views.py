from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import filters, generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.response import Response

from config.permissions import IsOwnerOrReadOnly
from apps.accounts.models import SearchHistory
from apps.accounts.services import record_search_history

from .models import Post
from .serializers import PostSerializer


class PostViewSet(viewsets.ModelViewSet):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["caption"]
    ordering_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        # Default manager hides soft-deleted posts.
        return (
            Post.objects.select_related("author")
            .prefetch_related("images")
            .annotate(
                likes_count=Count("post_likes", distinct=True),
                reposts_count=Count("reposted_by", distinct=True),
            )
        )

    def perform_destroy(self, instance: Post):
        # Soft delete + recently-deleted record.
        instance.delete_soft()

    @action(detail=True, methods=["post"], url_path="restore")
    def restore(self, request, pk=None):
        post = get_object_or_404(Post.all_objects.select_related("author"), pk=pk, author=request.user)
        if not post.is_deleted:
            return Response({"detail": "Post is already active."}, status=status.HTTP_400_BAD_REQUEST)
        post.restore()
        serializer = self.get_serializer(post)
        return Response(serializer.data, status=status.HTTP_200_OK)


class PostsSearchView(generics.ListAPIView):
    serializer_class = PostSerializer
    permission_classes = [permissions.IsAuthenticated]

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        q = (self.request.query_params.get("q") or self.request.query_params.get("caption") or "").strip()
        qs = Post.objects.select_related("author").prefetch_related("images")
        if q:
            qs = qs.filter(caption__icontains=q)
            record_search_history(user=self.request.user, search_type=SearchHistory.SearchType.POSTS, query=q)
        return qs.annotate(
            likes_count=Count("post_likes", distinct=True),
            reposts_count=Count("reposted_by", distinct=True),
        )
