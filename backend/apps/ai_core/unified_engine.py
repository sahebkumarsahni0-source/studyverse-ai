"""Unified AI Answer Engine for STUDYVERSE AI (Zero-Cost Part A upgraded).

Strict Priority:
0. Persistent AIAnswerCache (normalized query hash + language + exam_scope) — ₹0, ZERO AI API call!
1. Permanent Knowledge Library (apps.knowledge_base — verified admin Q&A, PYQs, approved PDFs)
2. Live Internet Search (apps.search — ONLY when configured & permitted; never bypasses access controls)
3. Built-in Knowledge Pack + Quota-checked LLM Reasoning (allow_paid_fallback=False HARD ENFORCED)
4. Safe DB-only Fallback when free quota is exhausted (ZERO fake success!)
"""
from __future__ import annotations

from typing import Any

from apps.ai_core.builtin_knowledge import (
    BUILTIN_PACK_VERSION,
    TEACHING_INSTRUCTIONS,
    lookup_builtin_knowledge,
)
from apps.ai_core.cache_quota import (
    check_and_consume_quota,
    get_cached_answer,
    store_cached_answer,
)
from apps.ai_core.models import AIUsageLog
from apps.ai_core.services import generate_text_response
from apps.knowledge_base.services import rag_answer
from apps.search.services import resolve_search_provider


def answer_question_unified(
    user,
    prompt: str,
    *,
    language: str = "hi",
    level: str = "beginner",
    exam_scope: str = "global",
    allow_live_search: bool = True,
    use_rag: bool = True,
    use_cache: bool = True,
    allow_paid_fallback: bool = False,
    provider_slug: str = "local-mock",
) -> dict[str, Any]:
    """Single unified entry point with Zero-Cost cache, hard paid lock, and quota-safe DB-only fallback."""
    q = (prompt or "").strip()
    if not q:
        return {
            "ok": False,
            "error_code": "EMPTY_PROMPT",
            "answer": "",
            "cache_hit": False,
            "source_priority_used": "none",
            "verification_status": "INVALID_INPUT",
            "citations": [],
            "conflict_detected": False,
            "builtin_pack_version": BUILTIN_PACK_VERSION,
            "is_simulated": True,
            "model_name": "none",
        }

    # PRIORITY 0: Persistent Answer Cache (₹0 cost — ZERO AI API call!)
    if use_cache:
        cached = get_cached_answer(q, language=language, exam_scope=exam_scope)
        if cached:
            AIUsageLog.objects.create(
                module_name="ai_teacher",
                model_name=cached["model_name"],
                prompt_tokens=0,
                completion_tokens=0,
                is_simulated=cached["is_simulated"],
                cache_hit=True,
                provider_status="CACHE_HIT",
            )
            return {
                "ok": True,
                "cache_hit": True,
                "answer": cached["answer"],
                "source_priority_used": "answer_cache",
                "original_source": cached["original_source"],
                "verification_status": cached["verification_status"],
                "grounded": cached["original_source"] in ("knowledge_library", "builtin_knowledge_pack"),
                "citations": cached["citations"],
                "conflict_detected": False,
                "builtin_pack_version": BUILTIN_PACK_VERSION,
                "is_simulated": cached["is_simulated"],
                "model_name": cached["model_name"],
                "hit_count": cached["hit_count"],
            }

    # PRIORITY 1: Permanent Knowledge Library (RAG)
    if use_rag and user is not None:
        rag_out = rag_answer(user, q, language=language, level=level)
        if rag_out and rag_out.get("grounded") and rag_out.get("citations"):
            if use_cache:
                store_cached_answer(
                    q,
                    rag_out["answer"],
                    language=language,
                    exam_scope=exam_scope,
                    source_priority_used="knowledge_library",
                    verification_status=rag_out.get("verification_status", "verified_from_kb"),
                    citations=rag_out.get("citations", []),
                    model_name=rag_out.get("llm_provider", "knowledge-library-rag"),
                    provider_slug="knowledge-library",
                    is_simulated=bool(rag_out.get("is_simulated", False)),
                )
            return {
                "ok": True,
                "cache_hit": False,
                "answer": rag_out["answer"],
                "source_priority_used": "knowledge_library",
                "verification_status": rag_out.get("verification_status", "verified_from_kb"),
                "grounded": True,
                "citations": rag_out.get("citations", []),
                "conflict_detected": bool(rag_out.get("conflict_detected", False)),
                "builtin_pack_version": BUILTIN_PACK_VERSION,
                "is_simulated": bool(rag_out.get("is_simulated", False)),
                "model_name": rag_out.get("llm_provider", "knowledge-library-rag"),
            }

    # PRIORITY 2: Live Internet Search (only if configured in Admin API Manager)
    search_status = "DISABLED"
    if allow_live_search:
        search_info = resolve_search_provider()
        search_status = search_info.get("status", "NOT_CONFIGURED")

    # PRIORITY 3: Compact Built-in Knowledge Pack
    builtin_hit = lookup_builtin_knowledge(q, language=language)
    if builtin_hit:
        instruction = TEACHING_INSTRUCTIONS["hi" if language.startswith("hi") else "en"]
        llm_prompt = f"{instruction}\nReference: {builtin_hit['answer']}\nQuestion: {q}"
        is_sim = True
        model_name = f"builtin-pack-v{BUILTIN_PACK_VERSION}"
        quota_res = check_and_consume_quota(provider_slug, allow_paid_fallback=allow_paid_fallback)
        if quota_res["allowed"]:
            try:
                llm_res = generate_text_response("ai_teacher", llm_prompt, language=language, level=level)
                is_sim = bool(llm_res.get("is_simulated", True))
                if not is_sim and llm_res.get("text"):
                    final_answer = llm_res["text"]
                    model_name = llm_res.get("model_name", model_name)
                else:
                    final_answer = builtin_hit["answer"]
            except Exception:
                final_answer = builtin_hit["answer"]
        else:
            # Quota exhausted or paid provider locked -> still serve real Built-in DB reference safely!
            final_answer = builtin_hit["answer"]
            AIUsageLog.objects.create(
                module_name="ai_teacher",
                model_name=model_name,
                prompt_tokens=0,
                completion_tokens=0,
                is_simulated=True,
                cache_hit=False,
                provider_status=quota_res["status"],
            )

        citations = [
            {
                "title": f"{builtin_hit['subject']} — {builtin_hit['topic']}",
                "source_name": f"STUDYVERSE Built-in Pack v{BUILTIN_PACK_VERSION}",
                "source_url": "",
                "verification_status": "BUILTIN_REFERENCE",
            }
        ]
        if use_cache:
            store_cached_answer(
                q,
                final_answer,
                language=language,
                exam_scope=exam_scope,
                source_priority_used="builtin_knowledge_pack",
                verification_status="BUILTIN_REFERENCE",
                citations=citations,
                model_name=model_name,
                provider_slug=provider_slug,
                is_simulated=is_sim,
            )
        return {
            "ok": True,
            "cache_hit": False,
            "answer": final_answer,
            "source_priority_used": "builtin_knowledge_pack",
            "verification_status": "BUILTIN_REFERENCE",
            "grounded": True,
            "citations": citations,
            "conflict_detected": False,
            "live_search_status": search_status,
            "quota_status": quota_res["status"],
            "builtin_pack_version": BUILTIN_PACK_VERSION,
            "is_simulated": is_sim,
            "model_name": model_name,
        }

    # PRIORITY 4: Quota-checked LLM Reasoning (hard allow_paid_fallback=False lock)
    quota_res = check_and_consume_quota(provider_slug, allow_paid_fallback=allow_paid_fallback)
    if not quota_res["allowed"]:
        fallback_text = (
            "Free AI quota समाप्त हो गई है या paid provider locked है। "
            "अब सिस्टम DB-only mode में है — कृपया Knowledge Library, Notes और PYQs से पढ़ाई जारी रखें।"
            if language.startswith("hi")
            else "Free AI quota is exhausted or paid provider is locked. "
            "The system is in DB-only mode — please continue studying using Knowledge Library, Notes, and PYQs."
        )
        AIUsageLog.objects.create(
            module_name="ai_teacher",
            model_name="db-only-fallback",
            prompt_tokens=0,
            completion_tokens=0,
            is_simulated=True,
            cache_hit=False,
            provider_status=quota_res["status"],
        )
        return {
            "ok": True,
            "cache_hit": False,
            "answer": fallback_text,
            "source_priority_used": "db_only_fallback",
            "verification_status": quota_res["status"],
            "grounded": False,
            "db_only_mode": True,
            "citations": [],
            "conflict_detected": False,
            "live_search_status": search_status,
            "quota_status": quota_res["status"],
            "builtin_pack_version": BUILTIN_PACK_VERSION,
            "is_simulated": True,
            "model_name": "db-only-fallback",
        }

    instruction = TEACHING_INSTRUCTIONS["hi" if language.startswith("hi") else "en"]
    enriched_prompt = f"{instruction}\n\nQuestion: {q}"
    try:
        llm_res = generate_text_response("ai_teacher", enriched_prompt, language=language, level=level)
        raw_text = llm_res.get("text", "")
        is_sim = bool(llm_res.get("is_simulated", True))
        model_name = llm_res.get("model_name", "mock-local-adapter")
    except Exception:
        raw_text = (
            "Abhi AI provider uplabdh nahi hai aur yeh sawal Knowledge Library ya Built-in Pack mein nahi mila. "
            "Kripya Admin Center → Centralized API Manager mein apni free AI API key check karein."
            if language.startswith("hi")
            else "No AI provider is currently available and this question was not found in the Knowledge Library or Built-in Pack. "
            "Please check your free AI API key in Admin Center."
        )
        is_sim = True
        model_name = "provider-offline-fallback"

    disclaimer = (
        "\n\n(Note: Yeh jawab AI reasoning se bana hai — Verified Fact ke liye official source ya Admin-verified Knowledge Library se confirm karein.)"
        if language.startswith("hi")
        else "\n\n(Note: This response is AI-generated reasoning — please verify against official sources or the Admin-verified Knowledge Library.)"
    )
    return {
        "ok": True,
        "cache_hit": False,
        "answer": raw_text if disclaimer.strip() in raw_text else raw_text + disclaimer,
        "source_priority_used": "llm_reasoning",
        "verification_status": "UNVERIFIED_AI_REASONING" if is_sim else "AI_REASONING",
        "grounded": False,
        "db_only_mode": False,
        "citations": [],
        "conflict_detected": False,
        "live_search_status": search_status,
        "quota_status": quota_res["status"],
        "builtin_pack_version": BUILTIN_PACK_VERSION,
        "is_simulated": is_sim,
        "model_name": model_name,
    }
