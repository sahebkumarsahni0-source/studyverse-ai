"""Core shared models (L0): StoredFile, PlatformSetting, FeatureFlag."""
from __future__ import annotations

import uuid
from django.db import models


class TimeStampedUUIDModel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class StoredFile(TimeStampedUUIDModel):
    """Unified private attachment abstraction (consolidates Parts 5/9/11/13/14/16/17/24)."""
    owner_module = models.CharField(max_length=64, db_index=True)
    object_key = models.CharField(max_length=512, unique=True)
    original_name = models.CharField(max_length=255)
    content_type = models.CharField(max_length=128)
    size_bytes = models.BigIntegerField(default=0)
    is_private = models.BooleanField(default=True)
    is_deleted = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"{self.owner_module}:{self.original_name}"


class PlatformSetting(TimeStampedUUIDModel):
    key = models.CharField(max_length=128, unique=True)
    value_json = models.JSONField(default=dict)
    description = models.TextField(blank=True)
    is_public = models.BooleanField(default=False)

    def __str__(self) -> str:
        return self.key


class FeatureFlag(TimeStampedUUIDModel):
    key = models.CharField(max_length=128, unique=True)
    is_enabled = models.BooleanField(default=False)
    rollout_percentage = models.PositiveSmallIntegerField(default=0)
    description = models.TextField(blank=True)

    def __str__(self) -> str:
        return f"{self.key}={self.is_enabled}"
