from django.db.models import Count, Sum
from django.shortcuts import get_object_or_404
from django.urls import reverse
from django_filters.rest_framework import DjangoFilterBackend
<<<<<<< HEAD
from djoser.views import UserViewSet as DjoserUserViewSet
=======
from djoser.serializers import SetPasswordSerializer, UserCreateSerializer
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import (AllowAny, IsAuthenticated,
                                        IsAuthenticatedOrReadOnly)
from rest_framework.response import Response

from api.filters import IngredientSearchFilter, RecipeFilter
from api.pagination import Pagination
from api.permissions import IsAuthorOrReadOnly
from api.serializers import (
    IngredientSerializer, RecipeReadSerializer,
    RecipeWriteSerializer, TagSerializer,
)
from api.short_serializers import RecipeShortSerializer
from recipes.models import (
    Tag, Ingredient, Recipe, RecipeIngredient,
    Favorite, ShoppingCart
)
from users.models import User, Follow
<<<<<<< HEAD
from api.user_serializers import (
=======
from users.serializers import (
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
    FollowSerializer, UserAvatarSerializer, UserSerializer,
)


class TagViewSet(viewsets.ReadOnlyModelViewSet):
    """Вьюсет для тегов (только чтение)."""

    queryset = Tag.objects.all()
    serializer_class = TagSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)
    pagination_class = None


class IngredientViewSet(viewsets.ReadOnlyModelViewSet):
    """Вьюсет для ингредиентов (только чтение)."""

    queryset = Ingredient.objects.order_by('name')
    serializer_class = IngredientSerializer
    permission_classes = (IsAuthenticatedOrReadOnly,)
    pagination_class = None
    filter_backends = (IngredientSearchFilter,)
    search_fields = ('^name',)


class RecipeViewSet(viewsets.ModelViewSet):
    """Вьюсет для рецептов."""

    permission_classes = (IsAuthenticatedOrReadOnly, IsAuthorOrReadOnly)
    pagination_class = Pagination
    filter_backends = (DjangoFilterBackend,)
    filterset_class = RecipeFilter
    http_method_names = ['get', 'post', 'put', 'patch', 'delete']

    def get_serializer_class(self):
        """Выбор сериализатора в зависимости от действия."""
        if self.action in ('create', 'update', 'partial_update'):
            return RecipeWriteSerializer
        return RecipeReadSerializer

    def get_queryset(self):
        """Оптимизация запросов к БД."""
        queryset = Recipe.objects.select_related(
            'author'
        ).prefetch_related(
            'tags', 'ingredients', 'recipe_ingredients__ingredient'
        )
        return queryset

    def _add_to_related(self, request, pk, model):
        """Общий метод для добавления рецепта в избранное/корзину."""
        recipe = self.get_object()
        user = request.user

        if model.objects.filter(user=user, recipe=recipe).exists():
            return Response(
                {'errors': 'Рецепт уже в избранном'},
                status=status.HTTP_400_BAD_REQUEST
            )
        model.objects.create(user=user, recipe=recipe)
        serializer = RecipeShortSerializer(
            recipe,
            context={'request': request},
        )
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def _remove_from_related(self, request, pk, model):
        """Общий метод для удаления рецепта из избранного/корзины."""
        recipe = self.get_object()
        user = request.user

        deleted_count, _ = model.objects.filter(
            user=user, recipe=recipe
        ).delete()

        if not deleted_count:
            return Response(
                {'errors': 'Рецепта нет в избранном'},
                status=status.HTTP_400_BAD_REQUEST
            )

        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=[IsAuthenticated]
    )
    def favorite(self, request, pk=None):
        """Добавление/удаление рецепта из избранного."""
        if request.method == 'POST':
            return self._add_to_related(
                request, pk, Favorite,
            )
        return self._remove_from_related(
            request, pk, Favorite,
        )

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=[IsAuthenticated]
    )
    def shopping_cart(self, request, pk=None):
        """Добавление/удаление рецепта из списка покупок."""
        if request.method == 'POST':
            return self._add_to_related(
                request, pk, ShoppingCart,
            )
        return self._remove_from_related(
            request, pk, ShoppingCart,
        )

    @action(
        detail=True,
        methods=['get'],
        permission_classes=[AllowAny],
        url_path='get-link'
    )
    def get_link(self, request, pk=None):
        """Возврат короткой ссылки на рецепт."""
        recipe = self.get_object()
        short_link = request.build_absolute_uri(
            reverse('short_recipe', args=[recipe.id])
        )
        return Response({'short-link': short_link})

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAuthenticated]
    )
    def download_shopping_cart(self, request):
        """Скачивание списка покупок в формате txt."""
        user = request.user

        # Получаем все ингредиенты из рецептов в корзине одним запросом
        ingredients = RecipeIngredient.objects.filter(
            recipe__shoppingcarts__user=user
        ).values(
            'ingredient__name',
            'ingredient__measurement_unit'
        ).annotate(
            total_amount=Sum('amount')
        ).order_by('ingredient__name')

        shopping_list_text = self._format_shopping_list(ingredients)

        response = Response(
            shopping_list_text,
            content_type='text/plain; charset=utf-8'
        )
        response[
            'Content-Disposition'] = 'attachment; filename="shopping_list.txt"'
        return response

    def _format_shopping_list(self, ingredients):
        """Форматирование списка покупок."""
        lines = ['Список покупок:\n']

        for ingredient in ingredients:
            name = ingredient['ingredient__name']
            unit = ingredient['ingredient__measurement_unit']
            amount = ingredient['total_amount']
            lines.append(f"{name} ({unit}) - {amount}")

        return '\n'.join(lines)


<<<<<<< HEAD
class UserViewSet(DjoserUserViewSet):
=======
class UserViewSet(viewsets.ModelViewSet):
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
    """Вьюсет для пользователей."""

    queryset = User.objects.annotate(
        recipes_count=Count('recipes')
    ).order_by('id')
    serializer_class = UserSerializer
<<<<<<< HEAD
    permission_classes = (IsAuthenticatedOrReadOnly,)
    pagination_class = Pagination

    def get_permissions(self):
        if self.action == 'create':
            return [AllowAny()]
        return super().get_permissions()
=======
    permission_classes = (AllowAny,)
    pagination_class = Pagination

    def get_serializer_class(self):
        if self.action == 'create':
            return UserCreateSerializer
        if self.action == 'set_password':
            return SetPasswordSerializer
        return UserSerializer

    @action(
        detail=False,
        methods=['post'],
        permission_classes=[IsAuthenticated],
    )
    def set_password(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['new_password'])
        request.user.save()
        return Response(status=status.HTTP_204_NO_CONTENT)
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAuthenticated]
    )
    def me(self, request):
        """Получение информации о текущем пользователе."""
        serializer = UserSerializer(request.user, context={'request': request})
        return Response(serializer.data)

    @action(
        detail=False,
        methods=['put', 'delete'],
        permission_classes=[IsAuthenticated],
        url_path='me/avatar'
    )
    def avatar(self, request):
        """Обновление/удаление аватара."""
        user = request.user

        if request.method == 'DELETE':
            if user.avatar:
                user.avatar.delete()
                user.avatar = None
                user.save()
            return Response(status=status.HTTP_204_NO_CONTENT)

        serializer = UserAvatarSerializer(
            user, data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(
        detail=True,
        methods=['post', 'delete'],
        permission_classes=[IsAuthenticated]
    )
<<<<<<< HEAD
    def subscribe(self, request, id=None):
        """Подписка/отписка от автора."""
        author = get_object_or_404(User, id=id)
=======
    def subscribe(self, request, pk=None):
        """Подписка/отписка от автора."""
        author = get_object_or_404(User, id=pk)
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
        user = request.user

        if user == author:
            return Response(
                {'errors': 'Нельзя подписаться на самого себя'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if request.method == 'POST':
            if Follow.objects.filter(user=user, author=author).exists():
                return Response(
                    {'errors': 'Вы уже подписаны'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            Follow.objects.create(user=user, author=author)
            serializer = FollowSerializer(
                author,
                context={'request': request}
            )
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        deleted, _ = Follow.objects.filter(
            user=user, author=author
        ).delete()
        if deleted == 0:
            return Response(
                {'errors': 'Вы не были подписаны'},
                status=status.HTTP_400_BAD_REQUEST
            )
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(
        detail=False,
        methods=['get'],
        permission_classes=[IsAuthenticated]
    )
    def subscriptions(self, request):
        """Получение списка подписок текущего пользователя."""
        user = request.user
        follows = user.follower.select_related('author').order_by('id')

        paginator = Pagination()
        result_page = paginator.paginate_queryset(follows, request)

        authors = [follow.author for follow in result_page]
        serializer = FollowSerializer(
            authors,
            many=True,
            context={'request': request}
        )
        return paginator.get_paginated_response(serializer.data)
