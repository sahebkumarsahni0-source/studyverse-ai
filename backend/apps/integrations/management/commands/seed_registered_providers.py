"""Seeds all 20 implemented provider adapters into IntegrationProvider (ZERO fake API keys)."""
from django.core.management import call_command
from django.core.management.base import BaseCommand

from apps.integrations.adapters import ADAPTER_CLASSES
from apps.integrations.models import IntegrationCategory, IntegrationProvider


class Command(BaseCommand):
    help = "Register all implemented backend provider adapters in Addendum A IntegrationProvider."

    def handle(self, *args, **options):
        call_command("seed_integration_categories")
        created_count = 0
        for cls in ADAPTER_CLASSES:
            cat = IntegrationCategory.objects.get(slug=cls.category_slug)
            _, created = IntegrationProvider.objects.update_or_create(
                slug=cls.provider_slug,
                defaults={
                    "category": cat,
                    "name": cls.provider_name,
                    "adapter_key": f"apps.integrations.adapters.{cls.__name__}",
                    "adapter_implemented": True,
                    "config_schema": cls.config_schema,
                    "supports_health_check": True,
                },
            )
            if created:
                created_count += 1
        self.stdout.write(
            self.style.SUCCESS(
                f"Registered {created_count} new providers ({len(ADAPTER_CLASSES)} total implemented adapters). ZERO fake API keys inserted."
            )
        )
