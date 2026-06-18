from rest_framework import filters, generics, permissions, viewsets
from rest_framework.parsers import FormParser, MultiPartParser

from config.permissions import IsOwnerOrReadOnly
from apps.accounts.models import SearchHistory
from apps.accounts.services import record_search_history

from .models import Reel
from .serializers import ReelSerializer


class ReelViewSet(viewsets.ModelViewSet):
    serializer_class = ReelSerializer
    permission_classes = [permissions.IsAuthenticated, IsOwnerOrReadOnly]
    parser_classes = [MultiPartParser, FormParser]

    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["caption"]
    ordering_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        return Reel.objects.select_related("user").all()

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ReelsSearchView(generics.ListAPIView):
    serializer_class = ReelSerializer
    permission_classes = [permissions.IsAuthenticated]

    filter_backends = [filters.OrderingFilter]
    ordering_fields = ["created_at", "updated_at"]
    ordering = ["-created_at"]

    def get_queryset(self):
        q = (self.request.query_params.get("q") or self.request.query_params.get("caption") or "").strip()
        qs = Reel.objects.select_related("user").all()
        if q:
            qs = qs.filter(caption__icontains=q)
            record_search_history(user=self.request.user, search_type=SearchHistory.SearchType.REELS, query=q)
        return qs.order_by("-created_at")
