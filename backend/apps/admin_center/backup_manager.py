"""Full 1-Click JSON Backup & Idempotent Restore Manager for STUDYVERSE AI Admin Control Center.

Protects PDF Library, Current Affairs, Home Banners, Important Questions, Feature Flags,
and Exam Catalog from ephemeral server restarts.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any

from apps.admin_center.catalog_seeder import seed_all_india_catalog
from apps.admin_center.models import HomeBanner
from apps.core.models import FeatureFlag
from apps.current_affairs.models import CurrentAffairsArticle
from apps.pdf_processing.models import StudyPDFResource
from apps.question_bank.models import Question, SourceType, VerificationStatus


def export_full_backup() -> dict[str, Any]:
    """Export all admin-curated content into a portable JSON snapshot."""
    pdfs = [
        {
            "title": p.title,
            "exam_slug": p.exam_slug,
            "exam_name": p.exam_name,
            "class_or_level": p.class_or_level,
            "subject_name": p.subject_name,
            "pdf_url": p.pdf_url,
            "source_authority": p.source_authority,
            "language": p.language,
            "is_official_public": p.is_official_public,
            "is_active": p.is_active,
        }
        for p in StudyPDFResource.objects.all()
    ]
    articles = [
        {
            "title": a.title,
            "summary": a.summary,
            "language": a.language,
            "primary_source_name": a.primary_source_name,
            "primary_source_url": a.primary_source_url,
            "published_date": a.published_date.isoformat(),
            "is_published": a.is_published,
        }
        for a in CurrentAffairsArticle.objects.all()
    ]
    banners = [
        {
            "title": b.title,
            "subtitle": b.subtitle,
            "image_url": b.image_url,
            "target_screen": b.target_screen,
            "sort_order": b.sort_order,
            "is_active": b.is_active,
        }
        for b in HomeBanner.objects.all()
    ]
    questions = [
        {
            "prompt_text": q.prompt_text,
            "prompt_text_hi": q.prompt_text_hi,
            "difficulty": q.difficulty,
            "question_type": q.question_type,
            "options_json": q.options_json,
            "correct_option_key": q.correct_option_key,
            "explanation": q.explanation,
            "explanation_hi": q.explanation_hi,
        }
        for q in Question.objects.filter(is_outdated=False)[:1000]
    ]
    flags = [
        {
            "key": f.key,
            "description": f.description,
            "is_enabled": f.is_enabled,
            "rollout_percentage": f.rollout_percentage,
        }
        for f in FeatureFlag.objects.all()
    ]

    return {
        "schema_version": "studyverse_backup_v1",
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "counts": {
            "pdfs": len(pdfs),
            "current_affairs": len(articles),
            "banners": len(banners),
            "important_questions": len(questions),
            "feature_flags": len(flags),
        },
        "pdfs": pdfs,
        "current_affairs": articles,
        "banners": banners,
        "important_questions": questions,
        "feature_flags": flags,
    }


def restore_full_backup(payload: dict[str, Any]) -> dict[str, int]:
    """Idempotently restore admin-curated content from a JSON backup snapshot."""
    from apps.admin_center.all_india_admin import _get_or_create_default_topic

    seed_all_india_catalog()
    restored = {"pdfs": 0, "current_affairs": 0, "banners": 0, "important_questions": 0, "feature_flags": 0}

    for p in payload.get("pdfs") or []:
        title = (p.get("title") or "").strip()[:220]
        pdf_url = (p.get("pdf_url") or "").strip()[:600]
        if not title or not pdf_url:
            continue
        _, is_new = StudyPDFResource.objects.get_or_create(
            title=title,
            class_or_level=(p.get("class_or_level") or "Class 10")[:64],
            exam_slug=(p.get("exam_slug") or "all-boards")[:64],
            defaults={
                "exam_name": (p.get("exam_name") or "All Boards")[:120],
                "subject_name": (p.get("subject_name") or "All Subjects")[:100],
                "pdf_url": pdf_url,
                "source_authority": (p.get("source_authority") or "Admin Backup")[:120],
                "language": (p.get("language") or "hi-en")[:16],
                "is_official_public": bool(p.get("is_official_public", True)),
                "is_active": bool(p.get("is_active", True)),
            },
        )
        if is_new:
            restored["pdfs"] += 1

    for a in payload.get("current_affairs") or []:
        title = (a.get("title") or "").strip()[:255]
        summary = (a.get("summary") or "").strip()
        if not title or not summary:
            continue
        try:
            pub_date = date.fromisoformat(str(a.get("published_date") or ""))
        except ValueError:
            pub_date = date.today()
        _, is_new = CurrentAffairsArticle.objects.get_or_create(
            title=title,
            defaults={
                "summary": summary,
                "language": (a.get("language") or "hi")[:16],
                "primary_source_name": (a.get("primary_source_name") or "Official Portal")[:128],
                "primary_source_url": (a.get("primary_source_url") or "https://www.india.gov.in/")[:512],
                "published_date": pub_date,
                "is_published": bool(a.get("is_published", True)),
            },
        )
        if is_new:
            restored["current_affairs"] += 1

    for b in payload.get("banners") or []:
        title = (b.get("title") or "").strip()[:160]
        img = (b.get("image_url") or "").strip()[:1000]
        if not title or not img:
            continue
        _, is_new = HomeBanner.objects.get_or_create(
            title=title,
            defaults={
                "subtitle": (b.get("subtitle") or "")[:240],
                "image_url": img,
                "target_screen": (b.get("target_screen") or "Home")[:40],
                "sort_order": int(b.get("sort_order") or 10),
                "is_active": bool(b.get("is_active", True)),
            },
        )
        if is_new:
            restored["banners"] += 1

    default_topic = _get_or_create_default_topic()
    for q in payload.get("important_questions") or []:
        prompt = (q.get("prompt_text") or "").strip()
        if not prompt:
            continue
        _, is_new = Question.objects.get_or_create(
            prompt_text=prompt,
            defaults={
                "topic": default_topic,
                "source_type": SourceType.TEACHER_VERIFIED,
                "verification_status": VerificationStatus.PUBLISHED,
                "difficulty": q.get("difficulty") if q.get("difficulty") in ("easy", "medium", "hard") else "medium",
                "question_type": (q.get("question_type") or "mcq")[:24],
                "prompt_text_hi": (q.get("prompt_text_hi") or "").strip(),
                "options_json": q.get("options_json") or [],
                "correct_option_key": (q.get("correct_option_key") or "A")[:8],
                "explanation": (q.get("explanation") or "").strip(),
                "explanation_hi": (q.get("explanation_hi") or "").strip(),
            },
        )
        if is_new:
            restored["important_questions"] += 1

    for f in payload.get("feature_flags") or []:
        key = (f.get("key") or "").strip()
        if not key:
            continue
        _, is_new = FeatureFlag.objects.update_or_create(
            key=key,
            defaults={
                "description": (f.get("description") or "").strip(),
                "is_enabled": bool(f.get("is_enabled", True)),
                "rollout_percentage": int(f.get("rollout_percentage") or 100),
            },
        )
        if is_new:
            restored["feature_flags"] += 1

    return restored
