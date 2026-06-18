from rest_framework import serializers

from .models import Story


class StorySerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Story
        fields = ["id", "user", "media", "created_at", "expires_at"]
        read_only_fields = ["id", "user", "created_at", "expires_at"]

    def create(self, validated_data):
        request = self.context["request"]
        return Story.objects.create(user=request.user, **validated_data)

    def update(self, instance, validated_data):
        # Allow changing media only (expires_at is controlled by the model).
        instance.media = validated_data.get("media", instance.media)
        instance.save()
        return instance

