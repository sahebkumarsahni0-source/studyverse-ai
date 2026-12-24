"""Security models (L0): append-only AuditLog, ConsentRecord, SecurityAlert."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class AuditLog(TimeStampedUUIDModel):
    """Append-only platform audit log (never store plaintext secrets)."""
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="security_audit_logs",
    )
    action = models.CharField(max_length=128, db_index=True)
    target_module = models.CharField(max_length=64, db_index=True)
    target_id = models.CharField(max_length=128, blank=True)
    metadata = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("AuditLog entries are append-only and cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("AuditLog entries are append-only and cannot be deleted.")


class ConsentRecord(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="consents")
    consent_type = models.CharField(max_length=64, db_index=True)
    version = models.CharField(max_length=32)
    is_granted = models.BooleanField(default=False)
    metadata = models.JSONField(default=dict)


class SecurityAlert(TimeStampedUUIDModel):
    SEVERITY_CHOICES = [("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")]
    severity = models.CharField(max_length=16, choices=SEVERITY_CHOICES, default="medium", db_index=True)
    title = models.CharField(max_length=255)
    details = models.JSONField(default=dict)
    is_resolved = models.BooleanField(default=False)
