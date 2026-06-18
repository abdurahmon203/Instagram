from rest_framework import filters, permissions, viewsets
from rest_framework.parsers import FormParser, MultiPartParser

from config.permissions import IsOwnerOrReadOnly

from .models import Story
from .serializers import StorySerializer


class StoryViewSet(viewsets.ModelViewSet):
    serializer_class = StorySerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    ordering_fields = ["created_at", "expires_at"]
    ordering = ["-created_at"]

    queryset = Story.objects.all().select_related("user")
