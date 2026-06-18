from __future__ import annotations

from django.db.models import QuerySet
from rest_framework import serializers

from .models import Post, PostImage


class PostImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = PostImage
        fields = ["id", "image", "order"]
        read_only_fields = ["id", "created_at"]


class PostSerializer(serializers.ModelSerializer):
    images = PostImageSerializer(many=True, required=False)
    author = serializers.CharField(source="author.email", read_only=True)
    likes_count = serializers.IntegerField(read_only=True, default=0)
    reposts_count = serializers.IntegerField(read_only=True, default=0)

    class Meta:
        model = Post
        fields = [
            "id",
            "author",
            "caption",
            "is_deleted",
            "deleted_at",
            "created_at",
            "updated_at",
            "images",
            "likes_count",
            "reposts_count",
        ]
        read_only_fields = ["id", "author", "is_deleted", "deleted_at", "created_at", "updated_at", "likes_count", "reposts_count"]

    def _images_queryset(self, post: Post) -> QuerySet[PostImage]:
        # Model Meta ordering already sorts by `order`, then created_at.
        return post.images.all()

    def create(self, validated_data):
        images_data = validated_data.pop("images", [])
        request = self.context["request"]
        post = Post.objects.create(author=request.user, **validated_data)
        for item in images_data:
            PostImage.objects.create(post=post, image=item["image"], order=item.get("order", 0))
        return post

    def update(self, instance: Post, validated_data):
        images_data = validated_data.pop("images", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if images_data is not None:
            instance.images.all().delete()
            for item in images_data:
                PostImage.objects.create(post=instance, image=item["image"], order=item.get("order", 0))

        return instance

    def to_representation(self, instance):
        rep = super().to_representation(instance)
        # Ensure ordered images even if the relation wasn't explicitly prefetched.
        rep["images"] = PostImageSerializer(self._images_queryset(instance), many=True, context=self.context).data
        return rep

