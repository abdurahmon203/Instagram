from django.urls import path

from .views import CommentLikeToggleView, PostLikeToggleView

urlpatterns = [
    path("posts/<int:post_id>/like/", PostLikeToggleView.as_view(), name="post-like-toggle"),
    path("comments/<int:comment_id>/like/", CommentLikeToggleView.as_view(), name="comment-like-toggle"),
]

