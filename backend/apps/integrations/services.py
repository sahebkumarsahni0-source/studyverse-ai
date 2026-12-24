"""Service layer for Addendum A Centralized API & Integration Manager."""
from __future__ import annotations

from django.db import transaction

from apps.security.crypto import encrypt_secret, mask_secret
from .models import (
    IntegrationAuditLog,
    IntegrationConfiguration,
    IntegrationConfigurationVersion,
    IntegrationHealthCheck,
    IntegrationSecretReference,
)


def _snapshot(config: IntegrationConfiguration) -> dict:
    return {
        "name": config.name,
        "provider": config.provider.slug,
        "environment": config.environment.name,
        "endpoint_url": config.endpoint_url,
        "model_name": config.model_name,
        "region": config.region,
        "priority": config.priority,
        "is_primary": config.is_primary,
        "is_enabled": config.is_enabled,
        "is_quarantined": config.is_quarantined,
        "fallback_mode": config.fallback_mode,
        "timeout_seconds": config.timeout_seconds,
        "max_retries": config.max_retries,
    }


@transaction.atomic
def store_encrypted_secret(
    config: IntegrationConfiguration,
    field_name: str,
    plaintext_value: str,
    actor=None,
) -> IntegrationSecretReference:
    encrypted = encrypt_secret(plaintext_value)
    masked = mask_secret(plaintext_value)
    last_ver = (
        IntegrationSecretReference.objects.filter(configuration=config, field_name=field_name)
        .order_by("-version")
        .values_list("version", flat=True)
        .first()
        or 0
    )
    IntegrationSecretReference.objects.filter(
        configuration=config, field_name=field_name, is_active=True
    ).update(is_active=False)
    ref = IntegrationSecretReference.objects.create(
        configuration=config,
        field_name=field_name,
        encrypted_value=encrypted,
        masked_display=masked,
        version=last_ver + 1,
        is_active=True,
    )
    IntegrationAuditLog.objects.create(
        actor=actor,
        configuration=config,
        action="secret_rotated",
        details={"field_name": field_name, "version": ref.version, "masked_display": masked},
    )
    return ref


def set_fallback_mode(config: IntegrationConfiguration, mode: str, actor=None) -> IntegrationConfiguration:
    if mode == "automatic" and config.provider.category.is_non_idempotent:
        raise ValueError(
            "Automatic fallback is disabled for non-idempotent financial/payment categories to prevent duplicates."
        )
    old_mode = config.fallback_mode
    config.fallback_mode = mode
    config.save(update_fields=["fallback_mode", "updated_at"])
    next_ver = (config.versions.order_by("-version_number").values_list("version_number", flat=True).first() or 0) + 1
    IntegrationConfigurationVersion.objects.create(
        configuration=config,
        version_number=next_ver,
        changed_by=actor,
        changed_fields=["fallback_mode"],
        snapshot=_snapshot(config),
    )
    IntegrationAuditLog.objects.create(
        actor=actor,
        configuration=config,
        action="fallback_mode_changed",
        details={"from": old_mode, "to": mode},
    )
    return config


def safe_delete_configuration(config: IntegrationConfiguration, actor=None) -> None:
    critical_deps = list(
        config.module_mappings.filter(is_critical=True).values_list("module_name", flat=True)
    )
    if config.is_enabled and config.is_primary and critical_deps:
        raise ValueError(
            f"Cannot delete active primary integration used by critical modules: {', '.join(critical_deps)}"
        )
    IntegrationAuditLog.objects.create(
        actor=actor,
        configuration=None,
        action="configuration_deleted",
        details={"name": config.name, "environment": config.environment.name},
    )
    config.delete()


def run_safe_connection_test(config: IntegrationConfiguration) -> IntegrationHealthCheck:
    """Honest, read-only connection probe without triggering live payments or SMS."""
    if not config.provider.adapter_implemented:
        status, code, msg = "not_configured", "ADAPTER_NOT_IMPLEMENTED", "Backend adapter is not yet implemented for this provider."
    elif not config.secrets.filter(is_active=True).exists():
        status, code, msg = "not_configured", "MISSING_CREDENTIALS", "No active credentials configured."
    else:
        status, code, msg = "not_configured", "LIVE_PROBE_NOT_ENABLED", "Credentials stored securely; live probe requires configured adapter & network."

    config.health_status = status if status in dict(config.HEALTH_CHOICES) else "not_configured"
    config.save(update_fields=["health_status", "updated_at"])
    return IntegrationHealthCheck.objects.create(
        configuration=config,
        status=status,
        response_time_ms=0,
        error_code=code,
        message=msg,
    )
