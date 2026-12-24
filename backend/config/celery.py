"""Celery configuration placeholder (isolated queues: critical, default, heavy, moderation)."""
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")

try:
    from celery import Celery

    app = Celery("studyverse_ai")
    app.config_from_object("django.conf:settings", namespace="CELERY")
    app.autodiscover_tasks()
except ImportError:
    app = None
