import base64

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from rest_framework.test import APITestCase

from recipes.models import (
    Tag, Ingredient, Recipe, RecipeIngredient,
    Favorite, ShoppingCart
)
from users.models import User


# Минимальная валидная PNG 1x1 (base64)
SMALL_PNG_BASE64 = (
    'data:image/png;base64,'
    # 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=='
)


def create_user(email='user@test.com', password='testpass123', **kwargs):
    """Создаёт пользователя и возвращает его."""
    user = User.objects.create_user(
        email=email,
        username=kwargs.get('username', email.split('@')[0]),
        first_name=kwargs.get('first_name', 'Test'),
        last_name=kwargs.get('last_name', 'User'),
        password=password,
    )
    return user


class TagAPITestCase(APITestCase):
    """Тесты API тегов."""

    def setUp(self):
        self.tag1 = Tag.objects.create(name='Завтрак', slug='breakfast')
        self.tag2 = Tag.objects.create(name='Обед', slug='lunch')

    def test_tag_list_anonymous(self):
        """Список тегов доступен без авторизации."""
        response = self.client.get('/api/tags/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)
        slugs = [t['slug'] for t in response.data]
        self.assertIn('breakfast', slugs)
        self.assertIn('lunch', slugs)

    def test_tag_retrieve(self):
        """Получение одного тега по id."""
        response = self.client.get(f'/api/tags/{self.tag1.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Завтрак')
        self.assertEqual(response.data['slug'], 'breakfast')


class IngredientAPITestCase(APITestCase):
    """Тесты API ингредиентов."""

    def setUp(self):
        self.ing1 = Ingredient.objects.create(
            name='Молоко',
            measurement_unit='мл'
        )
        self.ing2 = Ingredient.objects.create(
            name='Мука',
            measurement_unit='г'
        )

    def test_ingredient_list_anonymous(self):
        """Список ингредиентов доступен без авторизации."""
        response = self.client.get('/api/ingredients/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_ingredient_search(self):
        """Поиск ингредиентов по имени."""
        response = self.client.get('/api/ingredients/?search=Мол')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(response.data[0]['name'], 'Молоко')


class RecipeAPITestCase(APITestCase):
    """Тесты API рецептов."""

    def setUp(self):
        self.user = create_user()
        self.tag = Tag.objects.create(name='Ужин', slug='dinner')
        self.ingredient = Ingredient.objects.create(
            name='Соль',
            measurement_unit='г'
        )
        self.recipe = Recipe.objects.create(
            author=self.user,
            name='Тестовый рецепт',
            text='Описание рецепта',
            cooking_time=30,
            image=SimpleUploadedFile(
                'test.png',
                base64.b64decode(SMALL_PNG_BASE64.split(',')[1]),
                content_type='image/png'
            )
        )
        self.recipe.tags.add(self.tag)
        RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            amount=5
        )

    def test_recipe_list_anonymous(self):
        """Список рецептов доступен без авторизации."""
        response = self.client.get('/api/recipes/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('results', response.data)
        self.assertGreaterEqual(len(response.data['results']), 1)

    def test_recipe_retrieve(self):
        """Получение рецепта по id."""
        response = self.client.get(f'/api/recipes/{self.recipe.id}/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['name'], 'Тестовый рецепт')
        self.assertEqual(len(response.data['ingredients']), 1)
        self.assertEqual(response.data['ingredients'][0]['amount'], 5)

    def test_recipe_create_requires_auth(self):
        """Создание рецепта без авторизации возвращает 401 или 403."""
        payload = {
            'name': 'Новый рецепт',
            'text': 'Текст',
            'cooking_time': 15,
            'tags': [self.tag.id],
            'ingredients': [{'id': self.ingredient.id, 'amount': 10}],
            'image': SMALL_PNG_BASE64,
        }
        response = self.client.post('/api/recipes/', payload, format='json')
        self.assertIn(
            response.status_code,
            (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN),
            'Неавторизованный пользователь не должен создавать рецепты',
        )

    def test_recipe_create_authenticated(self):
        """Авторизованный пользователь может создать рецепт."""
        self.client.force_authenticate(user=self.user)
        payload = {
            'name': 'Новый рецепт',
            'text': 'Текст рецепта',
            'cooking_time': 20,
            'tags': [self.tag.id],
            'ingredients': [{'id': self.ingredient.id, 'amount': 10}],
            'image': SMALL_PNG_BASE64,
        }
        response = self.client.post('/api/recipes/', payload, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Recipe.objects.filter(name='Новый рецепт').exists())

    def test_recipe_filter_by_tag(self):
        """Фильтрация рецептов по тегу."""
        response = self.client.get(f'/api/recipes/?tags={self.tag.slug}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(len(response.data['results']), 1)


class RecipeFavoriteAPITestCase(APITestCase):
    """Тесты избранного (favorite)."""

    def setUp(self):
        self.user = create_user()
        self.other_user = create_user(email='other@test.com', username='other')
        self.tag = Tag.objects.create(name='Тег', slug='tag')
        self.ingredient = Ingredient.objects.create(
            name='Ингредиент',
            measurement_unit='г'
        )
        self.recipe = Recipe.objects.create(
            author=self.other_user,
            name='Рецепт для избранного',
            text='Описание',
            cooking_time=10,
            image=SimpleUploadedFile(
                'r.png',
                base64.b64decode(SMALL_PNG_BASE64.split(',')[1]),
                content_type='image/png'
            )
        )
        self.recipe.tags.add(self.tag)
        RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            amount=1
        )

    def test_favorite_add_requires_auth(self):
        """Добавление в избранное без авторизации — 401."""
        response = self.client.post(f'/api/recipes/{self.recipe.id}/favorite/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_favorite_add_success(self):
        """Добавление рецепта в избранное."""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/recipes/{self.recipe.id}/favorite/')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            Favorite.objects.filter(
                user=self.user, recipe=self.recipe).exists()
        )

    def test_favorite_add_duplicate_returns_400(self):
        """Повторное добавление в избранное возвращает 400."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.post(f'/api/recipes/{self.recipe.id}/favorite/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_favorite_remove_success(self):
        """Удаление рецепта из избранного."""
        Favorite.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(
            f'/api/recipes/{self.recipe.id}/favorite/'
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            Favorite.objects.filter(
                user=self.user, recipe=self.recipe).exists()
        )

    def test_favorite_remove_not_in_list_returns_400(self):
        """Удаление из избранного, если рецепта там нет — 400."""
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(
            f'/api/recipes/{self.recipe.id}/favorite/'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class RecipeShoppingCartAPITestCase(APITestCase):
    """Тесты списка покупок (shopping_cart)."""

    def setUp(self):
        self.user = create_user()
        self.tag = Tag.objects.create(name='Тег', slug='tag')
        self.ingredient = Ingredient.objects.create(
            name='Ингредиент',
            measurement_unit='г'
        )
        self.recipe = Recipe.objects.create(
            author=self.user,
            name='Рецепт для корзины',
            text='Описание',
            cooking_time=15,
            image=SimpleUploadedFile(
                'r.png',
                base64.b64decode(SMALL_PNG_BASE64.split(',')[1]),
                content_type='image/png'
            )
        )
        self.recipe.tags.add(self.tag)
        RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            amount=2
        )

    def test_shopping_cart_add_requires_auth(self):
        """Добавление в корзину без авторизации — 401."""
        response = self.client.post(
            f'/api/recipes/{self.recipe.id}/shopping_cart/'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_shopping_cart_add_success(self):
        """Добавление рецепта в список покупок."""
        self.client.force_authenticate(user=self.user)
        response = self.client.post(
            f'/api/recipes/{self.recipe.id}/shopping_cart/'
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(
            ShoppingCart.objects.filter(
                user=self.user, recipe=self.recipe
            ).exists()
        )

    def test_shopping_cart_remove_success(self):
        """Удаление рецепта из списка покупок."""
        ShoppingCart.objects.create(user=self.user, recipe=self.recipe)
        self.client.force_authenticate(user=self.user)
        response = self.client.delete(
            f'/api/recipes/{self.recipe.id}/shopping_cart/'
        )
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(
            ShoppingCart.objects.filter(
                user=self.user, recipe=self.recipe
            ).exists()
        )


class RecipeDownloadShoppingCartTestCase(APITestCase):
    """Тест скачивания списка покупок."""

    def setUp(self):
        self.user = create_user()
        self.tag = Tag.objects.create(name='Тег', slug='tag')
        self.ingredient = Ingredient.objects.create(
            name='Морковь',
            measurement_unit='г'
        )
        self.recipe = Recipe.objects.create(
            author=self.user,
            name='Рецепт',
            text='Описание',
            cooking_time=10,
            image=SimpleUploadedFile(
                'r.png',
                base64.b64decode(SMALL_PNG_BASE64.split(',')[1]),
                content_type='image/png'
            )
        )
        self.recipe.tags.add(self.tag)
        RecipeIngredient.objects.create(
            recipe=self.recipe,
            ingredient=self.ingredient,
            amount=100
        )
        ShoppingCart.objects.create(user=self.user, recipe=self.recipe)

    def test_download_shopping_cart_requires_auth(self):
        """Скачивание списка покупок без авторизации — 401."""
        response = self.client.get(
            '/api/recipes/download_shopping_cart/'
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_download_shopping_cart_returns_txt(self):
        """Скачивание возвращает текстовый файл со списком."""
        self.client.force_authenticate(user=self.user)
        response = self.client.get(
            '/api/recipes/download_shopping_cart/'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('text/plain', response.get('Content-Type', ''))
        self.assertIn('Список покупок', response.content.decode())
        self.assertIn('Морковь', response.content.decode())
