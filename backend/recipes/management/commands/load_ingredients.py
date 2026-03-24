import csv
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from constants import INGREDIENTS_CSV_RELATIVE
from recipes.models import Ingredient

_DEFAULT_INGREDIENTS_PATH = (
    Path(settings.BASE_DIR).parent / INGREDIENTS_CSV_RELATIVE
)


class Command(BaseCommand):
    help = f'Load ingredients from {INGREDIENTS_CSV_RELATIVE}'

    def add_arguments(self, parser):
        parser.add_argument(
            '--path',
            default=str(_DEFAULT_INGREDIENTS_PATH),
            help=(
                f'Path to ingredients CSV '
                f'(default: <repo>/{INGREDIENTS_CSV_RELATIVE})'
            ),
        )
        parser.add_argument(
            '--truncate',
            action='store_true',
            help='Delete existing ingredients before loading',
        )

    def handle(self, *args, **options):
        csv_path = Path(options['path'])
        if not csv_path.exists():
            raise SystemExit(f'CSV not found: {csv_path}')

        if options['truncate']:
            Ingredient.objects.all().delete()

        batch = []
        created = 0
        skipped = 0

        with csv_path.open('r', encoding='utf-8') as f:
            reader = csv.reader(f)
            for row in reader:
                if not row or len(row) < 2:
                    continue
                name = row[0].strip()
                unit = row[1].strip()
                if not name or not unit:
                    continue
                batch.append(Ingredient(name=name, measurement_unit=unit))
                if len(batch) >= 1000:
                    created += self._flush(batch)
                    batch = []

        if batch:
            created += self._flush(batch)

        total = Ingredient.objects.count()
        self.stdout.write(self.style.SUCCESS(
            f'Loaded ingredients: created={created}, '
            f'total={total}, skipped={skipped}'
        ))

    @staticmethod
    def _flush(batch):
        before = Ingredient.objects.count()
        Ingredient.objects.bulk_create(
            batch, ignore_conflicts=True, batch_size=1000)
        after = Ingredient.objects.count()
        return max(after - before, 0)
