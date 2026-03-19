from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Reset DB and seed data for Postman collection run'

    def add_arguments(self, parser):
        parser.add_argument(
            '--noinput',
            action='store_true',
            help='Run non-interactively (implied)',
        )

    def handle(self, *args, **options):
        self.stdout.write('Flushing database...')
        call_command('flush', interactive=False, verbosity=0)

        self.stdout.write('Running migrations...')
        call_command('migrate', interactive=False, verbosity=0)

        self.stdout.write('Loading ingredients (utf-8)...')
        call_command('load_ingredients', truncate=True, verbosity=0)

        self.stdout.write('Loading Postman tags...')
        call_command('load_postman_tags', verbosity=0)

        self.stdout.write('Cleaning user conflicts for Postman...')
        call_command('load_test_users', verbosity=0)

        self.stdout.write(self.style.SUCCESS('Postman reset complete.'))

