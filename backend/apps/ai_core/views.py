from __future__ import annotations

from django.db.models import Sum
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser

from apps.core.responses import api_response
from .cache_quota import get_provider_quota_status, invalidate_cache
from .models import AIAnswerCache, AIProviderQuota, AIUsageLog


@api_view(["GET"])
@permission_classes([IsAdminUser])
def cache_stats_view(request):
    active_qs = AIAnswerCache.objects.filter(is_active=True)
    return api_response(
        {
            "total_entries": AIAnswerCache.objects.count(),
            "active_entries": active_qs.count(),
            "total_hits": active_qs.aggregate(total=Sum("hit_count"))["total"] or 0,
        }
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def cache_invalidate_view(request):
    count = invalidate_cache(
        query=request.data.get("query"),
        language=request.data.get("language"),
        exam_scope=request.data.get("exam_scope"),
        invalidate_all=bool(request.data.get("invalidate_all", False)),
    )
    return api_response({"invalidated_count": count})


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def provider_quotas_view(request):
    if request.method == "GET":
        slugs = list(AIProviderQuota.objects.order_by("provider_slug").values_list("provider_slug", flat=True))
        return api_response({"quotas": [get_provider_quota_status(s) for s in slugs]})

    slug = (request.data.get("provider_slug") or "").strip().lower()
    if not slug:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "provider_slug is required."},
            status=400,
        )
    obj, _ = AIProviderQuota.objects.update_or_create(
        provider_slug=slug,
        defaults={
            "is_enabled": bool(request.data.get("is_enabled", True)),
            "is_paid_provider": bool(request.data.get("is_paid_provider", False)),
            "is_free_tier_only": bool(request.data.get("is_free_tier_only", True)),
            # Never auto-enable paid fallback unless explicitly sent as True by Admin
            "allow_paid_auto_enable": bool(request.data.get("allow_paid_auto_enable", False)),
            "daily_request_limit": int(request.data.get("daily_request_limit", 100)),
            "minute_request_limit": int(request.data.get("minute_request_limit", 10)),
        },
    )
    return api_response(get_provider_quota_status(obj.provider_slug))


@api_view(["GET"])
@permission_classes([IsAdminUser])
def usage_summary_view(request):
    return api_response(
        {
            "total_calls": AIUsageLog.objects.count(),
            "cache_hits": AIUsageLog.objects.filter(cache_hit=True).count(),
            "simulated_calls": AIUsageLog.objects.filter(is_simulated=True).count(),
            "paid_blocked_calls": AIUsageLog.objects.filter(provider_status="PAID_PROVIDER_BLOCKED").count(),
            "db_only_fallbacks": AIUsageLog.objects.filter(provider_status="DB_ONLY_FALLBACK").count(),
        }
    )
