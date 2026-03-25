import base64

from django.contrib.auth import get_user_model
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction

from recipes.models import Ingredient, Recipe, RecipeIngredient, Tag

User = get_user_model()


class Command(BaseCommand):
    help = 'Создаёт демо-пользователей и рецепты'

    # 1x1 PNG, чтобы корректно заполнить обязательное поле image.
    _TINY_PNG_B64 = (
        'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/'
        'x8AAwMCAO0N2XQAAAAASUVORK5CYII='
    )

    USERS = [
        {
            'email': 'anton@example.com',
            'username': 'anton_chef',
            'first_name': 'Антон',
            'last_name': 'Петров',
            'password': 'Anton123!',
        },
        {
            'email': 'ivan@example.com',
            'username': 'ivan_cook',
            'first_name': 'Иван',
            'last_name': 'Сидоров',
            'password': 'Ivan123!',
        },
        {
            'email': 'maria@example.com',
            'username': 'maria_kitchen',
            'first_name': 'Мария',
            'last_name': 'Иванова',
            'password': 'Maria123!',
        },
    ]

    RECIPES = [
        {
            'author': 'anton_chef',
            'name': 'Котлеты домашние',
            'text': 'Смешайте фарш с луком, сформируйте котлеты и обжарьте.',
            'cooking_time': 40,
            'ingredients': [
                (['фарш', 'свинина', 'говядина'], 500),
                (['лук'], 120),
                (['яйцо'], 1),
                (['хлеб', 'батон'], 80),
                (['молоко'], 120),
                (['соль'], 5),
                (['перец черный', 'перец'], 3),
            ],
            'tags': ['dinner', 'lunch'],
        },
        {
            'author': 'anton_chef',
            'name': 'Куриный суп',
            'text': 'Сварите куриный бульон, добавьте овощи и лапшу.',
            'cooking_time': 50,
            'ingredients': [
                (['курица', 'куриное филе', 'бедро'], 700),
                (['картофель'], 300),
                (['морковь'], 120),
                (['лук'], 100),
                (['вермишель', 'лапша'], 120),
                (['укроп', 'петрушка'], 20),
                (['соль'], 5),
            ],
            'tags': ['lunch'],
        },
        {
            'author': 'anton_chef',
            'name': 'Жаркое в горшочках',
            'text': 'Запеките мясо с картофелем и луком в духовке.',
            'cooking_time': 70,
            'ingredients': [
                (['говядина', 'свинина'], 500),
                (['картофель'], 700),
                (['лук'], 150),
                (['морковь'], 120),
                (['чеснок'], 15),
                (['лавровый лист', 'лист лавровый'], 2),
                (['соль'], 5),
                (['перец черный', 'перец'], 3),
            ],
            'tags': ['dinner'],
        },
        {
            'author': 'anton_chef',
            'name': 'Оливье',
            'text': 'Нарежьте ингредиенты кубиками, заправьте майонезом.',
            'cooking_time': 30,
            'ingredients': [
                (['картофель'], 350),
                (['морковь'], 120),
                (['яйцо'], 4),
                (['огурец соленый', 'огурцы маринованные'], 180),
                (['горошек', 'горошек зеленый'], 200),
                (['колбаса вареная', 'ветчина'], 250),
                (['майонез'], 120),
                (['соль'], 3),
            ],
            'tags': ['lunch', 'dinner'],
        },
        {
            'author': 'ivan_cook',
            'name': 'Борщ',
            'text': 'Сварите свекольный суп с капустой и мясом.',
            'cooking_time': 90,
            'ingredients': [
                (['говядина', 'свинина'], 600),
                (['свекла'], 350),
                (['капуста'], 300),
                (['картофель'], 300),
                (['морковь'], 120),
                (['лук'], 120),
                (['томатная паста', 'помидоры'], 80),
                (['чеснок'], 10),
                (['соль'], 5),
                (['укроп', 'петрушка'], 20),
            ],
            'tags': ['lunch'],
        },
        {
            'author': 'ivan_cook',
            'name': 'Греческий салат',
            'text': 'Соедините овощи, сыр и маслины, заправьте маслом.',
            'cooking_time': 20,
            'ingredients': [
                (['помидоры', 'томат'], 250),
                (['огурцы', 'огурец'], 220),
                (['перец сладкий', 'болгарский перец'], 160),
                (['лук красный', 'лук'], 80),
                (['маслины', 'оливки'], 80),
                (['фета', 'сыр'], 150),
                (['масло оливковое', 'оливковое масло'], 30),
                (['соль'], 2),
                (['перец черный', 'перец'], 1),
            ],
            'tags': ['lunch', 'dinner'],
        },
        {
            'author': 'maria_kitchen',
            'name': 'Шоколадный торт',
            'text': 'Испеките коржи и соберите торт с кремом.',
            'cooking_time': 120,
            'ingredients': [
                (['мука'], 300),
                (['какао'], 60),
                (['сахар'], 220),
                (['яйцо'], 4),
                (['масло сливочное', 'сливочное масло'], 180),
                (['молоко'], 220),
                (['сметана', 'сливки'], 250),
                (['разрыхлитель', 'сода'], 10),
                (['соль'], 1),
            ],
            'tags': ['breakfast'],
        },
    ]

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Удалить существующие демо-рецепты и создать заново',
        )

    @transaction.atomic
    def handle(self, *args, **options):
        users_by_username = self._ensure_users()
        tags_by_slug = self._ensure_tags()
        ingredients_by_name = self._load_ingredients_index()

        if options['reset']:
            Recipe.objects.filter(
                name__in=[r['name'] for r in self.RECIPES]).delete()

        created = 0
        updated = 0

        for idx, recipe_data in enumerate(self.RECIPES, start=1):
            author = users_by_username[recipe_data['author']]
            recipe, was_created = Recipe.objects.get_or_create(
                author=author,
                name=recipe_data['name'],
                defaults={
                    'text': recipe_data['text'],
                    'cooking_time': recipe_data['cooking_time'],
                }
            )
            recipe.text = recipe_data['text']
            recipe.cooking_time = recipe_data['cooking_time']
            if not recipe.image:
                recipe.image.save(
                    f'demo_recipe_{idx}.png',
                    ContentFile(base64.b64decode(self._TINY_PNG_B64)),
                    save=False,
                )
            recipe.save()

            recipe.tags.set(
                [
                    tags_by_slug[slug] for slug in recipe_data[
                        'tags'] if slug in tags_by_slug
                ]
            )

            RecipeIngredient.objects.filter(recipe=recipe).delete()
            ingredients_payload = self._build_recipe_ingredients(
                recipe, recipe_data['ingredients'], ingredients_by_name
            )
            RecipeIngredient.objects.bulk_create(ingredients_payload)

            if was_created:
                created += 1
            else:
                updated += 1

        self.stdout.write(self.style.SUCCESS(
            f'Demo data loaded: users={len(users_by_username)}, '
            f'recipes_created={created}, recipes_updated={updated}'
        ))

    def _ensure_users(self):
        users_by_username = {}
        for item in self.USERS:
            user, _ = User.objects.get_or_create(
                email=item['email'],
                defaults={
                    'username': item['username'],
                    'first_name': item['first_name'],
                    'last_name': item['last_name'],
                },
            )
            user.username = item['username']
            user.first_name = item['first_name']
            user.last_name = item['last_name']
            user.is_staff = False
            user.is_superuser = False
            user.set_password(item['password'])
            user.save()
            users_by_username[item['username']] = user
        return users_by_username

    def _ensure_tags(self):
        tags_seed = [
            ('breakfast', 'Завтрак'),
            ('lunch', 'Обед'),
            ('dinner', 'Ужин'),
        ]
        tags_by_slug = {}
        for slug, name in tags_seed:
            tag, _ = Tag.objects.get_or_create(slug=slug,
                                               defaults={'name': name})
            tags_by_slug[slug] = tag
        return tags_by_slug

    def _load_ingredients_index(self):
        ingredients = Ingredient.objects.all()
        by_name = {ing.name.lower(): ing for ing in ingredients}
        if not by_name:
            raise SystemExit(
                'Ингредиенты не найдены. Сначала выполните: '
                'python manage.py load_ingredients'
            )
        return by_name

    def _build_recipe_ingredients(self, recipe, ingredients_data,
                                  index_by_name):
        payload = []
        fallback = next(iter(index_by_name.values()))
        for aliases, amount in ingredients_data:
            ingredient = self._resolve_ingredient(aliases,
                                                  index_by_name) or fallback
            payload.append(
                RecipeIngredient(
                    recipe=recipe,
                    ingredient=ingredient,
                    amount=amount,
                )
            )
        return payload

    @staticmethod
    def _resolve_ingredient(aliases, index_by_name):
        # 1) Точное совпадение по одному из вариантов.
        for alias in aliases:
            exact = index_by_name.get(alias.lower())
            if exact:
                return exact

        # 2) Поиск по вхождению в название ингредиента из базы.
        for alias in aliases:
            alias_l = alias.lower()
            for db_name, ingredient in index_by_name.items():
                if alias_l in db_name:
                    return ingredient
        return None
