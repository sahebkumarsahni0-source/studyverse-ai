from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class SearchIndexEntry(TimeStampedUUIDModel):
    entity_type = models.CharField(max_length=32, db_index=True)
    entity_id = models.CharField(max_length=64, db_index=True)
    language = models.CharField(max_length=16, default="hi")
    title = models.CharField(max_length=255)
    body_text = models.TextField()
    is_public = models.BooleanField(default=True)

    class Meta:
        unique_together = ("entity_type", "entity_id", "language")

class RecentSearch(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recent_searches")
    query = models.CharField(max_length=160)
