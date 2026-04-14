from django.core.management.base import BaseCommand
from growth_tracker.sample_resources import upsert_sample_resources


class Command(BaseCommand):
    help = 'Create sample educational resources (articles, videos, PDFs)'

    def add_arguments(self, parser):
        parser.add_argument(
            '--reset',
            action='store_true',
            help='Delete existing resources before creating samples',
        )

    def handle(self, *args, **options):
        created_count, updated_count = upsert_sample_resources(reset=options.get('reset', False))
        self.stdout.write(self.style.SUCCESS(f"Done. Created {created_count}, updated {updated_count} educational resources."))
