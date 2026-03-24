import django_filters
from rest_framework import filters as drf_filters

from recipes.models import Recipe


class RecipeFilter(django_filters.FilterSet):
    """Фильтр для рецептов по тегам, автору, избранному и корзине."""

    tags = django_filters.AllValuesMultipleFilter(
        field_name='tags__slug',
        lookup_expr='exact'
    )

    is_favorited = django_filters.CharFilter(method='filter_is_favorited')
    is_in_shopping_cart = django_filters.CharFilter(
        method='filter_is_in_shopping_cart'
    )

    class Meta:
        model = Recipe
        fields = ('author', 'is_favorited', 'is_in_shopping_cart')

    @staticmethod
    def _truthy(value):
        if value in (True, False):
            return value
        if value in (None, ''):
            return False
        return str(value).strip().lower() in ('1', 'true', 'yes', 'on')

    def filter_is_favorited(self, queryset, name, value):
        """Фильтр по избранному для текущего пользователя."""
<<<<<<< HEAD
        if not self._truthy(value) or not self.request.user.is_authenticated:
=======
        if not self._truthy(value):
            return queryset
        if not self.request.user.is_authenticated:
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
            return queryset
        return queryset.filter(
            favorites__user=self.request.user
        ).distinct()

    def filter_is_in_shopping_cart(self, queryset, name, value):
        """Фильтр по корзине для текущего пользователя."""
<<<<<<< HEAD
        if not self._truthy(value) or not self.request.user.is_authenticated:
=======
        if not self._truthy(value):
            return queryset
        if not self.request.user.is_authenticated:
>>>>>>> 6cf3e146c949c0d73bf123666aa1febbc361c417
            return queryset
        return queryset.filter(
            shoppingcarts__user=self.request.user
        ).distinct()


class IngredientSearchFilter(drf_filters.SearchFilter):
    """Поиск ингредиентов по параметру `name`."""

    search_param = 'name'
