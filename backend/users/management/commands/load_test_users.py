from django.core.management.base import BaseCommand

from users.models import User


class Command(BaseCommand):
    help = (
        'Удаляет всех пользователей перед прогоном Postman, '
        'чтобы create_first_user / create_second_user / '
        'create_third_user не получали 400 (дубликат).'
    )

    def handle(self, *args, **options):
        deleted, _ = User.objects.all().delete()

        self.stdout.write(
            self.style.SUCCESS(
                f'Users removed: {deleted}. Users in DB: {
                    User.objects.count()}'
            )
        )
