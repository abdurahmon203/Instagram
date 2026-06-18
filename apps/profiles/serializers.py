from rest_framework import serializers

from .models import Profile


class ProfileSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.email", read_only=True)

    # Dynamic statistics (annotated in the queryset by the view).
    posts_count = serializers.IntegerField(read_only=True, default=0)
    reels_count = serializers.IntegerField(read_only=True, default=0)
    followers_count = serializers.IntegerField(read_only=True, default=0)
    following_count = serializers.IntegerField(read_only=True, default=0)
    saved_posts_count = serializers.IntegerField(read_only=True, default=0)
    reposts_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Profile
        fields = [
            "id",
            "user",
            "avatar",
            "bio",
            "website",
            "gender",
            "birth_date",
            "posts_count",
            "reels_count",
            "followers_count",
            "following_count",
            "saved_posts_count",
            "reposts_count",
            "created_at",
            "updated_at",
        ]
        read_only_fields = ["id", "user", "posts_count", "reels_count", "followers_count", "following_count", "saved_posts_count", "reposts_count", "created_at", "updated_at"]

