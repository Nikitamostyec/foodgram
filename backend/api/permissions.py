from rest_framework import permissions


class IsAuthorOrReadOnly(permissions.BasePermission):
    """
    Доступ к объекту: чтение всем, изменение только автору рецепта.

    Проверка «кто может писать» (гость / авторизованный) задаётся отдельно
    через IsAuthenticatedOrReadOnly во вьюсете.
    """

    def has_object_permission(self, request, view, obj):
        return (
            request.method in permissions.SAFE_METHODS
            or obj.author == request.user
        )
