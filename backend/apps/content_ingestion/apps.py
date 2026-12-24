from django.apps import AppConfig


class ContentIngestionConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.content_ingestion"
    verbose_name = "Automated Content Discovery & Import"
