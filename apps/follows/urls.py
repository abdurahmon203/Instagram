from django.urls import path

from .views import FollowersListView, FollowUserView, FollowingListView, UnfollowUserView

urlpatterns = [
    path("<int:user_id>/follow/", FollowUserView.as_view(), name="follow-user"),
    path("<int:user_id>/unfollow/", UnfollowUserView.as_view(), name="unfollow-user"),
    path("<int:user_id>/followers/", FollowersListView.as_view(), name="followers-list"),
    path("<int:user_id>/following/", FollowingListView.as_view(), name="following-list"),
]

