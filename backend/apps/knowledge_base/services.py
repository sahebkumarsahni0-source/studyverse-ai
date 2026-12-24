"""Core service layer for Centralized AI Knowledge & Learning Database (RAG + Hybrid Search).

Covers:
1. Provider resolution via Addendum A (`apps.integrations`).
2. Private object storage validation (`is_private=True`).
3. Structured CRUD with immutable `KnowledgeVersion` snapshots & source history.
4. Bilingual chunking & versioned embedding indexing.
5. Hybrid search (Exact Keyword + Vector Cosine Similarity + Reciprocal Rank Fusion).
6. Backend-enforced student exam/class/subject filtering (`StudentExamProfile`).
7. Strict anti-hallucination grounding gate & wrong-answer conflict detection.
8. Zero-downtime dual-model embedding migration (start -> batch -> cutover / rollback).
9. Real-data Admin coverage, missing topics, source health & import status summary.
"""
from __future__ import annotations

import hashlib
import re
from typing import Any

from django.db import transaction
from django.db.models import Count, Q

from apps.ai_core.services import generate_text_response
from apps.content_ingestion.models import ContentSource, ImportJobLog, StudentExamProfile
from apps.exams.models import Exam, Topic
from apps.integrations.models import IntegrationConfiguration
from .embedding_adapter import compute_local_embedding, cosine_similarity, tokenize_bilingual
from .models import (
    ContentOrigin,
    EmbeddingMigrationJob,
    EmbeddingModelRegistry,
    KBVerificationStatus,
    KnowledgeChunk,
    KnowledgeEmbedding,
    KnowledgeItem,
    KnowledgeVersion,
    RetrievalAuditLog,
)


def resolve_active_provider(category_slug: str, *, environment_name: str | None = None) -> dict[str, Any]:
    """Resolves active primary provider from Addendum A Integration Manager without touching code."""
    qs = (
        IntegrationConfiguration.objects.select_related("provider", "provider__category", "environment")
        .filter(
            provider__category__slug=category_slug,
            is_enabled=True,
            is_quarantined=False,
        )
        .order_by("-is_primary", "priority", "created_at")
    )
    if environment_name:
        qs = qs.filter(environment__name=environment_name)
    cfg = qs.first()
    if not cfg:
        return {
            "configured": False,
            "provider_slug": "local-mock",
            "model_name": "mock-local-adapter",
            "integration_id": None,
            "is_simulated": True,
        }
    return {
        "configured": True,
        "provider_slug": cfg.provider.slug,
        "model_name": cfg.model_name or cfg.provider.slug,
        "integration_id": str(cfg.id),
        "is_simulated": not cfg.provider.adapter_implemented,
    }


def get_or_create_default_embedding_model() -> EmbeddingModelRegistry:
    """Returns active write/query embedding model, syncing metadata from Addendum A when available."""
    existing = EmbeddingModelRegistry.objects.filter(is_active_for_query=True).first()
    if existing:
        return existing
    provider_info = resolve_active_provider("ai_embedding")
    integration = None
    if provider_info["integration_id"]:
        integration = IntegrationConfiguration.objects.filter(pk=provider_info["integration_id"]).first()
    model, _ = EmbeddingModelRegistry.objects.get_or_create(
        provider_slug=provider_info["provider_slug"],
        model_name=provider_info["model_name"],
        model_version="v1",
        defaults={
            "integration": integration,
            "dimensions": 64,
            "is_simulated": provider_info["is_simulated"],
            "is_active_for_write": True,
            "is_active_for_query": True,
            "notes": "Auto-initialized local simulated embedding registry until live provider keys are configured.",
        },
    )
    if not model.is_active_for_write or not model.is_active_for_query:
        model.is_active_for_write = True
        model.is_active_for_query = True
        model.save(update_fields=["is_active_for_write", "is_active_for_query", "updated_at"])
    return model


def _build_item_snapshot(item: KnowledgeItem) -> dict[str, Any]:
    return {
        "item_type": item.item_type,
        "content_origin": item.content_origin,
        "verification_status": item.verification_status,
        "exam_id": str(item.exam_id) if item.exam_id else None,
        "class_or_level": item.class_or_level,
        "subject_name": item.subject_name,
        "chapter_name": item.chapter_name,
        "topic_name": item.topic_name,
        "language": item.language,
        "year": item.year,
        "title": item.title,
        "question_text": item.question_text,
        "options_json": item.options_json,
        "correct_answer": item.correct_answer,
        "explanation": item.explanation,
        "source_name": item.source_name,
        "source_url": item.source_url,
        "source_sha256": item.source_sha256,
    }


def _sha256_text(text: str) -> str:
    return hashlib.sha256((text or "").encode("utf-8")).hexdigest()


def chunk_text(text: str, *, max_words: int = 120, overlap_words: int = 20) -> list[str]:
    words = (text or "").split()
    if not words:
        return []
    if len(words) <= max_words:
        return [" ".join(words)]
    chunks: list[str] = []
    step = max(1, max_words - overlap_words)
    for start in range(0, len(words), step):
        segment = words[start : start + max_words]
        if segment:
            chunks.append(" ".join(segment))
        if start + max_words >= len(words):
            break
    return chunks


def _compose_indexable_text(item: KnowledgeItem) -> str:
    parts = [
        item.title,
        item.question_text,
    ]
    if item.options_json:
        opts = []
        for opt in item.options_json:
            if isinstance(opt, dict):
                opts.append(f"{opt.get('key', '')}: {opt.get('text', '')} {opt.get('text_hi', '')}".strip())
            else:
                opts.append(str(opt))
        parts.append(" ".join(opts))
    if item.correct_answer:
        parts.append(f"Answer: {item.correct_answer}")
    if item.explanation:
        parts.append(item.explanation)
    return "\n".join(p.strip() for p in parts if p and p.strip())


@transaction.atomic
def index_knowledge_item(item: KnowledgeItem, *, model_registry: EmbeddingModelRegistry | None = None) -> int:
    """Chunks a KnowledgeItem and writes versioned embeddings for the active write model."""
    target_model = model_registry or EmbeddingModelRegistry.objects.filter(is_active_for_write=True).first()
    if not target_model:
        target_model = get_or_create_default_embedding_model()

    full_text = _compose_indexable_text(item)
    segments = chunk_text(full_text)
    if not segments:
        item.embedding_status = "failed"
        item.save(update_fields=["embedding_status", "updated_at"])
        return 0

    kw_text = " ".join(
        p for p in [item.subject_name, item.chapter_name, item.topic_name, item.class_or_level, item.search_keywords] if p
    )

    # Remove stale chunks if content shrank
    item.chunks.filter(chunk_index__gte=len(segments)).delete()

    created_or_updated = 0
    for idx, seg in enumerate(segments):
        c_hash = _sha256_text(f"{seg}|{kw_text}")
        chunk, _ = KnowledgeChunk.objects.update_or_create(
            item=item,
            chunk_index=idx,
            defaults={
                "chunk_text": seg,
                "search_keywords": kw_text,
                "token_count": len(seg.split()),
                "content_hash": c_hash,
            },
        )
        vec, norm = compute_local_embedding(
            f"{seg} {kw_text}",
            dimensions=target_model.dimensions,
            model_salt=f"{target_model.provider_slug}:{target_model.model_name}:{target_model.model_version}",
        )
        KnowledgeEmbedding.objects.update_or_create(
            chunk=chunk,
            model_registry=target_model,
            defaults={
                "embedding_vector": vec,
                "norm_l2": norm,
                "is_simulated": True,
            },
        )
        created_or_updated += 1

    item.embedding_status = "indexed"
    item.save(update_fields=["embedding_status", "updated_at"])
    return created_or_updated


@transaction.atomic
def create_knowledge_item(*, actor=None, auto_index: bool = True, **fields) -> KnowledgeItem:
    item = KnowledgeItem(**fields)
    if not item.source_sha256:
        item.source_sha256 = _sha256_text(_compose_indexable_text(item))
    item.save()
    KnowledgeVersion.objects.create(
        item=item,
        version_number=1,
        snapshot_json=_build_item_snapshot(item),
        source_url=item.source_url,
        source_sha256=item.source_sha256,
        change_reason="Initial creation",
        changed_by=actor,
    )
    if auto_index:
        index_knowledge_item(item)
    return item


@transaction.atomic
def update_knowledge_item(
    item: KnowledgeItem,
    *,
    updates: dict[str, Any],
    change_reason: str = "Content updated",
    actor=None,
    auto_index: bool = True,
) -> KnowledgeItem:
    allowed_fields = {
        "title", "question_text", "options_json", "correct_answer", "explanation",
        "search_keywords", "content_origin", "verification_status", "exam", "board",
        "class_or_level", "subject", "subject_name", "chapter", "chapter_name",
        "topic", "topic_name", "language", "year", "shift_label", "source_name",
        "source_url", "source_page_ref", "source_sha256", "source_file", "is_active",
    }
    for k, v in updates.items():
        if k in allowed_fields:
            setattr(item, k, v)
    item.current_version += 1
    item.source_sha256 = updates.get("source_sha256") or _sha256_text(_compose_indexable_text(item))
    item.embedding_status = "pending"
    item.save()
    KnowledgeVersion.objects.create(
        item=item,
        version_number=item.current_version,
        snapshot_json=_build_item_snapshot(item),
        source_url=item.source_url,
        source_sha256=item.source_sha256,
        change_reason=change_reason,
        changed_by=actor,
    )
    if auto_index:
        index_knowledge_item(item)
    return item


def _keyword_score(query_tokens: list[str], chunk_text_val: str, keywords_val: str) -> float:
    if not query_tokens:
        return 0.0
    hay = f"{chunk_text_val} {keywords_val}".lower()
    hay_tokens = set(tokenize_bilingual(hay))
    exact_matches = sum(1 for t in query_tokens if t in hay_tokens)
    substring_matches = sum(1 for t in query_tokens if t in hay)
    return (exact_matches * 1.0 + substring_matches * 0.35) / max(1, len(query_tokens))


def hybrid_search(
    query: str,
    *,
    exam_id=None,
    class_or_level: str | None = None,
    subject_names: list[str] | None = None,
    language: str | None = None,
    include_ai_generated: bool = False,
    only_verified: bool = True,
    top_k: int = 5,
    rrf_k: int = 60,
    keyword_weight: float = 1.0,
    vector_weight: float = 1.0,
) -> dict[str, Any]:
    """Hybrid Exact Keyword + Vector Similarity search fused with Reciprocal Rank Fusion (RRF)."""
    query = (query or "").strip()
    if not query:
        return {"results": [], "embedding_model": None}

    query_model = EmbeddingModelRegistry.objects.filter(is_active_for_query=True).first()
    if not query_model:
        query_model = get_or_create_default_embedding_model()

    chunks_qs = KnowledgeChunk.objects.select_related("item", "item__exam", "item__board", "item__topic").filter(
        item__is_active=True
    )
    if exam_id:
        chunks_qs = chunks_qs.filter(item__exam_id=exam_id)
    if class_or_level:
        chunks_qs = chunks_qs.filter(item__class_or_level__iexact=class_or_level)
    if subject_names:
        sub_q = Q()
        for s in subject_names:
            sub_q |= Q(item__subject_name__iexact=s)
        chunks_qs = chunks_qs.filter(sub_q)
    if language:
        chunks_qs = chunks_qs.filter(item__language__iexact=language)
    if not include_ai_generated:
        chunks_qs = chunks_qs.exclude(item__content_origin=ContentOrigin.AI_GENERATED)
    if only_verified:
        chunks_qs = chunks_qs.filter(
            item__verification_status__in=[
                KBVerificationStatus.OFFICIAL_VERIFIED,
                KBVerificationStatus.SOURCE_VERIFIED,
            ]
        )

    chunks = list(chunks_qs)
    if not chunks:
        return {"results": [], "embedding_model": str(query_model)}

    chunk_ids = [c.id for c in chunks]
    emb_map = {
        e.chunk_id: e
        for e in KnowledgeEmbedding.objects.filter(chunk_id__in=chunk_ids, model_registry=query_model)
    }

    q_tokens = tokenize_bilingual(query)
    q_vec, _ = compute_local_embedding(
        query,
        dimensions=query_model.dimensions,
        model_salt=f"{query_model.provider_slug}:{query_model.model_name}:{query_model.model_version}",
    )

    kw_scored: list[tuple[float, KnowledgeChunk]] = []
    vec_scored: list[tuple[float, KnowledgeChunk]] = []
    for c in chunks:
        ks = _keyword_score(q_tokens, c.chunk_text, c.search_keywords)
        if ks > 0:
            kw_scored.append((ks, c))
        emb = emb_map.get(c.id)
        vs = cosine_similarity(q_vec, emb.embedding_vector) if emb else 0.0
        if vs > 0:
            vec_scored.append((vs, c))

    kw_scored.sort(key=lambda x: x[0], reverse=True)
    vec_scored.sort(key=lambda x: x[0], reverse=True)

    kw_ranks = {c.id: idx + 1 for idx, (_, c) in enumerate(kw_scored)}
    vec_ranks = {c.id: idx + 1 for idx, (_, c) in enumerate(vec_scored)}
    kw_val = {c.id: score for score, c in kw_scored}
    vec_val = {c.id: score for score, c in vec_scored}

    chunk_by_id = {c.id: c for c in chunks}
    fused: list[dict[str, Any]] = []
    for cid in set(kw_ranks) | set(vec_ranks):
        rrf = 0.0
        if cid in kw_ranks:
            rrf += keyword_weight / (rrf_k + kw_ranks[cid])
        if cid in vec_ranks:
            rrf += vector_weight / (rrf_k + vec_ranks[cid])
        c = chunk_by_id[cid]
        item = c.item
        fused.append(
            {
                "chunk_id": str(c.id),
                "item_id": str(item.id),
                "title": item.title,
                "excerpt": c.chunk_text[:400],
                "correct_answer": item.correct_answer,
                "explanation": item.explanation,
                "content_origin": item.content_origin,
                "verification_status": item.verification_status,
                "exam": item.exam.slug if item.exam else None,
                "class_or_level": item.class_or_level,
                "subject_name": item.subject_name,
                "chapter_name": item.chapter_name,
                "topic_name": item.topic_name,
                "language": item.language,
                "year": item.year,
                "source_name": item.source_name,
                "source_url": item.source_url,
                "source_page_ref": item.source_page_ref,
                "version_number": item.current_version,
                "keyword_score": round(kw_val.get(cid, 0.0), 4),
                "vector_score": round(vec_val.get(cid, 0.0), 4),
                "rrf_score": round(rrf, 6),
                "has_private_file": bool(item.source_file_id),
            }
        )

    fused.sort(key=lambda x: (x["rrf_score"], x["keyword_score"], x["vector_score"]), reverse=True)
    return {"results": fused[:top_k], "embedding_model": str(query_model)}


def retrieve_for_student(
    user,
    query: str,
    *,
    include_ai_generated: bool = False,
    top_k: int = 5,
    language: str | None = None,
) -> dict[str, Any]:
    """Strictly enforces backend active StudentExamProfile isolation (prevents cross-exam leakage)."""
    profile = StudentExamProfile.objects.select_related("exam").filter(user=user, is_active=True).first()
    if not profile:
        return {
            "ok": False,
            "error_code": "NO_ACTIVE_PROFILE",
            "message": "कृपया पहले अपनी सक्रिय Exam / Class Profile चुनें।",
            "results": [],
        }

    search_out = hybrid_search(
        query,
        exam_id=profile.exam_id,
        class_or_level=profile.class_or_level or None,
        subject_names=profile.selected_subjects or None,
        language=language,
        include_ai_generated=include_ai_generated,
        only_verified=not include_ai_generated,
        top_k=top_k,
    )
    return {
        "ok": True,
        "active_profile": {
            "label": profile.label,
            "exam_slug": profile.exam.slug,
            "class_or_level": profile.class_or_level,
            "selected_subjects": profile.selected_subjects,
        },
        "embedding_model": search_out["embedding_model"],
        "results": search_out["results"],
    }


def _normalize_ans(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def detect_answer_conflict(candidate_answer: str, knowledge_item: KnowledgeItem) -> dict[str, Any]:
    """Checks a candidate/AI-proposed answer against a verified KnowledgeItem."""
    official = _normalize_ans(knowledge_item.correct_answer)
    proposed = _normalize_ans(candidate_answer)
    if not official:
        return {"status": "missing_official_answer", "conflict_detected": False}
    if not proposed:
        return {"status": "missing_candidate_answer", "conflict_detected": True}
    is_match = official == proposed
    return {
        "status": "match" if is_match else "conflict_detected",
        "conflict_detected": not is_match,
        "official_answer": knowledge_item.correct_answer,
        "proposed_answer": candidate_answer,
        "verification_status": knowledge_item.verification_status,
        "source_name": knowledge_item.source_name,
    }


def rag_answer(
    user,
    query: str,
    *,
    language: str = "hi",
    level: str = "beginner",
    min_keyword_score: float = 0.25,
    min_vector_score: float = 0.25,
    top_k: int = 4,
) -> dict[str, Any]:
    """Grounded RAG pipeline with strict anti-hallucination guard & Addendum A provider routing."""
    retrieval = retrieve_for_student(user, query, include_ai_generated=False, top_k=top_k)
    if not retrieval["ok"]:
        return {
            "grounded": False,
            "verification_status": "no_active_profile",
            "answer": retrieval["message"],
            "citations": [],
            "is_simulated": True,
        }

    llm_provider = resolve_active_provider("ai_llm")
    hits = retrieval["results"]
    strong_hits = [
        h for h in hits if h["keyword_score"] >= min_keyword_score or h["vector_score"] >= min_vector_score
    ]
    top_score = max((max(h["keyword_score"], h["vector_score"]) for h in hits), default=0.0)

    RetrievalAuditLog.objects.create(
        query_hash=_sha256_text(query),
        exam=Exam.objects.filter(slug=retrieval["active_profile"]["exam_slug"]).first(),
        class_or_level=retrieval["active_profile"]["class_or_level"],
        hit_count=len(strong_hits),
        top_score=round(top_score, 4),
        was_grounded=bool(strong_hits),
        verification_outcome="grounded_verified" if strong_hits else "unverified_no_source",
        embedding_model_used=retrieval["embedding_model"] or "",
        llm_provider_used=f"{llm_provider['provider_slug']}:{llm_provider['model_name']}",
    )

    if not strong_hits:
        return {
            "grounded": False,
            "verification_status": "unverified_no_source",
            "answer": (
                "इस प्रश्न के लिए आपके सक्रिय Exam/Class के Verified Knowledge Base में कोई आधिकारिक स्रोत उपलब्ध नहीं है। "
                "सटीकता बनाए रखने के लिए मैं अनुमान को verified उत्तर के रूप में नहीं बता रहा हूँ।"
            ),
            "citations": [],
            "active_profile": retrieval["active_profile"],
            "is_simulated": llm_provider["is_simulated"],
            "llm_provider": llm_provider["provider_slug"],
        }

    context_blocks = [
        f"[Source {i+1} | {h['source_name'] or 'Official'} | {h['verification_status']}] {h['title']}: {h['excerpt']}"
        for i, h in enumerate(strong_hits)
    ]
    grounded_prompt = (
        "Answer strictly from the verified context below. Do not invent facts.\n\n"
        + "\n".join(context_blocks)
        + f"\n\nStudent Question: {query}"
    )
    ai_out = generate_text_response("rag_teacher", grounded_prompt, language=language, level=level)

    citations = [
        {
            "item_id": h["item_id"],
            "title": h["title"],
            "source_name": h["source_name"],
            "source_url": h["source_url"],
            "content_origin": h["content_origin"],
            "verification_status": h["verification_status"],
            "version_number": h["version_number"],
            "year": h["year"],
            "page_ref": h["source_page_ref"],
            "score": h["rrf_score"],
        }
        for h in strong_hits
    ]

    return {
        "grounded": True,
        "verification_status": strong_hits[0]["verification_status"],
        "answer": ai_out["text"],
        "citations": citations,
        "active_profile": retrieval["active_profile"],
        "is_simulated": ai_out["is_simulated"],
        "llm_provider": llm_provider["provider_slug"],
        "embedding_model": retrieval["embedding_model"],
    }


@transaction.atomic
def start_reembedding_job(target_model: EmbeddingModelRegistry, *, actor=None) -> EmbeddingMigrationJob:
    """Starts a zero-downtime dual-index migration without disturbing active query embeddings."""
    source_model = EmbeddingModelRegistry.objects.filter(is_active_for_query=True).first()
    total_chunks = KnowledgeChunk.objects.filter(item__is_active=True).count()
    job = EmbeddingMigrationJob.objects.create(
        source_model=source_model,
        target_model=target_model,
        status="running",
        total_chunks=total_chunks,
        started_by=actor,
    )
    return job


@transaction.atomic
def run_reembedding_batch(job: EmbeddingMigrationJob, *, batch_size: int = 100) -> EmbeddingMigrationJob:
    """Embeds chunks not yet indexed under `job.target_model`."""
    already_done = set(
        KnowledgeEmbedding.objects.filter(model_registry=job.target_model).values_list("chunk_id", flat=True)
    )
    pending_chunks = list(
        KnowledgeChunk.objects.filter(item__is_active=True).exclude(id__in=already_done)[:batch_size]
    )
    for chunk in pending_chunks:
        vec, norm = compute_local_embedding(
            f"{chunk.chunk_text} {chunk.search_keywords}",
            dimensions=job.target_model.dimensions,
            model_salt=f"{job.target_model.provider_slug}:{job.target_model.model_name}:{job.target_model.model_version}",
        )
        KnowledgeEmbedding.objects.update_or_create(
            chunk=chunk,
            model_registry=job.target_model,
            defaults={
                "embedding_vector": vec,
                "norm_l2": norm,
                "is_simulated": True,
            },
        )
        job.processed_chunks += 1

    remaining = (
        KnowledgeChunk.objects.filter(item__is_active=True)
        .exclude(embeddings__model_registry=job.target_model)
        .count()
    )
    job.status = "ready_for_cutover" if remaining == 0 else "running"
    job.save(update_fields=["processed_chunks", "status", "updated_at"])
    return job


@transaction.atomic
def cutover_embedding_model(job: EmbeddingMigrationJob) -> EmbeddingModelRegistry:
    """Atomically switches query & write traffic to the target model after verification."""
    if job.status != "ready_for_cutover":
        raise ValueError(f"Job must be 'ready_for_cutover' before cutover (current: {job.status}).")
    EmbeddingModelRegistry.objects.update(is_active_for_write=False, is_active_for_query=False)
    job.target_model.is_active_for_write = True
    job.target_model.is_active_for_query = True
    job.target_model.save(update_fields=["is_active_for_write", "is_active_for_query", "updated_at"])
    job.status = "completed"
    job.save(update_fields=["status", "updated_at"])
    return job.target_model


@transaction.atomic
def rollback_embedding_model(job: EmbeddingMigrationJob) -> EmbeddingModelRegistry:
    """Rolls query/write traffic safely back to `job.source_model`."""
    if not job.source_model:
        raise ValueError("No source_model recorded for rollback.")
    EmbeddingModelRegistry.objects.update(is_active_for_write=False, is_active_for_query=False)
    job.source_model.is_active_for_write = True
    job.source_model.is_active_for_query = True
    job.source_model.save(update_fields=["is_active_for_write", "is_active_for_query", "updated_at"])
    job.status = "rolled_back"
    job.save(update_fields=["status", "updated_at"])
    return job.source_model


def get_admin_knowledge_overview() -> dict[str, Any]:
    """Real live metrics for Admin Knowledge Coverage, Missing Topics, Source Health & Import Status."""
    items_qs = KnowledgeItem.objects.filter(is_active=True)
    by_origin = dict(items_qs.values_list("content_origin").annotate(c=Count("id")))
    by_status = dict(items_qs.values_list("verification_status").annotate(c=Count("id")))
    by_embedding = dict(items_qs.values_list("embedding_status").annotate(c=Count("id")))

    exam_coverage = list(
        Exam.objects.annotate(
            total_items=Count("knowledge_items", filter=Q(knowledge_items__is_active=True)),
            verified_items=Count(
                "knowledge_items",
                filter=Q(
                    knowledge_items__is_active=True,
                    knowledge_items__verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
                ),
            ),
        ).values("slug", "name", "total_items", "verified_items")
    )

    missing_topics = list(
        Topic.objects.annotate(
            verified_count=Count(
                "knowledge_items",
                filter=Q(
                    knowledge_items__is_active=True,
                    knowledge_items__verification_status__in=[
                        KBVerificationStatus.OFFICIAL_VERIFIED,
                        KBVerificationStatus.SOURCE_VERIFIED,
                    ],
                ),
            )
        )
        .filter(verified_count=0)
        .select_related("chapter__subject")
        .values("id", "name", "chapter__name", "chapter__subject__name")[:50]
    )

    sources = list(
        ContentSource.objects.values(
            "name", "source_kind", "is_enabled", "health_status", "last_checked_at", "license_status"
        )
    )
    recent_imports = list(
        ImportJobLog.objects.select_related("source")
        .order_by("-created_at")
        .values(
            "source__name", "status", "discovered_count", "extracted_count", "duplicate_count", "rejected_count"
        )[:10]
    )

    active_query_model = EmbeddingModelRegistry.objects.filter(is_active_for_query=True).first()
    active_llm = resolve_active_provider("ai_llm")
    active_emb = resolve_active_provider("ai_embedding")

    return {
        "total_knowledge_items": items_qs.count(),
        "total_chunks": KnowledgeChunk.objects.filter(item__is_active=True).count(),
        "total_embeddings": KnowledgeEmbedding.objects.count(),
        "by_origin": by_origin,
        "by_verification_status": by_status,
        "by_embedding_status": by_embedding,
        "exam_coverage": exam_coverage,
        "missing_topics_count": Topic.objects.annotate(
            vc=Count(
                "knowledge_items",
                filter=Q(
                    knowledge_items__is_active=True,
                    knowledge_items__verification_status__in=[
                        KBVerificationStatus.OFFICIAL_VERIFIED,
                        KBVerificationStatus.SOURCE_VERIFIED,
                    ],
                ),
            )
        ).filter(vc=0).count(),
        "missing_topics_sample": [
            {
                "id": str(t["id"]),
                "topic": t["name"],
                "chapter": t["chapter__name"],
                "subject": t["chapter__subject__name"],
            }
            for t in missing_topics
        ],
        "source_health": sources,
        "recent_import_jobs": recent_imports,
        "active_embedding_model": str(active_query_model) if active_query_model else None,
        "active_llm_provider": active_llm,
        "active_embedding_provider": active_emb,
    }
