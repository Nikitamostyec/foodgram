from django.db.models import Sum
from django.urls import reverse
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.permissions import (AllowAny, IsAuthenticated,
                                        IsAuthenticatedOrReadOnly)
from rest_framework.response import Response

from recipes.models import (
    Tag, Ingredient, Recipe, RecipeIngredient,
    Favorite, ShoppingCart
)
from api.serializers import (
    TagSerializer, IngredientSerializer,
    RecipeReadSerializer, RecipeWriteSerializer,
)
from api.short_serializers import RecipeShortSerializer
from api.pagination import CustomPagination
from api.permissions import IsAuthorOrReadOnly
from api.filters import IngredientSearchFilter, RecipeFilter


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

    permission_classes = (IsAuthorOrReadOnly,)
    pagination_class = CustomPagination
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
            'tags', 'ingredients', 'ingredient_amounts__ingredient'
        )
        return queryset

    # def create(self, request, *args, **kwargs):
    #     """Создание рецепта; ответ отдаём через RecipeReadSerializer."""
    #     serializer = self.get_serializer(data=request.data)
    #     serializer.is_valid(raise_exception=True)
    #     self.perform_create(serializer)
    #     instance = serializer.instance
    #     read_serializer = RecipeReadSerializer(
    #         instance,
    #         context={'request': request}
    #     )
    #     headers = self.get_success_headers(read_serializer.data)
    #     return Response(
    #         read_serializer.data,
    #         status=status.HTTP_201_CREATED,
    #         headers=headers
    #     )

    # def _build_recipe_response(self, request, instance, status_code):
    #     """Отдаёт рецепт в read-формате после записи."""
    #     read_serializer = RecipeReadSerializer(
    #         instance,
    #         context={'request': request}
    #     )
    #     headers = self.get_success_headers(read_serializer.data)
    #     return Response(
    #         read_serializer.data,
    #         status=status_code,
    #         headers=headers
    #     )

    # def update(self, request, *args, **kwargs):
    #     """Полное обновление рецепта с read-ответом."""
    #     partial = kwargs.pop('partial', False)
    #     instance = self.get_object()
    #     serializer = self.get_serializer(
    #         instance,
    #         data=request.data,
    #         partial=partial
    #     )
    #     serializer.is_valid(raise_exception=True)
    #     self.perform_update(serializer)
    #     return self._build_recipe_response(
    #         request,
    #         serializer.instance,
    #         status.HTTP_200_OK
    #     )

    # def partial_update(self, request, *args, **kwargs):
    #     """Частичное обновление рецепта с read-ответом."""
    #     kwargs['partial'] = True
    #     return self.update(request, *args, **kwargs)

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
