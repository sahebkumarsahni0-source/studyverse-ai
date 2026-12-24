"""Central AI Router for STUDYVERSE AI (13 capabilities, Addendum A provider routing & fallback).

Security & Zero-Cost (₹0) rules:
- Zero hardcoded API keys; resolves primary & secondary providers from Addendum A `IntegrationConfiguration`.
- `allow_paid_fallback=False` is HARD ENFORCED by default — paid APIs NEVER auto-enable.
- Per-provider daily/minute free quota is checked atomically before any provider dispatch.
- When quota is exhausted or paid provider is blocked, returns honest DB-only/simulated fallback status.
"""
from __future__ import annotations

import time
from typing import Any

from apps.integrations.models import IntegrationConfiguration
from .cache_quota import check_and_consume_quota
from .models import AIUsageLog

SUPPORTED_AI_CAPABILITIES = (
    "ai_teacher",
    "doubt_solver",
    "important_questions",
    "answer_checker",
    "mock_test_generator",
    "explanation_generator",
    "study_planner",
    "performance_analyzer",
    "personalization",
    "content_classification",
    "question_extraction",
    "translation",
    "recommendations",
)


def get_candidate_providers(category_slug: str = "ai_llm") -> list[IntegrationConfiguration]:
    """Returns ordered enabled, non-quarantined providers (primary first, then priority)."""
    return list(
        IntegrationConfiguration.objects.select_related("provider", "provider__category", "environment")
        .filter(
            provider__category__slug=category_slug,
            is_enabled=True,
            is_quarantined=False,
        )
        .order_by("-is_primary", "priority", "created_at")
    )


def route_ai_request(
    capability: str,
    prompt: str,
    *,
    category_slug: str = "ai_llm",
    language: str = "hi",
    level: str = "beginner",
    allow_fallback: bool = True,
    allow_paid_fallback: bool = False,
    simulate_primary_failure: bool = False,
) -> dict[str, Any]:
    """Routes an AI task through primary -> secondary provider with paid lock, quota check & usage logging."""
    if capability not in SUPPORTED_AI_CAPABILITIES:
        raise ValueError(f"Unsupported AI capability: {capability}")

    candidates = get_candidate_providers(category_slug)
    fallback_chain: list[dict[str, str]] = []
    start = time.monotonic()

    if not candidates:
        reply = (
            f"[NOT CONFIGURED / SIMULATED — capability={capability}, lang={language}, level={level}] "
            f"कोई सक्रिय Live AI Provider Admin API Manager में configured नहीं है। "
            f"Prompt preview: {(prompt or '')[:120]}"
        )
        AIUsageLog.objects.create(
            module_name=capability,
            model_name="mock-local-adapter",
            prompt_tokens=len((prompt or "").split()),
            completion_tokens=len(reply.split()),
            is_simulated=True,
            provider_status="NOT_CONFIGURED",
        )
        return {
            "capability": capability,
            "provider_status": "NOT_CONFIGURED",
            "provider_slug": "local-mock",
            "model_name": "mock-local-adapter",
            "used_fallback": False,
            "fallback_chain": fallback_chain,
            "is_simulated": True,
            "db_only_mode": True,
            "latency_ms": int((time.monotonic() - start) * 1000),
            "text": reply,
        }

    for idx, cfg in enumerate(candidates):
        cat = cfg.provider.category
        if idx > 0 and (not allow_fallback or cat.is_non_idempotent or not cat.allows_auto_fallback):
            fallback_chain.append({"provider": cfg.provider.slug, "status": "fallback_blocked_policy"})
            break

        # Hard Zero-Cost Quota & Paid-Provider Lock Enforcement
        quota_res = check_and_consume_quota(
            cfg.provider.slug,
            allow_paid_fallback=allow_paid_fallback,
        )
        if not quota_res["allowed"]:
            fallback_chain.append({"provider": cfg.provider.slug, "status": quota_res["status"]})
            continue

        if idx == 0 and simulate_primary_failure:
            fallback_chain.append({"provider": cfg.provider.slug, "status": "failed_simulated_error"})
            continue

        if not cfg.provider.adapter_implemented or not cfg.secrets.filter(is_active=True).exists():
            status_label = "ADAPTER_NOT_IMPLEMENTED" if not cfg.provider.adapter_implemented else "MISSING_CREDENTIALS"
            fallback_chain.append({"provider": cfg.provider.slug, "status": status_label})
            reply = (
                f"[SIMULATED / {status_label}] provider={cfg.provider.slug}, model={cfg.model_name or 'unset'}, "
                f"capability={capability}, lang={language}."
            )
            AIUsageLog.objects.create(
                module_name=capability,
                model_name=cfg.model_name or cfg.provider.slug,
                prompt_tokens=len((prompt or "").split()),
                completion_tokens=len(reply.split()),
                is_simulated=True,
                provider_status=status_label,
            )
            return {
                "capability": capability,
                "provider_status": status_label,
                "provider_slug": cfg.provider.slug,
                "model_name": cfg.model_name or cfg.provider.slug,
                "used_fallback": idx > 0,
                "fallback_chain": fallback_chain,
                "is_simulated": True,
                "db_only_mode": False,
                "latency_ms": int((time.monotonic() - start) * 1000),
                "text": reply,
            }

        fallback_chain.append({"provider": cfg.provider.slug, "status": "ready_for_live_adapter"})
        reply = (
            f"[LIVE_ADAPTER_REQUIRED] provider={cfg.provider.slug}, model={cfg.model_name}, "
            f"capability={capability}."
        )
        AIUsageLog.objects.create(
            module_name=capability,
            model_name=cfg.model_name or cfg.provider.slug,
            prompt_tokens=len((prompt or "").split()),
            completion_tokens=len(reply.split()),
            is_simulated=True,
            provider_status="LIVE_ADAPTER_REQUIRED",
        )
        return {
            "capability": capability,
            "provider_status": "LIVE_ADAPTER_REQUIRED",
            "provider_slug": cfg.provider.slug,
            "model_name": cfg.model_name or cfg.provider.slug,
            "used_fallback": idx > 0,
            "fallback_chain": fallback_chain,
            "is_simulated": True,
            "db_only_mode": False,
            "latency_ms": int((time.monotonic() - start) * 1000),
            "text": reply,
        }

    # All free providers exhausted or blocked -> safe DB-only fallback (NEVER auto-enable paid API!)
    AIUsageLog.objects.create(
        module_name=capability,
        model_name="db-only-fallback",
        prompt_tokens=len((prompt or "").split()),
        completion_tokens=0,
        is_simulated=True,
        provider_status="DB_ONLY_FALLBACK",
    )
    return {
        "capability": capability,
        "provider_status": "DB_ONLY_FALLBACK",
        "provider_slug": None,
        "model_name": "db-only-fallback",
        "used_fallback": True,
        "fallback_chain": fallback_chain,
        "is_simulated": True,
        "db_only_mode": True,
        "latency_ms": int((time.monotonic() - start) * 1000),
        "text": "Free AI limit समाप्त हो गई है या paid provider locked है। कृपया Knowledge Library / Notes से पढ़ाई जारी रखें।",
    }
