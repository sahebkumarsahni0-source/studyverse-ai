from django.core.management.base import BaseCommand
from apps.admin_center.catalog_seeder import seed_all_india_catalog


class Command(BaseCommand):
    help = "Idempotently seed All-India Classes 1-12, Boards, Competitive Exams, Subjects & Topics."

    def handle(self, *args, **options):
        res = seed_all_india_catalog()
        t = res["totals"]
        self.stdout.write(
            self.style.SUCCESS(
                f"ALL-INDIA CATALOG READY: Categories={t['categories']}, Exams={t['exams']}, Subjects={t['subjects']}, Topics={t['topics']}"
            )
        )
