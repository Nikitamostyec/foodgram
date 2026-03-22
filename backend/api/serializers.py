from django.db import transaction
from rest_framework import serializers

from recipes.models import (
    Tag, Ingredient, Recipe,
    RecipeIngredient
)
from users.serializers import UserSerializer
from .fields import Base64ImageField
from .short_serializers import RecipeShortSerializer
from constants import MIN_VALUE, MAX_LENGTH_NAME_INGREDIENT


class TagSerializer(serializers.ModelSerializer):
    """Сериализатор для тегов."""

    class Meta:
        model = Tag
        fields = ('id', 'name', 'slug')


class IngredientSerializer(serializers.ModelSerializer):
    """Сериализатор для ингредиентов."""

    class Meta:
        model = Ingredient
        fields = ('id', 'name', 'measurement_unit')


class RecipeIngredientSerializer(serializers.ModelSerializer):
    """Сериализатор для ингредиентов в рецепте."""

    id = serializers.IntegerField(source='ingredient.id')
    name = serializers.CharField(source='ingredient.name', read_only=True)
    measurement_unit = serializers.CharField(
        source='ingredient.measurement_unit',
        read_only=True
    )
    amount = serializers.IntegerField()

    class Meta:
        model = RecipeIngredient
        fields = ('id', 'name', 'measurement_unit', 'amount')


class RecipeReadSerializer(serializers.ModelSerializer):
    """Сериализатор для чтения рецептов."""

    author = UserSerializer(read_only=True)
    tags = TagSerializer(many=True, read_only=True)
    ingredients = RecipeIngredientSerializer(
        many=True,
        source='ingredient_amounts',
        read_only=True
    )
    is_favorited = serializers.SerializerMethodField()
    is_in_shopping_cart = serializers.SerializerMethodField()
    image = serializers.SerializerMethodField()

    class Meta:
        model = Recipe
        fields = (
            'id', 'tags', 'author', 'ingredients',
            'is_favorited', 'is_in_shopping_cart',
            'name', 'image', 'text', 'cooking_time'
        )

    def get_image(self, obj):
        if not obj.image:
            return ''
        request = self.context.get('request')
        url = obj.image.url
        if request:
            return request.build_absolute_uri(url)
        return url

    def get_is_favorited(self, obj):
        """Проверяет, находится ли рецепт в избранном у пользователя."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return obj.favorites.filter(user=request.user).exists()

    def get_is_in_shopping_cart(self, obj):
        """Проверяет, находится ли рецепт в корзине у текущего пользователя."""
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            return False
        return obj.shoppingcarts.filter(user=request.user).exists()


class RecipeIngredientWriteSerializer(serializers.Serializer):
    """Сериализатор для записи ингредиентов в рецепт."""

    id = serializers.PrimaryKeyRelatedField(
        queryset=Ingredient.objects.all(),
        source='ingredient'
    )
    amount = serializers.IntegerField(
        min_value=MIN_VALUE,
        error_messages={
            'min_value': f'Значение должно быть больше или равно {MIN_VALUE}'
        }
    )


class RecipeWriteSerializer(serializers.ModelSerializer):
    """Сериализатор для создания/обновления рецептов."""

    tags = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Tag.objects.all(),
        required=False,
    )
    ingredients = RecipeIngredientWriteSerializer(
        many=True,
        required=False,
    )
    image = Base64ImageField(required=False, allow_null=True)
    author = serializers.HiddenField(default=serializers.CurrentUserDefault())
    cooking_time = serializers.IntegerField(min_value=MIN_VALUE,
                                            required=False)
    name = serializers.CharField(
        max_length=MAX_LENGTH_NAME_INGREDIENT,
        allow_blank=False,
        required=False,
    )
    text = serializers.CharField(allow_blank=False, required=False)

    class Meta:
        model = Recipe
        fields = (
            'id', 'tags', 'author', 'ingredients',
            'name', 'image', 'text', 'cooking_time'
        )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance is not None:
            self.fields.pop('author', None)

    def validate_image(self, value):
        if value in (None, ''):
            raise serializers.ValidationError('Изображение обязательно.')
        return value

    def validate(self, data):
        is_update = self.instance is not None
        initial = getattr(self, 'initial_data', {})

        if is_update:
            if 'ingredients' not in initial:
                raise serializers.ValidationError(
                    {'ingredients': 'Обязательное поле.'}
                )
            if 'tags' not in initial:
                raise serializers.ValidationError(
                    {'tags': 'Обязательное поле.'}
                )

        if 'ingredients' in initial:
            ingredients = data.get('ingredients')
            if not ingredients:
                raise serializers.ValidationError(
                    {'ingredients': 'Нужен хотя бы один ингредиент'}
                )
            ingredient_ids = [item['ingredient'].pk for item in ingredients]
            if len(ingredient_ids) != len(set(ingredient_ids)):
                raise serializers.ValidationError(
                    {'ingredients': 'Ингредиенты не должны повторяться'}
                )
        elif not is_update:
            raise serializers.ValidationError(
                {'ingredients': 'Нужен хотя бы один ингредиент'}
            )

        if 'tags' in initial:
            tags = data.get('tags')
            if not tags:
                raise serializers.ValidationError(
                    {'tags': 'Нужно выбрать хотя бы один тег'}
                )
            tag_ids = [tag.id for tag in tags]
            if len(tag_ids) != len(set(tag_ids)):
                raise serializers.ValidationError(
                    {'tags': 'Теги не должны повторяться'}
                )
        elif not is_update:
            raise serializers.ValidationError(
                {'tags': 'Нужно выбрать хотя бы один тег'}
            )

        if not is_update:
            if 'name' not in initial or initial.get('name') == '':
                raise serializers.ValidationError(
                    {'name': 'Обязательное поле.'}
                )
            if 'text' not in initial or initial.get('text') == '':
                raise serializers.ValidationError(
                    {'text': 'Обязательное поле.'}
                )
            if 'cooking_time' not in initial or initial.get('cooking_time') in (
                None, '',
            ):
                raise serializers.ValidationError(
                    {'cooking_time': 'Обязательное поле.'}
                )
            if 'image' not in initial or initial.get('image') in (None, ''):
                raise serializers.ValidationError(
                    {'image': 'Обязательное поле.'}
                )

        return data

    @transaction.atomic
    def create(self, validated_data):
        """Создание нового рецепта."""
        tags = validated_data.pop('tags')
        ingredients_data = validated_data.pop('ingredients')

        recipe = Recipe.objects.create(**validated_data)
        recipe.tags.set(tags)

        self._create_ingredients(recipe, ingredients_data)

        return recipe

    @transaction.atomic
    def update(self, instance, validated_data):
        """Обновление существующего рецепта."""
        validated_data.pop('author', None)
        tags = validated_data.pop('tags', None)
        ingredients_data = validated_data.pop('ingredients', None)

        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        if tags is not None:
            instance.tags.set(tags)
        if ingredients_data is not None:
            RecipeIngredient.objects.filter(recipe=instance).delete()
            self._create_ingredients(instance, ingredients_data)

        return instance

    def _create_ingredients(self, recipe, ingredients_data):
        """Создание связей рецепта с ингредиентами."""
        recipe_ingredients = [
            RecipeIngredient(
                recipe=recipe,
                ingredient=item['ingredient'],
                amount=item['amount']
            )
            for item in ingredients_data
        ]

        RecipeIngredient.objects.bulk_create(recipe_ingredients)

    def to_representation(self, instance):
        request = self.context.get('request')
        return RecipeReadSerializer(instance,
                                    context={'request': request}).data
