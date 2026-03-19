from django.core.management.base import BaseCommand

from recipes.models import Tag


class Command(BaseCommand):
    help = ('Create 3 tags required by Postman '
            '(ordered by name: Breakfast, Dinner, Lunch)')

    def handle(self, *args, **options):
        Tag.objects.all().delete()
        Tag.objects.bulk_create(
            [
                Tag(name='Breakfast', slug='breakfast'),
                Tag(name='Dinner', slug='dinner'),
                Tag(name='Lunch', slug='lunch'),
            ]
        )
        self.stdout.write(
            self.style.SUCCESS(
                f'Postman tags: {
                    list(Tag.objects.order_by("name").values_list("slug",
                                                                  flat=True))}'
            )
        )
