"""AI Important Questions Hub: Exam-wise Important Questions, PYQs, Easy/Medium/Hard & Objective/Subjective with Explanations."""
from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from apps.personalization.services import get_or_create_profile
from .models import Question


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def important_questions_hub_view(request):
    difficulty = (request.GET.get("difficulty") or "").strip().lower()
    qtype = (request.GET.get("qtype") or "").strip().lower()
    source_filter = (request.GET.get("source") or "").strip().lower()
    exam_slug = (request.GET.get("exam") or "").strip().lower()

    if not exam_slug:
        try:
            prof = get_or_create_profile(request.user)
            exam_slug = (prof.selected_exam or "").strip().lower()
        except Exception:
            exam_slug = ""

    qs = Question.objects.select_related("topic__chapter__subject").filter(is_outdated=False).order_by("-created_at")
    if difficulty in ("easy", "medium", "hard"):
        qs = qs.filter(difficulty=difficulty)
    if qtype == "objective":
        qs = qs.filter(question_type__in=("mcq", "objective", "single_choice"))
    elif qtype == "subjective":
        qs = qs.filter(question_type__in=("subjective", "descriptive", "short_answer", "long_answer"))
    if source_filter == "pyq":
        qs = qs.filter(source_type__icontains="pyq")

    items = []
    for q in qs[:40]:
        subject_name = ""
        try:
            subject_name = q.topic.chapter.subject.name
        except Exception:
            subject_name = "General"
        items.append(
            {
                "id": str(q.id),
                "prompt_text": q.prompt_text,
                "prompt_text_hi": q.prompt_text_hi or q.prompt_text,
                "question_type": q.question_type,
                "difficulty": q.difficulty,
                "source_type": q.source_type,
                "exam_year": q.exam_year,
                "subject": subject_name,
                "options": q.options_json or [],
                "correct_answer": q.correct_option_key or "",
                "explanation": q.explanation or "Step-by-step explanation available via AI Teacher.",
                "explanation_hi": q.explanation_hi or q.explanation or "",
            }
        )

    return api_response(
        {
            "exam": exam_slug or "all",
            "difficulty": difficulty or "all",
            "qtype": qtype or "all",
            "count": len(items),
            "questions": items,
        }
    )
