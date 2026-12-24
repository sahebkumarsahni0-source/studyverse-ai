"""Concurrency-safe Zero-Cost AI Answer Cache & Per-Provider Quota Enforcement.

Guarantees:
- Normalized query hash + language + exam_scope cache lookup (avoids repeat LLM calls).
- Expiry and manual invalidation support.
- Atomic daily/minute quota counting via transaction.atomic() + select_for_update() + F().
- Hard paid-provider lock: allow_paid_fallback=False blocks paid providers from auto-enabling.
"""
from __future__ import annotations

import hashlib
import re
from datetime import timedelta
from typing import Any

from django.db import transaction
from django.db.models import F, Q
from django.utils import timezone

from .models import AIAnswerCache, AIProviderQuota, AIProviderQuotaBucket

DEFAULT_CACHE_TTL_SECONDS = 7 * 24 * 3600  # 7 days


def normalize_query(query: str) -> str:
    collapsed = re.sub(r"\s+", " ", (query or "").strip().lower())
    return collapsed


def make_query_hash(query: str) -> str:
    return hashlib.sha256(normalize_query(query).encode("utf-8")).hexdigest()


def _normalize_scope(exam_scope: str | None) -> str:
    scope = (exam_scope or "global").strip().lower()
    return scope[:64] or "global"


def _normalize_lang(language: str | None) -> str:
    lang = (language or "hi").strip().lower()
    return lang[:16] or "hi"


def get_cached_answer(
    query: str,
    *,
    language: str = "hi",
    exam_scope: str = "global",
) -> dict[str, Any] | None:
    """Lookup active, non-expired cached answer and atomically increment hit_count."""
    norm = normalize_query(query)
    if not norm:
        return None
    q_hash = hashlib.sha256(norm.encode("utf-8")).hexdigest()
    lang = _normalize_lang(language)
    scope = _normalize_scope(exam_scope)
    now = timezone.now()

    with transaction.atomic():
        entry = (
            AIAnswerCache.objects.select_for_update()
            .filter(
                query_hash=q_hash,
                language=lang,
                exam_scope=scope,
                is_active=True,
            )
            .filter(Q(expires_at__isnull=True) | Q(expires_at__gt=now))
            .first()
        )
        if not entry:
            return None
        AIAnswerCache.objects.filter(pk=entry.pk).update(
            hit_count=F("hit_count") + 1,
            last_hit_at=now,
        )
        return {
            "cache_id": str(entry.pk),
            "cache_hit": True,
            "answer": entry.answer_text,
            "source_priority_used": "answer_cache",
            "original_source": entry.source_priority_used,
            "verification_status": entry.verification_status,
            "citations": entry.citations_json or [],
            "model_name": entry.model_name or "answer-cache",
            "provider_slug": entry.provider_slug or "local-cache",
            "is_simulated": entry.is_simulated,
            "hit_count": entry.hit_count + 1,
            "expires_at": entry.expires_at.isoformat() if entry.expires_at else None,
        }


def store_cached_answer(
    query: str,
    answer_text: str,
    *,
    language: str = "hi",
    exam_scope: str = "global",
    source_priority_used: str = "knowledge_library",
    verification_status: str = "CACHED",
    citations: list[dict[str, Any]] | None = None,
    model_name: str = "",
    provider_slug: str = "",
    is_simulated: bool = False,
    ttl_seconds: int | None = DEFAULT_CACHE_TTL_SECONDS,
) -> AIAnswerCache | None:
    """Safely upsert an answer cache entry with optional TTL expiry."""
    norm = normalize_query(query)
    if not norm or not (answer_text or "").strip():
        return None
    q_hash = hashlib.sha256(norm.encode("utf-8")).hexdigest()
    lang = _normalize_lang(language)
    scope = _normalize_scope(exam_scope)
    expires_at = timezone.now() + timedelta(seconds=ttl_seconds) if ttl_seconds and ttl_seconds > 0 else None

    obj, _ = AIAnswerCache.objects.update_or_create(
        query_hash=q_hash,
        language=lang,
        exam_scope=scope,
        defaults={
            "normalized_query": norm,
            "answer_text": answer_text,
            "source_priority_used": source_priority_used,
            "verification_status": verification_status,
            "citations_json": citations or [],
            "model_name": model_name,
            "provider_slug": provider_slug,
            "is_simulated": is_simulated,
            "is_active": True,
            "expires_at": expires_at,
        },
    )
    return obj


def invalidate_cache(
    *,
    query: str | None = None,
    language: str | None = None,
    exam_scope: str | None = None,
    invalidate_all: bool = False,
) -> int:
    """Marks matching cache entries inactive (safe audit-friendly invalidation)."""
    qs = AIAnswerCache.objects.filter(is_active=True)
    if invalidate_all:
        return qs.update(is_active=False)
    if query:
        qs = qs.filter(query_hash=make_query_hash(query))
    if language:
        qs = qs.filter(language=_normalize_lang(language))
    if exam_scope:
        qs = qs.filter(exam_scope=_normalize_scope(exam_scope))
    if not (query or language or exam_scope):
        return 0
    return qs.update(is_active=False)


def _window_keys(now) -> tuple[str, str]:
    return now.strftime("%Y-%m-%d"), now.strftime("%Y-%m-%dT%H:%M")


def check_and_consume_quota(
    provider_slug: str,
    *,
    allow_paid_fallback: bool = False,
) -> dict[str, Any]:
    """Concurrency-safe check + atomic increment of per-provider minute & daily quota.

    Hard rule: If `is_paid_provider=True` and `allow_paid_fallback=False` (default),
    the request is DENIED immediately and no bucket is incremented.
    """
    slug = (provider_slug or "local-mock").strip().lower()[:64]
    now = timezone.now()
    day_key, min_key = _window_keys(now)

    with transaction.atomic():
        quota, _ = AIProviderQuota.objects.select_for_update().get_or_create(
            provider_slug=slug,
            defaults={
                "is_enabled": True,
                "is_paid_provider": False,
                "is_free_tier_only": True,
                "allow_paid_auto_enable": False,
                "daily_request_limit": 100,
                "minute_request_limit": 10,
            },
        )
        if not quota.is_enabled:
            return {"allowed": False, "status": "PROVIDER_DISABLED", "provider_slug": slug}

        if quota.is_paid_provider and (not allow_paid_fallback or not quota.allow_paid_auto_enable):
            return {"allowed": False, "status": "PAID_PROVIDER_BLOCKED", "provider_slug": slug}

        daily_bucket, _ = AIProviderQuotaBucket.objects.select_for_update().get_or_create(
            provider_slug=slug,
            window_type=AIProviderQuotaBucket.WINDOW_DAILY,
            window_key=day_key,
            defaults={"request_count": 0},
        )
        minute_bucket, _ = AIProviderQuotaBucket.objects.select_for_update().get_or_create(
            provider_slug=slug,
            window_type=AIProviderQuotaBucket.WINDOW_MINUTE,
            window_key=min_key,
            defaults={"request_count": 0},
        )

        if minute_bucket.request_count >= quota.minute_request_limit:
            return {
                "allowed": False,
                "status": "MINUTE_QUOTA_EXHAUSTED",
                "provider_slug": slug,
                "minute_used": minute_bucket.request_count,
                "minute_limit": quota.minute_request_limit,
                "daily_used": daily_bucket.request_count,
                "daily_limit": quota.daily_request_limit,
            }

        if daily_bucket.request_count >= quota.daily_request_limit:
            return {
                "allowed": False,
                "status": "DAILY_QUOTA_EXHAUSTED",
                "provider_slug": slug,
                "minute_used": minute_bucket.request_count,
                "minute_limit": quota.minute_request_limit,
                "daily_used": daily_bucket.request_count,
                "daily_limit": quota.daily_request_limit,
            }

        AIProviderQuotaBucket.objects.filter(pk=daily_bucket.pk).update(request_count=F("request_count") + 1)
        AIProviderQuotaBucket.objects.filter(pk=minute_bucket.pk).update(request_count=F("request_count") + 1)
        return {
            "allowed": True,
            "status": "OK",
            "provider_slug": slug,
            "minute_used": minute_bucket.request_count + 1,
            "minute_limit": quota.minute_request_limit,
            "daily_used": daily_bucket.request_count + 1,
            "daily_limit": quota.daily_request_limit,
        }


def get_provider_quota_status(provider_slug: str) -> dict[str, Any]:
    slug = (provider_slug or "").strip().lower()[:64]
    day_key, min_key = _window_keys(timezone.now())
    quota = AIProviderQuota.objects.filter(provider_slug=slug).first()
    if not quota:
        return {"provider_slug": slug, "configured": False}
    daily_used = (
        AIProviderQuotaBucket.objects.filter(
            provider_slug=slug, window_type=AIProviderQuotaBucket.WINDOW_DAILY, window_key=day_key
        )
        .values_list("request_count", flat=True)
        .first()
        or 0
    )
    minute_used = (
        AIProviderQuotaBucket.objects.filter(
            provider_slug=slug, window_type=AIProviderQuotaBucket.WINDOW_MINUTE, window_key=min_key
        )
        .values_list("request_count", flat=True)
        .first()
        or 0
    )
    return {
        "provider_slug": slug,
        "configured": True,
        "is_enabled": quota.is_enabled,
        "is_paid_provider": quota.is_paid_provider,
        "is_free_tier_only": quota.is_free_tier_only,
        "allow_paid_auto_enable": quota.allow_paid_auto_enable,
        "daily_used": daily_used,
        "daily_limit": quota.daily_request_limit,
        "minute_used": minute_used,
        "minute_limit": quota.minute_request_limit,
    }
