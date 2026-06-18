from collections import defaultdict

from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from config.permissions import IsOwnerOrReadOnly

from .models import Comment
from .serializers import CommentTreeSerializer


class CommentViewSet(viewsets.ModelViewSet):
    serializer_class = CommentTreeSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]

    def get_queryset(self):
        # For non-list actions we still require a queryset, but `list`/`retrieve`
        # build an optimized tree for the requested post/comment.
        return Comment.objects.select_related("author", "post", "parent")

    def _build_tree_context(self, *, post_id: int):
        qs = (
            Comment.objects.filter(post_id=post_id)
            .select_related("author", "parent")
            .annotate(
                replies_count=Count("replies", distinct=True),
                likes_count=Count("comment_likes", distinct=True),
            )
            .order_by("created_at")
        )

        children_map = defaultdict(list)
        all_comments = list(qs)
        for c in all_comments:
            children_map[c.parent_id].append(c)
        return {"children_map": children_map, "all_comments": all_comments}

    def list(self, request, *args, **kwargs):
        post_id = request.query_params.get("post")
        if not post_id:
            post_id = request.query_params.get("post_id")
        if not post_id:
            return Response({"detail": "Missing `post` query parameter."}, status=status.HTTP_400_BAD_REQUEST)

        ctx = self._build_tree_context(post_id=int(post_id))
        top_level_comments = ctx["children_map"].get(None, [])

        page = self.paginate_queryset(top_level_comments)
        serializer = self.get_serializer(page if page is not None else top_level_comments, many=True, context={**self.get_serializer_context(), **ctx})
        if page is not None:
            return self.get_paginated_response(serializer.data)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def retrieve(self, request, *args, **kwargs):
        comment = get_object_or_404(Comment.objects.select_related("author", "post", "parent"), pk=kwargs["pk"])
        ctx = self._build_tree_context(post_id=comment.post_id)
        annotated_root = next((c for c in ctx["all_comments"] if c.id == comment.id), comment)
        serializer = self.get_serializer(annotated_root, context={**self.get_serializer_context(), **ctx})
        return Response(serializer.data, status=status.HTTP_200_OK)

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data, context=self.get_serializer_context())
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

