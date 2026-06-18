from django.shortcuts import get_object_or_404
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.comments.models import Comment
from apps.likes.models import CommentLike, PostLike
from apps.posts.models import Post


class PostLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, post_id: int):
        post = get_object_or_404(Post.objects, pk=post_id)
        like, created = PostLike.objects.get_or_create(user=request.user, post=post)
        return Response(
            {
                "liked": created,
                "likes_count": PostLike.objects.filter(post=post).count(),
            },
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request, post_id: int):
        post = get_object_or_404(Post.objects, pk=post_id)
        PostLike.objects.filter(user=request.user, post=post).delete()
        return Response({"liked": False, "likes_count": PostLike.objects.filter(post=post).count()}, status=status.HTTP_204_NO_CONTENT)


class CommentLikeToggleView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, comment_id: int):
        comment = get_object_or_404(Comment, pk=comment_id)
        like, created = CommentLike.objects.get_or_create(user=request.user, comment=comment)
        return Response(
            {"liked": created, "likes_count": CommentLike.objects.filter(comment=comment).count()},
            status=status.HTTP_201_CREATED,
        )

    def delete(self, request, comment_id: int):
        comment = get_object_or_404(Comment, pk=comment_id)
        CommentLike.objects.filter(user=request.user, comment=comment).delete()
        return Response({"liked": False, "likes_count": CommentLike.objects.filter(comment=comment).count()}, status=status.HTTP_204_NO_CONTENT)
