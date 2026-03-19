import django_filters
from rest_framework import filters as drf_filters
from recipes.models import Recipe, ShoppingCart, Favorite


class RecipeFilter(django_filters.FilterSet):
    """Фильтр для рецептов по тегам, автору, избранному и корзине."""

    # Postman: ?tags=slug1&tags=slug2 — рецепты,
    # у которых есть хотя бы один из тегов.
    tags = django_filters.CharFilter(method='filter_tags')

    def filter_tags(self, queryset, name, value):
        slugs = self.request.GET.getlist('tags')
        if not slugs:
            return queryset
        return queryset.filter(tags__slug__in=slugs).distinct()
    author = django_filters.NumberFilter(
        field_name='author__id'
    )
    # Postman шлёт is_favorited=1 / is_in_shopping_cart=1 — BooleanFilter
    #  это часто игнорирует.
    is_favorited = django_filters.CharFilter(method='filter_is_favorited')
    is_in_shopping_cart = django_filters.CharFilter(
        method='filter_is_in_shopping_cart'
    )

    class Meta:
        model = Recipe
        fields = ('author', 'tags')

    @staticmethod
    def _truthy_param(request, key):
        raw = request.GET.get(key)
        if raw is None or str(raw).strip() == '':
            return None
        return str(raw).lower() in ('1', 'true', 'yes', 'on')

    def filter_is_favorited(self, queryset, name, value):
        """Фильтр по избранному для текущего пользователя."""
        if not self._truthy_param(self.request, 'is_favorited'):
            return queryset
        if not self.request.user.is_authenticated:
            return queryset
        ids = Favorite.objects.filter(user=self.request.user).values_list(
            'recipe_id', flat=True
        )
        return queryset.filter(id__in=ids)

    def filter_is_in_shopping_cart(self, queryset, name, value):
        """Фильтр по корзине для текущего пользователя."""
        if not self._truthy_param(self.request, 'is_in_shopping_cart'):
            return queryset
        if not self.request.user.is_authenticated:
            return queryset
        ids = ShoppingCart.objects.filter(user=self.request.user).values_list(
            'recipe_id', flat=True
        )
        return queryset.filter(id__in=ids)


class IngredientSearchFilter(drf_filters.SearchFilter):
    """Поиск ингредиентов по параметру `name`."""

    search_param = 'name'
