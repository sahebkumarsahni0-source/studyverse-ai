"""Unified paginated Search API across Exams, Topics & Published Questions (strict PYQ/AI separation)."""
from __future__ import annotations

from django.db.models import Q
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from apps.exams.models import Exam, Topic
from apps.question_bank.models import Question, SourceType, VerificationStatus


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def unified_search(request):
    q = (request.GET.get("q") or "").strip()
    search_type = (request.GET.get("type") or "all").strip().lower()
    exam_slug = (request.GET.get("exam") or "").strip()
    try:
        page = max(1, int(request.GET.get("page") or 1))
        page_size = max(1, min(50, int(request.GET.get("page_size") or 20)))
    except ValueError:
        return api_response(
            success=False, error={"code": "VALIDATION_ERROR", "message": "page and page_size must be integers."}, status=400
        )

    if len(q) < 2:
        return api_response(
            {"query": q, "page": page, "page_size": page_size, "exams": [], "topics": [], "questions": []}
        )

    start = (page - 1) * page_size
    end = start + page_size
    exams_out, topics_out, questions_out = [], [], []

    if search_type in ("all", "exams"):
        eqs = Exam.objects.filter(is_active=True).filter(
            Q(name__icontains=q) | Q(name_hi__icontains=q) | Q(slug__icontains=q)
        ).order_by("name")[start:end]
        exams_out = [{"id": str(e.id), "slug": e.slug, "name": e.name, "name_hi": e.name_hi} for e in eqs]

    if search_type in ("all", "topics"):
        tqs = Topic.objects.select_related("chapter__subject__stage__version__exam").filter(
            Q(name__icontains=q) | Q(name_hi__icontains=q) | Q(chapter__name__icontains=q)
        )
        if exam_slug:
            tqs = tqs.filter(chapter__subject__stage__version__exam__slug=exam_slug)
        topics_out = [
            {
                "id": str(t.id),
                "name": t.name,
                "chapter": t.chapter.name,
                "subject": t.chapter.subject.name,
                "exam_slug": t.chapter.subject.stage.version.exam.slug,
            }
            for t in tqs.order_by("name")[start:end]
        ]

    if search_type in ("all", "questions", "pyq"):
        qqs = Question.objects.select_related("topic__chapter__subject").filter(
            verification_status=VerificationStatus.PUBLISHED,
            is_outdated=False,
        ).filter(Q(prompt_text__icontains=q) | Q(prompt_text_hi__icontains=q))
        if search_type == "pyq":
            qqs = qqs.filter(source_type=SourceType.VERIFIED_PYQ)
        if exam_slug:
            qqs = qqs.filter(topic__chapter__subject__stage__version__exam__slug=exam_slug)
        questions_out = [
            {
                "id": str(item.id),
                "prompt_text": item.prompt_text,
                "source_type": item.source_type,
                "source_type_label": item.get_source_type_display(),
                "exam_year": item.exam_year,
                "topic": item.topic.name,
                "subject": item.topic.chapter.subject.name,
            }
            for item in qqs.order_by("-created_at")[start:end]
        ]

    return api_response(
        {
            "query": q,
            "type": search_type,
            "page": page,
            "page_size": page_size,
            "exams": exams_out,
            "topics": topics_out,
            "questions": questions_out,
        }
    )
