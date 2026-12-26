from django.core.management.base import BaseCommand
from django.db import transaction


class Command(BaseCommand):
    help = "Load original local practice problems, curriculum, and demo contests"

    @transaction.atomic
    def handle(self, *args, **options):
        from apps.problems.catalog import seed_catalog
        from apps.contests.seed import seed_contests
        from apps.learning.seed import seed_learning
        seed_catalog()
        seed_learning()
        seed_contests()
        self.stdout.write("KTDOJ demo data ready")
