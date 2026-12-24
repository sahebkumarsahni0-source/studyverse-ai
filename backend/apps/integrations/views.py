from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from apps.security.crypto import SecretEncryptionError
from .models import (
    IntegrationAuditLog,
    IntegrationConfiguration,
    IntegrationEnvironment,
    IntegrationProvider,
)
from .services import (
    run_safe_connection_test,
    safe_delete_configuration,
    set_fallback_mode,
    store_encrypted_secret,
)


def _serialize_config(c: IntegrationConfiguration) -> dict:
    # NEVER expose encrypted_value or plaintext secret! Masked suffix only.
    masked_secrets = {
        s.field_name: s.masked_display for s in c.secrets.filter(is_active=True)
    }
    return {
        "id": str(c.id),
        "name": c.name,
        "category": c.provider.category.slug,
        "provider": c.provider.slug,
        "adapter_implemented": c.provider.adapter_implemented,
        "environment": c.environment.name,
        "endpoint_url": c.endpoint_url,
        "model_name": c.model_name,
        "region": c.region,
        "priority": c.priority,
        "is_primary": c.is_primary,
        "is_enabled": c.is_enabled,
        "is_quarantined": c.is_quarantined,
        "fallback_mode": c.fallback_mode,
        "health_status": c.health_status,
        "masked_secrets": masked_secrets,
        "dependent_modules": list(c.module_mappings.values("module_name", "capability", "is_critical")),
    }


@api_view(["GET"])
@permission_classes([require_permission("integrations.view")])
def list_providers_view(_request):
    providers = [
        {
            "slug": p.slug,
            "name": p.name,
            "category": p.category.slug,
            "adapter_implemented": p.adapter_implemented,
            "config_schema": p.config_schema,
        }
        for p in IntegrationProvider.objects.select_related("category").order_by("category__slug", "name")
    ]
    return api_response({"providers": providers})


@api_view(["GET", "POST"])
@permission_classes([require_permission("integrations.view")])
def list_integrations(request):
    if request.method == "POST":
        if not request.user.has_permission_code("integrations.replace_secrets"):
            return api_response(
                success=False,
                error={"code": "FORBIDDEN", "message": "Permission 'integrations.replace_secrets' required."},
                status=403,
            )
        name = (request.data.get("name") or "").strip()
        provider_slug = (request.data.get("provider") or "").strip()
        env_name = (request.data.get("environment") or "production").strip()
        if not name or not provider_slug:
            return api_response(
                success=False,
                error={"code": "VALIDATION_ERROR", "message": "name and provider are required."},
                status=400,
            )
        provider = get_object_or_404(IntegrationProvider, slug=provider_slug)
        env, _ = IntegrationEnvironment.objects.get_or_create(name=env_name)
        config, _ = IntegrationConfiguration.objects.update_or_create(
            name=name,
            environment=env,
            defaults={
                "provider": provider,
                "endpoint_url": (request.data.get("endpoint_url") or "").strip(),
                "model_name": (request.data.get("model_name") or "").strip(),
                "region": (request.data.get("region") or "").strip(),
                "priority": int(request.data.get("priority", 10)),
                "is_primary": bool(request.data.get("is_primary", False)),
                "is_enabled": bool(request.data.get("is_enabled", True)),
                "is_quarantined": False,
            },
        )
        api_key = (request.data.get("api_key") or "").strip()
        if api_key:
            try:
                store_encrypted_secret(config, "api_key", api_key, actor=request.user)
            except SecretEncryptionError as exc:
                return api_response(
                    success=False,
                    error={"code": "ENCRYPTION_ERROR", "message": str(exc)},
                    status=500,
                )
        IntegrationAuditLog.objects.create(
            actor=request.user,
            configuration=config,
            action="configuration_saved",
            details={"provider": provider.slug, "environment": env.name, "has_key": bool(api_key)},
        )
        return api_response(_serialize_config(config), status=201)

    qs = IntegrationConfiguration.objects.select_related(
        "provider", "provider__category", "environment"
    ).prefetch_related("secrets", "module_mappings")
    return api_response({"integrations": [_serialize_config(c) for c in qs]})


@api_view(["POST"])
@permission_classes([require_permission("integrations.toggle_enabled")])
def toggle_enabled_view(request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    config.is_enabled = not config.is_enabled
    if config.is_enabled:
        config.is_quarantined = False
    config.save(update_fields=["is_enabled", "is_quarantined", "updated_at"])
    IntegrationAuditLog.objects.create(
        actor=request.user,
        configuration=config,
        action="toggle_enabled",
        details={"is_enabled": config.is_enabled},
    )
    return api_response(_serialize_config(config))


@api_view(["POST"])
@permission_classes([require_permission("integrations.replace_secrets")])
def rotate_secret_view(request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    field_name = (request.data.get("field_name") or "").strip()
    value = request.data.get("value") or ""
    if not field_name or not value:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "field_name and value are required."},
            status=400,
        )
    try:
        ref = store_encrypted_secret(config, field_name, value, actor=request.user)
    except SecretEncryptionError as exc:
        return api_response(
            success=False,
            error={"code": "ENCRYPTION_ERROR", "message": str(exc)},
            status=500,
        )
    return api_response({"field_name": ref.field_name, "version": ref.version, "masked_display": ref.masked_display})


@api_view(["POST"])
@permission_classes([require_permission("integrations.test_connection")])
def test_connection_view(_request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    hc = run_safe_connection_test(config)
    return api_response(
        {"status": hc.status, "error_code": hc.error_code, "message": hc.message, "response_time_ms": hc.response_time_ms}
    )


@api_view(["POST"])
@permission_classes([require_permission("integrations.change_primary")])
def update_fallback_view(request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    mode = request.data.get("fallback_mode")
    if mode not in ("manual", "automatic"):
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "fallback_mode must be 'manual' or 'automatic'."},
            status=400,
        )
    try:
        set_fallback_mode(config, mode, actor=request.user)
    except ValueError as exc:
        return api_response(success=False, error={"code": "FALLBACK_BLOCKED", "message": str(exc)}, status=400)
    return api_response(_serialize_config(config))


@api_view(["POST"])
@permission_classes([require_permission("integrations.toggle_enabled")])
def emergency_disable_view(request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    config.is_enabled = False
    config.is_quarantined = True
    config.health_status = "disabled"
    config.save(update_fields=["is_enabled", "is_quarantined", "health_status", "updated_at"])
    IntegrationAuditLog.objects.create(
        actor=request.user, configuration=config, action="emergency_disable", details={"reason": request.data.get("reason", "")}
    )
    return api_response(_serialize_config(config))


@api_view(["DELETE"])
@permission_classes([require_permission("integrations.delete_archive")])
def delete_integration_view(request, pk):
    config = get_object_or_404(IntegrationConfiguration, pk=pk)
    try:
        safe_delete_configuration(config, actor=request.user)
    except ValueError as exc:
        return api_response(success=False, error={"code": "DELETE_BLOCKED", "message": str(exc)}, status=409)
    return api_response({"deleted": True})
