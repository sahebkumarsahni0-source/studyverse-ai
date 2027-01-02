"""Admin Control Center endpoints for all All-India & Student-Gap Upgrade modules.

Covers live DB oversight & management for:
1. All-India Upgrade Summary (12 Languages, Photo Doubt, Offline Vault, Achievements,
   Multi-Scope Leaderboard, Skills Hub, AI Planner, Support, Current Affairs, Community, Important Qs)
2. Current Affairs & Official Exam Updates Manager (List / Create / Toggle Publish / Delete)
3. Student Community Moderation (List all threads / Hide-Unhide / Resolve / Delete)
4. Important Questions Hub Quick Manager (List / Create Bilingual Easy-Medium-Hard Questions)
"""
from __future__ import annotations

from datetime import date
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser

from apps.accounts.models import User
from apps.community.models import DoubtThread
from apps.core.responses import api_response


def api_error(code: str, message: str, status: int = 400):
    return api_response(None, success=False, error={"code": code, "message": message}, status=status)
from apps.current_affairs.models import CurrentAffairsArticle
from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.localization.views import ALL_INDIA_LANGUAGES
from apps.mock_tests.models import TestResult
from apps.offline.models import OfflineRevisionItem
from apps.question_bank.models import Question, SourceType, VerificationStatus
from apps.study_planner.models import StudyPlan
from apps.support.models import SupportTicket


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_all_india_summary(_request):
    """Real live DB metrics across all All-India & Student-Gap upgrade modules."""
    return api_response(
        {
            "supported_languages_count": len(ALL_INDIA_LANGUAGES),
            "supported_languages": [
                {"code": code, "name": name, "native": native}
                for code, name, native, _rtl, _tier in ALL_INDIA_LANGUAGES
            ],
            "metrics": {
                "total_students": User.objects.filter(is_staff=False).count(),
                "support_tickets_total": SupportTicket.objects.count(),
                "support_tickets_open": SupportTicket.objects.exclude(status__in=["resolved", "closed"]).count(),
                "current_affairs_total": CurrentAffairsArticle.objects.count(),
                "current_affairs_published": CurrentAffairsArticle.objects.filter(is_published=True).count(),
                "community_threads_total": DoubtThread.objects.count(),
                "community_threads_hidden": DoubtThread.objects.filter(is_hidden=True).count(),
                "offline_vault_items_total": OfflineRevisionItem.objects.count(),
                "important_questions_total": Question.objects.filter(is_outdated=False).count(),
                "completed_tests_total": TestResult.objects.count(),
                "study_plans_total": StudyPlan.objects.count(),
            },
            "modules_status": [
                {"key": "photo_doubt", "name": "Photo-Click Doubt Solver", "status": "live"},
                {"key": "offline_vault", "name": "Offline Revision Vault + Dark Mode", "status": "live"},
                {"key": "support_desk", "name": "1-Tap Direct Support + Admin Helpdesk", "status": "live"},
                {"key": "languages_12", "name": "12 All-India Languages (i18n)", "status": "live"},
                {"key": "english_skills", "name": "English & Skill Development Hub", "status": "live"},
                {"key": "achievements", "name": "Student Achievement Center & Certificates", "status": "live"},
                {"key": "current_affairs", "name": "Current Affairs, Daily GK Quiz & Exam Alerts", "status": "live"},
                {"key": "community", "name": "Student Community & Study Partners", "status": "live"},
                {"key": "leaderboard_scopes", "name": "Multi-Scope All-India Leaderboard", "status": "live"},
                {"key": "planner_reschedule", "name": "AI Study Planner Auto-Reschedule", "status": "live"},
                {"key": "important_hub", "name": "AI Important Questions Hub (Bilingual)", "status": "live"},
            ],
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_current_affairs(request):
    """List or publish Current Affairs & Official Exam Update articles."""
    if request.method == "GET":
        rows = CurrentAffairsArticle.objects.order_by("-published_date", "-created_at")[:60]
        return api_response(
            {
                "articles": [
                    {
                        "id": str(a.id),
                        "title": a.title,
                        "summary": a.summary,
                        "language": a.language,
                        "primary_source_name": a.primary_source_name,
                        "primary_source_url": a.primary_source_url,
                        "published_date": a.published_date.isoformat(),
                        "is_published": a.is_published,
                    }
                    for a in rows
                ]
            }
        )

    title = (request.data.get("title") or "").strip()
    summary = (request.data.get("summary") or "").strip()
    if not title or not summary:
        return api_error("validation_error", "Title and summary are required.", status=400)

    language = (request.data.get("language") or "hi").strip()[:16]
    source_name = (request.data.get("primary_source_name") or "Official Portal").strip()[:128]
    source_url = (request.data.get("primary_source_url") or "https://www.india.gov.in/").strip()[:512]
    is_published = bool(request.data.get("is_published", True))
    pub_date_raw = (request.data.get("published_date") or "").strip()
    try:
        pub_date = date.fromisoformat(pub_date_raw) if pub_date_raw else date.today()
    except ValueError:
        pub_date = date.today()

    article = CurrentAffairsArticle.objects.create(
        title=title[:255],
        summary=summary,
        language=language,
        primary_source_name=source_name,
        primary_source_url=source_url,
        published_date=pub_date,
        is_published=is_published,
    )
    return api_response(
        {
            "article": {
                "id": str(article.id),
                "title": article.title,
                "is_published": article.is_published,
                "published_date": article.published_date.isoformat(),
            }
        },
        status=201,
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_current_affairs_action(request, pk):
    """Toggle publish or delete a Current Affairs article."""
    article = get_object_or_404(CurrentAffairsArticle, pk=pk)
    action = (request.data.get("action") or "toggle_publish").strip().lower()
    if action == "delete":
        article.delete()
        return api_response({"deleted": True, "id": str(pk)})
    article.is_published = not article.is_published
    article.save(update_fields=["is_published", "updated_at"])
    return api_response({"id": str(article.id), "is_published": article.is_published})


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_community_threads(_request):
    """List all Student Community threads (including hidden) for admin moderation."""
    rows = DoubtThread.objects.select_related("author").order_by("-created_at")[:60]
    return api_response(
        {
            "threads": [
                {
                    "id": str(t.id),
                    "title": t.title,
                    "body": t.body,
                    "author_name": t.author.full_name or t.author.email.split("@")[0],
                    "author_email": t.author.email,
                    "is_resolved": t.is_resolved,
                    "is_hidden": t.is_hidden,
                    "reply_count": t.replies.count(),
                    "created_at": t.created_at.isoformat(),
                }
                for t in rows
            ]
        }
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_community_thread_action(request, pk):
    """Hide/unhide, resolve/reopen, or delete a student community thread."""
    thread = get_object_or_404(DoubtThread, pk=pk)
    action = (request.data.get("action") or "").strip().lower()
    if action == "delete":
        thread.delete()
        return api_response({"deleted": True, "id": str(pk)})
    if action == "toggle_hide":
        thread.is_hidden = not thread.is_hidden
        thread.save(update_fields=["is_hidden", "updated_at"])
    elif action == "toggle_resolve":
        thread.is_resolved = not thread.is_resolved
        thread.save(update_fields=["is_resolved", "updated_at"])
    else:
        return api_error("validation_error", "Supported actions: toggle_hide, toggle_resolve, delete.", status=400)
    return api_response(
        {
            "id": str(thread.id),
            "is_hidden": thread.is_hidden,
            "is_resolved": thread.is_resolved,
        }
    )


def _get_or_create_default_topic() -> Topic:
    topic = Topic.objects.order_by("created_at").first()
    if topic:
        return topic
    auth, _ = BoardAuthority.objects.get_or_create(code="INDIA_GEN", defaults={"name": "All-India General Board", "jurisdiction": "India"})
    cat, _ = ExamCategory.objects.get_or_create(slug="general-india", defaults={"name": "All-India Competitive & Board"})
    exam, _ = Exam.objects.get_or_create(
        slug="all-india-general",
        defaults={"category": cat, "authority": auth, "name": "All-India General Exam"},
    )
    ver, _ = ExamConfigVersion.objects.get_or_create(exam=exam, version_number=1)
    stage, _ = ExamStage.objects.get_or_create(version=ver, name="General Stage")
    subj, _ = Subject.objects.get_or_create(stage=stage, name="General Studies & Important", defaults={"code": "GS"})
    chap, _ = Chapter.objects.get_or_create(subject=subj, name="Important Questions")
    topic, _ = Topic.objects.get_or_create(chapter=chap, name="Important Questions Hub")
    return topic


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_important_questions(request):
    """List or quick-add bilingual Important Questions for the AI Important Questions Hub."""
    if request.method == "GET":
        rows = Question.objects.select_related("topic").filter(is_outdated=False).order_by("-created_at")[:50]
        return api_response(
            {
                "questions": [
                    {
                        "id": str(q.id),
                        "prompt_text": q.prompt_text,
                        "prompt_text_hi": q.prompt_text_hi,
                        "difficulty": q.difficulty,
                        "question_type": q.question_type,
                        "correct_option_key": q.correct_option_key,
                        "verification_status": q.verification_status,
                        "topic_name": q.topic.name if q.topic_id else "",
                        "created_at": q.created_at.isoformat(),
                    }
                    for q in rows
                ]
            }
        )

    prompt_text = (request.data.get("prompt_text") or "").strip()
    if not prompt_text:
        return api_error("validation_error", "prompt_text is required.", status=400)

    difficulty = (request.data.get("difficulty") or "medium").strip().lower()
    if difficulty not in {"easy", "medium", "hard"}:
        difficulty = "medium"
    question_type = (request.data.get("question_type") or "mcq").strip().lower()[:24]
    correct_key = (request.data.get("correct_option_key") or "A").strip().upper()[:8]

    options = []
    for k in ("A", "B", "C", "D"):
        val = (request.data.get(f"option_{k.lower()}") or "").strip()
        if val:
            options.append({"key": k, "text": val})

    topic = _get_or_create_default_topic()
    q = Question.objects.create(
        topic=topic,
        source_type=SourceType.TEACHER_VERIFIED,
        verification_status=VerificationStatus.PUBLISHED,
        difficulty=difficulty,
        question_type=question_type,
        prompt_text=prompt_text,
        prompt_text_hi=(request.data.get("prompt_text_hi") or "").strip(),
        options_json=options,
        correct_option_key=correct_key,
        explanation=(request.data.get("explanation") or "").strip(),
        explanation_hi=(request.data.get("explanation_hi") or "").strip(),
    )
    return api_response(
        {
            "question": {
                "id": str(q.id),
                "prompt_text": q.prompt_text,
                "difficulty": q.difficulty,
                "verification_status": q.verification_status,
            }
        },
        status=201,
    )


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_seed_all_india_catalog(_request):
    """1-Click idempotent seeder for Classes 1-12, Boards, 21+ Exams, Subjects, Topics & 62+ Official Govt PDFs."""
    from .catalog_seeder import seed_all_india_catalog
    try:
        result = seed_all_india_catalog()
        return api_response(result)
    except Exception as exc:
        return api_response(
            success=False,
            error={"code": "SEED_ERROR", "message": f"Catalog seed error: {type(exc).__name__}: {exc}"},
            status=500,
        )


import mimetypes
import re
import uuid
from pathlib import Path
from django.conf import settings
from django.http import FileResponse, Http404
from rest_framework.decorators import parser_classes
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import AllowAny

MEDIA_UPLOAD_DIR = Path(settings.BASE_DIR) / "uploaded_media"
ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".webp"}
MAX_PDF_BYTES = 15 * 1024 * 1024
MAX_IMG_BYTES = 5 * 1024 * 1024


def _valid_magic(ext: str, head: bytes) -> bool:
    if ext == ".pdf":
        return head.startswith(b"%PDF-")
    if ext == ".png":
        return head.startswith(b"\x89PNG\r\n\x1a\n")
    if ext in {".jpg", ".jpeg"}:
        return head.startswith(b"\xff\xd8\xff")
    if ext == ".webp":
        return head.startswith(b"RIFF") and head[8:12] == b"WEBP"
    return False


@api_view(["POST"])
@permission_classes([IsAdminUser])
@parser_classes([MultiPartParser, FormParser])
def admin_upload_media(request):
    """Upload a PDF or Image directly from Admin PC and return its live HTTPS URL."""
    uploaded = request.FILES.get("file")
    if not uploaded:
        return api_error("missing_file", "Koi file select nahi ki gayi.", status=400)

    ext = Path(uploaded.name).suffix.lower()
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        return api_error("invalid_type", "Sirf PDF, PNG, JPG, JPEG, ya WEBP file allowed hai.", status=400)

    max_size = MAX_PDF_BYTES if ext == ".pdf" else MAX_IMG_BYTES
    if uploaded.size > max_size:
        return api_error("file_too_large", f"File size limit ({max_size // (1024*1024)} MB) se zyada hai.", status=400)

    head = uploaded.read(16)
    uploaded.seek(0)
    if not _valid_magic(ext, head):
        return api_error("invalid_file_content", "File content valid PDF ya Image nahi hai.", status=400)

    MEDIA_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    safe_stem = re.sub(r"[^a-zA-Z0-9_-]+", "_", Path(uploaded.name).stem)[:40] or "file"
    stored_name = f"{uuid.uuid4().hex[:12]}_{safe_stem}{ext}"
    dest = MEDIA_UPLOAD_DIR / stored_name
    with dest.open("wb") as fh:
        for chunk in uploaded.chunks():
            fh.write(chunk)

    abs_url = request.build_absolute_uri(f"/api/v1/admin-center/media/{stored_name}")
    return api_response(
        {
            "url": abs_url,
            "filename": stored_name,
            "original_name": uploaded.name,
            "size_bytes": uploaded.size,
        },
        status=201,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def serve_uploaded_media(_request, filename: str):
    """Serve admin-uploaded PDFs and Banner images safely."""
    if not filename or Path(filename).name != filename or ".." in filename:
        raise Http404("Invalid filename")
    target = MEDIA_UPLOAD_DIR / filename
    if not target.exists() or not target.is_file():
        raise Http404("File not found")
    ctype, _ = mimetypes.guess_type(str(target))
    return FileResponse(target.open("rb"), content_type=ctype or "application/octet-stream")


import os as _os
import hmac as _hmac


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_run_ai_autopilot(request):
    """Admin 1-click trigger for A-to-Z AI Exam Notice Auto-Pilot."""
    from .ai_autopilot import run_ai_exam_notice_autopilot

    auto_publish = bool(request.data.get("auto_publish", True))
    notify_students = bool(request.data.get("notify_students", True))
    result = run_ai_exam_notice_autopilot(
        auto_publish=auto_publish,
        notify_students=notify_students,
    )
    return api_response(result)


@api_view(["POST"])
@permission_classes([AllowAny])
def cron_run_ai_autopilot(request):
    """Token-secured cron endpoint for Free GitHub Actions 6-hourly AI Exam Notice Auto-Pilot."""
    expected = (_os.environ.get("AI_AUTOPILOT_CRON_TOKEN") or "").strip()
    provided = (request.headers.get("X-Autopilot-Token") or request.data.get("token") or "").strip()
    if not expected or not provided or not _hmac.compare_digest(expected, provided):
        return api_error("unauthorized", "Valid AI_AUTOPILOT_CRON_TOKEN is required.", status=403)

    from .ai_autopilot import run_ai_exam_notice_autopilot

    auto_publish = bool(request.data.get("auto_publish", True))
    notify_students = bool(request.data.get("notify_students", True))
    result = run_ai_exam_notice_autopilot(
        auto_publish=auto_publish,
        notify_students=notify_students,
    )
    return api_response(result)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_backup_export(_request):
    """Export full STUDYVERSE AI admin content backup as portable JSON."""
    from .backup_manager import export_full_backup

    return api_response(export_full_backup())


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_backup_restore(request):
    """Idempotently restore STUDYVERSE AI admin content from JSON backup."""
    from .backup_manager import restore_full_backup

    payload = request.data.get("backup") if isinstance(request.data, dict) and "backup" in request.data else request.data
    if not isinstance(payload, dict):
        return api_error("invalid_backup", "Valid JSON backup object required.", status=400)
    restored = restore_full_backup(payload)
    return api_response({"restored": restored})
