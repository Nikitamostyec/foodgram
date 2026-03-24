from rest_framework import serializers

from recipes.models import Recipe


class RecipeShortSerializer(serializers.ModelSerializer):
    """Краткий сериализатор для рецептов ."""

    class Meta:
        model = Recipe
        fields = ('id', 'name', 'image', 'cooking_time')

