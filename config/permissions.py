from __future__ import annotations

from rest_framework.permissions import BasePermission, SAFE_METHODS


class OwnerOnlyPermission(BasePermission):
    """
    Allows access only to the object owner.

    Expects the model instance to expose one of: `user`, `author`.
    """

    def has_object_permission(self, request, view, obj) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False

        owner = getattr(obj, "user", None) or getattr(obj, "author", None)
        if owner is None:
            return False
        return owner == request.user


class IsAuthenticated(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(request.user and request.user.is_authenticated)


class IsOwnerOrReadOnly(BasePermission):
    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        owner = getattr(obj, "user", None) or getattr(obj, "author", None)
        return owner == request.user

