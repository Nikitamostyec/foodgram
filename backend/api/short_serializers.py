from rest_framework import serializers

from recipes.models import Recipe


class RecipeShortSerializer(serializers.ModelSerializer):
    """Краткий сериализатор для рецептов ."""

    image = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = ('id', 'name', 'image', 'cooking_time')

    def get_image(self, obj):
        if not obj.image:
            return ''
        request = self.context.get('request')
        url = obj.image.url
        if request:
            return request.build_absolute_uri(url)
        return url
