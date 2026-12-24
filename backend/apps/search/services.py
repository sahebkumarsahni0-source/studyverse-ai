"""Provider-independent Live Internet Search Adapter & Hybrid Knowledge Orchestrator.

Rules:
- Searches permanent Knowledge Database FIRST.
- Calls live search adapter ONLY when configured in Addendum A (`internet_search`) and permitted.
- NEVER auto-marks internet search results as OFFICIAL_VERIFIED; routes unverified hits to review.
- Respects robots.txt / terms / licensing; zero login/CAPTCHA/anti-bot bypass.
"""
from __future__ import annotations

from typing import Any

from apps.integrations.models import IntegrationConfiguration
from apps.knowledge_base.services import retrieve_for_student

TRUSTED_OFFICIAL_DOMAINS = (
    "ncert.nic.in",
    "cbse.gov.in",
    "cbseacademic.nic.in",
    "biharboardonline.bihar.gov.in",
    "bpsc.bih.nic.in",
    "ssc.gov.in",
    "rrbapply.gov.in",
    "nta.ac.in",
    "upsc.gov.in",
    "pib.gov.in",
    "gov.in",
    "nic.in",
)


def resolve_search_provider() -> dict[str, Any]:
    cfg = (
        IntegrationConfiguration.objects.select_related("provider", "provider__category")
        .filter(
            provider__category__slug="internet_search",
            is_enabled=True,
            is_quarantined=False,
        )
        .order_by("-is_primary", "priority")
        .first()
    )
    if not cfg:
        return {"configured": False, "status": "NOT_CONFIGURED", "provider_slug": None}
    if not cfg.provider.adapter_implemented or not cfg.secrets.filter(is_active=True).exists():
        return {
            "configured": False,
            "status": "ADAPTER_NOT_IMPLEMENTED" if not cfg.provider.adapter_implemented else "MISSING_CREDENTIALS",
            "provider_slug": cfg.provider.slug,
        }
    return {"configured": True, "status": "READY", "provider_slug": cfg.provider.slug}


def assess_source_reliability(url: str) -> dict[str, Any]:
    low = (url or "").lower()
    is_official = any(dom in low for dom in TRUSTED_OFFICIAL_DOMAINS)
    return {
        "url": url,
        "reliability_tier": "official_candidate" if is_official else "external_unverified",
        "auto_verified": False,  # Internet content is NEVER auto-verified without review pipeline!
        "requires_review": True,
    }


def hybrid_knowledge_lookup(user, query: str, *, allow_live_search: bool = True, top_k: int = 5) -> dict[str, Any]:
    """Step 1: Permanent Knowledge DB -> Step 2 (if needed): Live Search Adapter (honest status)."""
    kb_res = retrieve_for_student(user, query, include_ai_generated=False, top_k=top_k)
    if not kb_res["ok"]:
        return {
            "source_used": "none",
            "knowledge_db_hits": [],
            "live_search_status": "SKIPPED_NO_ACTIVE_PROFILE",
            "live_results": [],
            "error_code": kb_res["error_code"],
            "message": kb_res["message"],
        }

    if kb_res["results"]:
        return {
            "source_used": "permanent_knowledge_db",
            "active_profile": kb_res["active_profile"],
            "knowledge_db_hits": kb_res["results"],
            "live_search_status": "NOT_NEEDED",
            "live_results": [],
        }

    if not allow_live_search:
        return {
            "source_used": "none",
            "active_profile": kb_res["active_profile"],
            "knowledge_db_hits": [],
            "live_search_status": "DISABLED_BY_REQUEST",
            "live_results": [],
        }

    provider_info = resolve_search_provider()
    return {
        "source_used": "none",
        "active_profile": kb_res["active_profile"],
        "knowledge_db_hits": [],
        "live_search_status": provider_info["status"],
        "live_search_provider": provider_info["provider_slug"],
        "live_results": [],
        "review_required": True,
        "note": (
            "Live Internet Search API Admin Panel में configured नहीं है; "
            "इसलिए कोई fake web result नहीं दिखाया गया है।"
            if not provider_info["configured"]
            else "Live search adapter ready; execute via configured provider in production."
        ),
    }
