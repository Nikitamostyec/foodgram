from rest_framework import permissions
from rest_framework.exceptions import NotAuthenticated


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Безопасные методы — всем; запись — только авторизованным (401 без токена).
    Изменение чужого объекта — 403 на уровне объекта.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if not request.user or not request.user.is_authenticated:
            raise NotAuthenticated()
        return True

    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
        )
