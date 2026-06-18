from django.urls import path

from .views import SavePostToggleView, SavedPostsListView

urlpatterns = [
    path("posts/<int:post_id>/save/", SavePostToggleView.as_view(), name="save-post-toggle"),
    path("saves/", SavedPostsListView.as_view(), name="saved-posts-list"),
]

