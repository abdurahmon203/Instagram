"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import include, path

from drf_spectacular.views import SpectacularAPIView, SpectacularRedocView, SpectacularSwaggerView
from apps.accounts.views import UsersSearchView
from apps.posts.views import PostsSearchView
from apps.reels.views import ReelsSearchView

urlpatterns = [
    path('admin/', admin.site.urls),
    # Schema + Swagger / ReDoc
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/swagger/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/docs/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),

    # Auth
    path("api/auth/", include("apps.accounts.urls")),

    # Search
    path("api/users/search/", UsersSearchView.as_view(), name="users-search"),

    # Profile
    path("api/profile/", include("apps.profiles.urls")),

    # Content
    path("api/posts/search/", PostsSearchView.as_view(), name="posts-search"),
    path("api/posts/", include("apps.posts.urls")),
    path("api/stories/", include("apps.stories.urls")),
    path("api/reels/search/", ReelsSearchView.as_view(), name="reels-search"),
    path("api/reels/", include("apps.reels.urls")),
    path("api/comments/", include("apps.comments.urls")),

    # Social
    path("api/follows/", include("apps.follows.urls")),
    path("api/", include("apps.likes.urls")),
    path("api/", include("apps.saves.urls")),
    path("api/", include("apps.reposts.urls")),
]
