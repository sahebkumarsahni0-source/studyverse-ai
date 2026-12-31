from __future__ import annotations

from collections import Counter

from django.shortcuts import get_object_or_404
from django.utils.dateparse import parse_date
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from apps.core.responses import api_response
from .models import (
    ChapterMastery,
    DiagnosticAssessment,
    DiagnosticResponse,
    IntelligenceAuditLog,
    Recommendation,
    StudentProgressHistory,
    SubjectMastery,
)
from .services import (
    complete_diagnostic_assessment,
    get_intelligence_config,
    get_or_create_profile,
    get_next_diagnostic_question,
    serialize_diagnostic_question,
    start_diagnostic_assessment,
    submit_diagnostic_answer,
)


def _serialize_profile(p) -> dict:
    return {
        "student_id": str(p.user_id),
        "journey_stage": p.journey_stage,
        "personalization_enabled": p.personalization_enabled,
        "daily_study_minutes": p.daily_study_minutes,
        "selected_state": p.selected_state,
        "selected_category": p.selected_category,
        "selected_exam": p.selected_exam,
        "class_or_board": p.class_or_board,
        "selected_subjects": p.selected_subjects_json,
        "exam_date": p.exam_date.isoformat() if hasattr(p.exam_date, "isoformat") else (str(p.exam_date) if p.exam_date else None),
        "estimated_learning_speed": p.estimated_learning_speed,
        "learning_speed_score": str(p.learning_speed_score),
        "actual_accuracy_pct": str(p.actual_accuracy_pct),
        "overall_progress_pct": str(p.overall_progress_pct),
        "strong_topics": p.strong_topics_json,
        "weak_topics": p.weak_topics_json,
        "last_learning_activity_at": p.last_learning_activity_at.isoformat() if p.last_learning_activity_at else None,
    }


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def profile_view(request):
    profile = get_or_create_profile(request.user)
    if request.method == "PATCH":
        for field in ("selected_state", "selected_category", "selected_exam", "class_or_board", "daily_study_minutes", "personalization_enabled"):
            if field in request.data:
                setattr(profile, field, request.data[field])
        if "exam_date" in request.data:
            raw_dt = request.data["exam_date"]
            profile.exam_date = parse_date(raw_dt) if isinstance(raw_dt, str) and raw_dt.strip() else (raw_dt if raw_dt else None)
        if "selected_subjects" in request.data and isinstance(request.data["selected_subjects"], list):
            profile.selected_subjects_json = request.data["selected_subjects"]
        profile.save()
        StudentProgressHistory.objects.create(
            user=request.user,
            event_type="profile_updated",
            summary=f"Profile updated (exam={profile.selected_exam}, daily_min={profile.daily_study_minutes}).",
            snapshot_json=_serialize_profile(profile),
        )
    return api_response(_serialize_profile(profile))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def diagnostic_start_view(request):
    subjects = request.data.get("subjects")
    if subjects is not None and (not isinstance(subjects, list) or any(not isinstance(x, str) or not x.strip() for x in subjects)):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "subjects must be a list of non-empty subject names."}, status=400)
    a = start_diagnostic_assessment(
        request.user,
        exam_slug=(request.data.get("exam_slug") or "").strip(),
        subjects=subjects,
    )
    question = get_next_diagnostic_question(a)
    if question is None:
        a.status = DiagnosticAssessment.STATUS_ABANDONED
        a.save(update_fields=["status", "updated_at"])
        return api_response(success=False, error={"code": "NO_PUBLISHED_DIAGNOSTIC_QUESTIONS", "message": "Selected exam has no published, current-syllabus questions for this diagnostic."}, status=404)
    cfg = get_intelligence_config()
    return api_response(
        {
            "assessment_id": str(a.id),
            "status": a.status,
            "exam_slug": a.exam_slug,
            "current_difficulty": a.current_difficulty,
            "target_subjects": a.target_subjects_json,
            "target_question_count": cfg.default_diagnostic_questions,
            "current_question": serialize_diagnostic_question(question),
        },
        status=201,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def diagnostic_answer_view(request, pk):
    assessment = get_object_or_404(DiagnosticAssessment, pk=pk, user=request.user)
    try:
        out = submit_diagnostic_answer(request.user, assessment, request.data)
    except ValueError as exc:
        code = "DUPLICATE_ATTEMPT" if str(exc) == "DUPLICATE_ATTEMPT" else "VALIDATION_ERROR"
        return api_response(success=False, error={"code": code, "message": str(exc)}, status=400)
    return api_response(out)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def diagnostic_complete_view(request, pk):
    assessment = get_object_or_404(DiagnosticAssessment, pk=pk, user=request.user)
    try:
        report = complete_diagnostic_assessment(request.user, assessment)
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response(report)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def diagnostic_result_view(request, pk):
    assessment = get_object_or_404(DiagnosticAssessment, pk=pk, user=request.user)
    return api_response(
        {
            "assessment_id": str(assessment.id),
            "status": assessment.status,
            "answered_count": assessment.responses.count(),
            "report": assessment.report_json,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def subject_mastery_view(request):
    rows = list(
        SubjectMastery.objects.filter(user=request.user)
        .order_by("subject_name")
        .values("subject_name", "attempts", "correct", "accuracy_pct", "classification")
    )
    for r in rows:
        r["accuracy_pct"] = str(r["accuracy_pct"])
    return api_response({"subjects": rows})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def chapter_mastery_view(request):
    rows = list(
        ChapterMastery.objects.filter(user=request.user)
        .order_by("subject_name", "chapter_name")
        .values("subject_name", "chapter_name", "attempts", "correct", "accuracy_pct", "avg_time_seconds", "classification")
    )
    for r in rows:
        r["accuracy_pct"] = str(r["accuracy_pct"])
        r["avg_time_seconds"] = str(r["avg_time_seconds"])
    return api_response({"chapters": rows})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def learning_speed_view(request):
    p = get_or_create_profile(request.user)
    return api_response(
        {
            "estimated_learning_speed": p.estimated_learning_speed,
            "learning_speed_score": str(p.learning_speed_score),
            "actual_accuracy_pct": str(p.actual_accuracy_pct),
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def weaknesses_view(request):
    weak_chapters = list(
        ChapterMastery.objects.filter(user=request.user, classification="weak").values(
            "subject_name", "chapter_name", "attempts", "accuracy_pct"
        )
    )
    for w in weak_chapters:
        w["accuracy_pct"] = str(w["accuracy_pct"])
    errors = Counter(
        DiagnosticResponse.objects.filter(assessment__user=request.user, is_correct=False)
        .exclude(error_category="")
        .values_list("error_category", flat=True)
    )
    return api_response({"weak_chapters": weak_chapters, "error_categories": dict(errors)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def strengths_view(request):
    strong_chapters = list(
        ChapterMastery.objects.filter(user=request.user, classification="strong").values(
            "subject_name", "chapter_name", "attempts", "accuracy_pct"
        )
    )
    for s in strong_chapters:
        s["accuracy_pct"] = str(s["accuracy_pct"])
    return api_response({"strong_chapters": strong_chapters})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recommendations_view(request):
    recs = list(
        Recommendation.objects.filter(user=request.user)
        .order_by("priority", "-created_at")
        .values("id", "target_type", "target_id", "reason_text", "feedback_status", "priority", "metadata_json")
    )
    for r in recs:
        r["id"] = str(r["id"])
    return api_response({"recommendations": recs})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def progress_history_view(request):
    rows = list(
        StudentProgressHistory.objects.filter(user=request.user)
        .order_by("-created_at")
        .values("id", "event_type", "summary", "snapshot_json", "created_at")
    )
    for r in rows:
        r["id"] = str(r["id"])
        r["created_at"] = r["created_at"].isoformat()
    return api_response({"history": rows})


@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_intelligence_rules_view(request):
    cfg = get_intelligence_config()
    if request.method == "POST":
        updates = {}
        for field in (
            "min_attempts_for_weakness",
            "weakness_accuracy_threshold",
            "strength_accuracy_threshold",
            "guessing_time_seconds",
            "default_diagnostic_questions",
        ):
            if field in request.data:
                setattr(cfg, field, request.data[field])
                updates[field] = str(request.data[field])
        cfg.save()
        IntelligenceAuditLog.objects.create(
            actor=request.user,
            action="update_intelligence_rules",
            details_json=updates,
        )
    return api_response(
        {
            "min_attempts_for_weakness": cfg.min_attempts_for_weakness,
            "weakness_accuracy_threshold": str(cfg.weakness_accuracy_threshold),
            "strength_accuracy_threshold": str(cfg.strength_accuracy_threshold),
            "guessing_time_seconds": cfg.guessing_time_seconds,
            "default_diagnostic_questions": cfg.default_diagnostic_questions,
        }
    )
