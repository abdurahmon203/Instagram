from rest_framework import serializers

from .models import Reel


class ReelSerializer(serializers.ModelSerializer):
    user = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Reel
        fields = ["id", "user", "video", "caption", "created_at", "updated_at"]
        read_only_fields = ["id", "user", "created_at", "updated_at"]

    def create(self, validated_data):
        request = self.context["request"]
        return Reel.objects.create(user=request.user, **validated_data)

