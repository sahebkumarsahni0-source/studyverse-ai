"""Addendum A — All 10 Centralized API & Integration Manager Models (#411-#420)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class IntegrationCategory(TimeStampedUUIDModel):
    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    description = models.TextField(blank=True)
    allows_auto_fallback = models.BooleanField(default=True)
    is_non_idempotent = models.BooleanField(default=False)  # True for payments/financial ops!

    def __str__(self) -> str:
        return self.name


class IntegrationProvider(TimeStampedUUIDModel):
    category = models.ForeignKey(IntegrationCategory, on_delete=models.PROTECT, related_name="providers")
    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    adapter_key = models.CharField(max_length=128, blank=True)
    adapter_implemented = models.BooleanField(default=False)  # Honest flag!
    config_schema = models.JSONField(default=dict)
    supports_health_check = models.BooleanField(default=True)

    def __str__(self) -> str:
        return f"{self.name} ({self.category.slug})"


class IntegrationEnvironment(TimeStampedUUIDModel):
    name = models.CharField(max_length=32, unique=True)  # development, testing, staging, production
    requires_mfa_for_secrets = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class IntegrationConfiguration(TimeStampedUUIDModel):
    HEALTH_CHOICES = [
        ("healthy", "Healthy"),
        ("degraded", "Degraded"),
        ("unavailable", "Unavailable"),
        ("disabled", "Disabled"),
        ("not_configured", "Not configured"),
        ("auth_error", "Authentication error"),
    ]
    name = models.CharField(max_length=128)
    provider = models.ForeignKey(IntegrationProvider, on_delete=models.PROTECT, related_name="configurations")
    environment = models.ForeignKey(IntegrationEnvironment, on_delete=models.PROTECT, related_name="configurations")
    endpoint_url = models.URLField(max_length=512, blank=True)
    model_name = models.CharField(max_length=128, blank=True)
    region = models.CharField(max_length=64, blank=True)
    extra_config = models.JSONField(default=dict)
    priority = models.PositiveSmallIntegerField(default=10)
    is_primary = models.BooleanField(default=False)
    is_enabled = models.BooleanField(default=False)
    is_quarantined = models.BooleanField(default=False)
    fallback_mode = models.CharField(max_length=16, choices=[("manual", "Manual"), ("automatic", "Automatic")], default="manual")
    timeout_seconds = models.PositiveSmallIntegerField(default=15)
    max_retries = models.PositiveSmallIntegerField(default=2)
    daily_request_limit = models.PositiveIntegerField(null=True, blank=True)
    monthly_request_limit = models.PositiveIntegerField(null=True, blank=True)
    health_status = models.CharField(max_length=24, choices=HEALTH_CHOICES, default="not_configured")
    last_error = models.TextField(blank=True)

    class Meta:
        unique_together = ("name", "environment")

    def __str__(self) -> str:
        return f"{self.name} [{self.environment.name}]"


class IntegrationSecretReference(TimeStampedUUIDModel):
    """Stores ONLY encrypted secret ciphertext + masked suffix. NEVER plaintext."""
    configuration = models.ForeignKey(
        IntegrationConfiguration, on_delete=models.CASCADE, related_name="secrets"
    )
    field_name = models.CharField(max_length=64)  # api_key, secret_key, client_secret, etc.
    encrypted_value = models.TextField()
    masked_display = models.CharField(max_length=32)
    version = models.PositiveIntegerField(default=1)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("configuration", "field_name", "version")


class IntegrationModuleMapping(TimeStampedUUIDModel):
    configuration = models.ForeignKey(
        IntegrationConfiguration, on_delete=models.PROTECT, related_name="module_mappings"
    )
    module_name = models.CharField(max_length=64, db_index=True)
    capability = models.CharField(max_length=64)
    is_critical = models.BooleanField(default=True)

    class Meta:
        unique_together = ("configuration", "module_name", "capability")


class IntegrationHealthCheck(TimeStampedUUIDModel):
    configuration = models.ForeignKey(
        IntegrationConfiguration, on_delete=models.CASCADE, related_name="health_checks"
    )
    status = models.CharField(max_length=32)
    response_time_ms = models.PositiveIntegerField(null=True, blank=True)
    error_code = models.CharField(max_length=64, blank=True)
    message = models.TextField(blank=True)


class IntegrationUsageLog(TimeStampedUUIDModel):
    configuration = models.ForeignKey(
        IntegrationConfiguration, on_delete=models.CASCADE, related_name="usage_logs"
    )
    module_name = models.CharField(max_length=64, db_index=True)
    date = models.DateField(db_index=True)
    total_requests = models.PositiveIntegerField(default=0)
    successful_requests = models.PositiveIntegerField(default=0)
    failed_requests = models.PositiveIntegerField(default=0)
    rate_limit_events = models.PositiveIntegerField(default=0)
    token_usage = models.BigIntegerField(default=0)
    avg_response_ms = models.PositiveIntegerField(default=0)
    estimated_cost_inr = models.DecimalField(max_digits=12, decimal_places=4, default=0)

    class Meta:
        unique_together = ("configuration", "module_name", "date")


class IntegrationConfigurationVersion(TimeStampedUUIDModel):
    """Immutable non-secret snapshot for safe audit & rollback."""
    configuration = models.ForeignKey(
        IntegrationConfiguration, on_delete=models.CASCADE, related_name="versions"
    )
    version_number = models.PositiveIntegerField()
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    changed_fields = models.JSONField(default=list)
    snapshot = models.JSONField(default=dict)  # NEVER contains plaintext secrets
    update_succeeded = models.BooleanField(default=True)

    class Meta:
        unique_together = ("configuration", "version_number")


class IntegrationAuditLog(TimeStampedUUIDModel):
    """Append-only audit log for Addendum A secret rotations, switches & emergency actions."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    configuration = models.ForeignKey(
        IntegrationConfiguration, null=True, blank=True, on_delete=models.SET_NULL
    )
    action = models.CharField(max_length=128, db_index=True)
    details = models.JSONField(default=dict)  # NEVER contains plaintext secrets

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("IntegrationAuditLog entries are append-only.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("IntegrationAuditLog entries are append-only.")
