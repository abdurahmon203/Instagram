from django.urls import path

from .views import RepostToggleView, RepostsListView

urlpatterns = [
    path("posts/<int:post_id>/repost/", RepostToggleView.as_view(), name="repost-post-toggle"),
    path("reposts/", RepostsListView.as_view(), name="reposts-list"),
]

