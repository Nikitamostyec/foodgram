"""Сериализаторы пользователей перенесены в приложение api."""

<<<<<<<< HEAD:backend/api/user_serializers.py
from api.fields import Base64ImageField
from api.short_serializers import RecipeShortSerializer

User = get_user_model()


class UserSerializer(DjoserUserSerializer):
    """Сериализатор для пользователей."""

    is_subscribed = serializers.SerializerMethodField()
    avatar = Base64ImageField(required=False, allow_null=True)

    class Meta:
        model = User
        fields = (
            'email', 'id', 'username', 'first_name',
            'last_name', 'avatar', 'is_subscribed'
        )

    def get_is_subscribed(self, obj):
        """Проверяет, подписан ли текущий пользователь на этого автора."""
        request = self.context.get('request')
        return (not request or not request.user.is_authenticated
                or obj.following.filter(user=request.user).exists())


class UserAvatarSerializer(serializers.ModelSerializer):
    """Сериализатор для аватара."""

    avatar = Base64ImageField()

    class Meta:
        model = User
        fields = ('avatar',)


class FollowSerializer(UserSerializer):
    """Сериализатор для подписок (данные автора из Follow.author)."""

    recipes = serializers.SerializerMethodField()
    recipes_count = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = UserSerializer.Meta.fields + (
            'recipes', 'recipes_count',
        )

    def get_recipes(self, obj):
        """Получение рецептов автора."""

        request = self.context.get('request')
        recipes_limit = request.query_params.get('recipes_limit')

        recipes = obj.recipes.all()
        if recipes_limit:
            try:
                recipes_limit = int(recipes_limit)
                recipes = recipes[:recipes_limit]
            except (TypeError, ValueError):
                pass

        serializer = RecipeShortSerializer(
            recipes,
            many=True,
            context={'request': request}
        )
        return serializer.data

    def get_recipes_count(self, obj):
        """Количество рецептов автора."""
        return obj.recipes.count()
========
from api.user_serializers import (
    FollowSerializer,
    UserAvatarSerializer,
    UserSerializer,
)

__all__ = ('UserSerializer', 'UserAvatarSerializer', 'FollowSerializer')
>>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417:backend/users/serializers.py
