import django_filters
from rest_framework import filters as drf_filters

from recipes.models import Favorite, Recipe, ShoppingCart


class RecipeFilter(django_filters.FilterSet):
    """Фильтр для рецептов по тегам, автору, избранному и корзине."""

    tags = django_filters.AllValuesMultipleFilter(
        field_name='tags__slug',
        lookup_expr='exact'
    )

    def filter_tags(self, queryset, name, value):
        slugs = self.request.GET.getlist('tags')
        if not slugs:
            return queryset
        return queryset.filter(tags__slug__in=slugs).distinct()
    author = django_filters.NumberFilter(
        field_name='author__id'
    )
    is_favorited = django_filters.BooleanFilter(method='filter_is_favorited')
    is_in_shopping_cart = django_filters.BooleanFilter(
        method='filter_is_in_shopping_cart'
    )

    class Meta:
        model = Recipe
        fields = ('author', 'tags')

    # @staticmethod
    # def _truthy_param(request, key):
    #     raw = request.GET.get(key)
    #     if raw is None or str(raw).strip() == '':
    #         return None
    #     return str(raw).lower() in ('1', 'true', 'yes', 'on')

    def filter_is_favorited(self, queryset, name, value):
        """Фильтр по избранному для текущего пользователя."""
        if value and self.request.user.is_authenticated:
            return queryset.filter(favorite__user=self.request.user)
        return queryset

    def filter_is_in_shopping_cart(self, queryset, name, value):
        """Фильтр по корзине для текущего пользователя."""
        if value and self.request.user.is_authenticated:
            return queryset.filter(shopping_cart__user=self.request.user)
        return queryset


class IngredientSearchFilter(drf_filters.SearchFilter):
    """Поиск ингредиентов по параметру `name`."""

    search_param = 'name'
