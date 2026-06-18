from __future__ import annotations

from collections.abc import Iterable

from django.conf import settings
from rest_framework import serializers

from apps.posts.models import Post

from .models import Comment


class CommentTreeSerializer(serializers.ModelSerializer):
    author = serializers.CharField(source="author.email", read_only=True)
    replies_count = serializers.IntegerField(read_only=True, default=0)
    likes_count = serializers.IntegerField(read_only=True, default=0)
    replies = serializers.SerializerMethodField()

    class Meta:
        model = Comment
        fields = [
            "id",
            "post",
            "author",
            "content",
            "parent",
            "created_at",
            "updated_at",
            "replies_count",
            "likes_count",
            "replies",
        ]
        read_only_fields = ["id", "author", "created_at", "updated_at", "replies", "replies_count", "likes_count"]

    def get_replies(self, obj: Comment):
        children_map = self.context.get("children_map", {})
        children: list[Comment] = children_map.get(obj.id, [])
        if not children:
            return []
        # Reuse the same serializer for recursion (unlimited nesting).
        serializer = CommentTreeSerializer(children, many=True, context=self.context)
        return serializer.data

    def create(self, validated_data):
        request = self.context["request"]
        post = validated_data["post"]
        parent = validated_data.get("parent")

        if parent is not None and parent.post_id != post.id:
            raise serializers.ValidationError({"parent": "Parent comment must belong to the same post."})

        return Comment.objects.create(author=request.user, **validated_data)

    def update(self, instance: Comment, validated_data):
        # Only allow editing content; other fields are structural.
        if "content" in validated_data:
            instance.content = validated_data["content"]
        instance.save(update_fields=["content"])
        return instance

