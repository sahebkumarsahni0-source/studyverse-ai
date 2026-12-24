from __future__ import annotations
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class CurrentAffairsArticle(TimeStampedUUIDModel):
    title = models.CharField(max_length=255)
    summary = models.TextField()
    language = models.CharField(max_length=16, default="hi")
    primary_source_name = models.CharField(max_length=128)  # e.g., PIB, Bihar Govt
    primary_source_url = models.URLField(max_length=512)
    published_date = models.DateField(db_index=True)
    is_published = models.BooleanField(default=False)
