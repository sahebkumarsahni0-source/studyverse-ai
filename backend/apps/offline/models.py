from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel


class DownloadPackage(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="downloads")
    entity_type = models.CharField(max_length=32)  # note, licensed_video, pyq_pack
    entity_id = models.CharField(max_length=64)
    size_bytes = models.BigIntegerField(default=0)
    status = models.CharField(max_length=24, default="queued")


class SyncQueueEntry(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="sync_entries")
    idempotency_key = models.CharField(max_length=128, unique=True)
    entity_type = models.CharField(max_length=32)
    payload = models.JSONField(default=dict)
    status = models.CharField(max_length=24, default="pending")


class SyncConflict(TimeStampedUUIDModel):
    """Conflict-preserving record: never silently overwrite student work."""
    entry = models.ForeignKey(SyncQueueEntry, on_delete=models.CASCADE, related_name="conflicts")
    server_snapshot = models.JSONField(default=dict)
    client_snapshot = models.JSONField(default=dict)
    resolved = models.BooleanField(default=False)


class OfflineRevisionItem(TimeStampedUUIDModel):
    """Cloud-synced Offline Revision Vault item (notes, photo doubts, wrong mock MCQs, PDF bookmarks)."""
    ITEM_TYPE_CHOICES = [
        ("note", "Saved Note"),
        ("doubt", "Photo / AI Doubt"),
        ("wrong_mcq", "Wrong Mock MCQ"),
        ("pdf_bookmark", "PDF Bookmark"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="offline_revision_items")
    item_type = models.CharField(max_length=24, choices=ITEM_TYPE_CHOICES, default="note", db_index=True)
    title = models.CharField(max_length=200)
    subject = models.CharField(max_length=80, blank=True, default="")
    content_text = models.TextField()
    metadata_json = models.JSONField(default=dict, blank=True)
    is_mastered = models.BooleanField(default=False, db_index=True)

    class Meta:
        ordering = ["-created_at"]
