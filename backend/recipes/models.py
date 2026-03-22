from django.db import models
from django.core.validators import MinValueValidator

from users.models import User
from constants import (MAX_LENGTH_NAME_INGREDIENT,
                       MAX_LENGTH_UNIT, MIN_VALUE)


class Tag(models.Model):
    """Модель тегов."""

    name = models.CharField(
        'Название',
        max_length=MAX_LENGTH_NAME_INGREDIENT,
        unique=True,
    )
    slug = models.SlugField(
        'Уникальный слаг',
        max_length=MAX_LENGTH_NAME_INGREDIENT,
        unique=True,
    )

    class Meta:
        verbose_name = 'Тег'
        verbose_name_plural = 'Теги'
        ordering = ['name']

    def __str__(self):
        return self.name


class Ingredient(models.Model):
    """Модель ингредиентов"""
    name = models.CharField('Название', max_length=MAX_LENGTH_NAME_INGREDIENT)
    measurement_unit = models.CharField(
        'Единица измерения',
        max_length=MAX_LENGTH_UNIT,
    )

    class Meta:
        verbose_name = 'Ингредиент'
        verbose_name_plural = 'Ингредиенты'
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                fields=['name', 'measurement_unit'],
                name='unique_ingredient'
            )
        ]

    def __str__(self):
        return f'{self.name}, {self.measurement_unit}'


class Recipe(models.Model):
    """Модель рецептов."""

    author = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='recipes',
        verbose_name='Автор'
    )
    name = models.CharField('Название', max_length=MAX_LENGTH_NAME_INGREDIENT)
    image = models.ImageField('Изображение', upload_to='recipes/')
    text = models.TextField('Описание')
    ingredients = models.ManyToManyField(
        Ingredient,
        through='RecipeIngredient',
        verbose_name='Ингредиенты'
    )
    tags = models.ManyToManyField(
        Tag,
        verbose_name='Теги'
    )
    cooking_time = models.PositiveSmallIntegerField(
        'Время приготовления (мин)',
        validators=[MinValueValidator(MIN_VALUE)]
    )
    pub_date = models.DateTimeField('Дата публикации', auto_now_add=True)

    class Meta:
        verbose_name = 'Рецепт'
        verbose_name_plural = 'Рецепты'
        ordering = ['-pub_date']

    def __str__(self):
        return self.name


class RecipeIngredient(models.Model):
    """Связующая модель для рецептов и ингредиентов."""

    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='ingredient_amounts'
    )
    ingredient = models.ForeignKey(
        Ingredient,
        on_delete=models.CASCADE,
        verbose_name='Ингредиент',
        related_name='recipes'
    )
    amount = models.PositiveSmallIntegerField(
        'Количество',
        validators=[MinValueValidator(MIN_VALUE)]
    )

    class Meta:
        verbose_name = 'Ингредиент рецепта'
        verbose_name_plural = 'Ингредиенты рецептов'
        constraints = [
            models.UniqueConstraint(
                fields=['recipe', 'ingredient'],
                name='unique_recipe_ingredient'
            )
        ]

    def __str__(self):
        return f'{self.ingredient.name} - {self.amount}'


# class Favorite(models.Model):
#     """Избранное."""

#     user = models.ForeignKey(
#         User,
#         on_delete=models.CASCADE,
#         related_name='favorites'
#     )
#     recipe = models.ForeignKey(
#         Recipe,
#         on_delete=models.CASCADE,
#         related_name='favorites'
#     )

#     class Meta:
#         verbose_name = 'Избранное'
#         verbose_name_plural = 'Избранное'
#         constraints = [
#             models.UniqueConstraint(
#                 fields=['user', 'recipe'],
#                 name='unique_favorite'
#             )
#         ]

#     def __str__(self):
#         return f'{self.user} добавил {self.recipe}'


# class ShoppingCart(models.Model):
#     """Список покупок"""
#     user = models.ForeignKey(
#         User,
#         on_delete=models.CASCADE,
#         related_name='shopping_cart'
#     )
#     recipe = models.ForeignKey(
#         Recipe,
#         on_delete=models.CASCADE,
#         related_name='shopping_carts'
#     )

#     class Meta:
#         verbose_name = 'Корзина покупок'
#         verbose_name_plural = 'Корзина покупок'
#         constraints = [
#             models.UniqueConstraint(
#                 fields=['user', 'recipe'],
#                 name='unique_shopping_cart'
#             )
#         ]

#     def __str__(self):
#         return f'{self.user} добавил {self.recipe} в покупки'

class AbstractUserRecipeRelation(models.Model):
    """
    Абстрактная модель для связей пользователя с рецептом.

    Используется для избранного и корзины покупок.
    """

    user = models.ForeignKey(
        'users.User',
        on_delete=models.CASCADE,
        related_name='%(class)ss',
        verbose_name=('Пользователь')
    )
    recipe = models.ForeignKey(
        Recipe,
        on_delete=models.CASCADE,
        related_name='%(class)ss',
        verbose_name=('Рецепт')
    )

    class Meta:
        abstract = True
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'recipe'],
                name='%(class)s_unique_user_recipe'
            )
        ]

    def str(self):
        return f'{self.user} - {self.recipe}'


class Favorite(AbstractUserRecipeRelation):
    """Модель избранного (наследуется от абстрактной модели)."""

    class Meta:
        verbose_name = ('Избранное')
        verbose_name_plural = ('Избранное')


class ShoppingCart(AbstractUserRecipeRelation):
    """Модель корзины покупок (наследуется от абстрактной модели)."""

    class Meta:
        verbose_name = ('Корзина покупок')
        verbose_name_plural = ('Корзина покупок')
