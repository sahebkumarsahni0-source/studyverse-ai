from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from apps.exams.models import Exam, Topic
from .models import (
    ContentSource,
    ContentStatus,
    DiscoveredDocument,
    ExtractedQuestionCandidate,
    StudentExamProfile,
)
from .services import filter_candidates_for_student, promote_to_question_bank


@api_view(["GET"])
@permission_classes([require_permission("content_ingestion.manage")])
def admin_list_sources(_request):
    items = list(
        ContentSource.objects.values(
            "id", "name", "base_url", "source_kind", "respect_robots_txt",
            "license_status", "is_enabled", "health_status", "last_checked_at", "last_error"
        )
    )
    return api_response({"sources": items})


@api_view(["POST"])
@permission_classes([require_permission("content_ingestion.manage")])
def admin_toggle_source(_request, pk):
    src = get_object_or_404(ContentSource, pk=pk)
    src.is_enabled = not src.is_enabled
    src.save(update_fields=["is_enabled", "updated_at"])
    return api_response({"id": str(src.id), "name": src.name, "is_enabled": src.is_enabled})


@api_view(["GET"])
@permission_classes([require_permission("content_ingestion.manage")])
def admin_list_documents(request):
    qs = DiscoveredDocument.objects.select_related("source", "exam")
    st = request.GET.get("status")
    if st:
        qs = qs.filter(status=st)
    data = [
        {
            "id": str(d.id),
            "url": d.url,
            "content_type": d.content_type,
            "status": d.status,
            "needs_reverification": d.needs_reverification,
            "error_message": d.error_message,
        }
        for d in qs[:100]
    ]
    return api_response({"documents": data})


@api_view(["GET"])
@permission_classes([require_permission("content_ingestion.manage")])
def admin_stats(_request):
    exams_without_content = list(
        Exam.objects.exclude(
            question_candidates__status__in=[ContentStatus.VERIFIED, ContentStatus.PUBLISHED]
        ).values_list("slug", flat=True)
    )
    return api_response(
        {
            "official_sources": ContentSource.objects.count(),
            "enabled_sources": ContentSource.objects.filter(is_enabled=True).count(),
            "documents_discovered": DiscoveredDocument.objects.count(),
            "questions_extracted": ExtractedQuestionCandidate.objects.count(),
            "questions_verified": ExtractedQuestionCandidate.objects.filter(
                status__in=[ContentStatus.VERIFIED, ContentStatus.PUBLISHED]
            ).count(),
            "questions_rejected": ExtractedQuestionCandidate.objects.filter(status=ContentStatus.REJECTED).count(),
            "duplicates_detected": ExtractedQuestionCandidate.objects.filter(is_duplicate=True).count(),
            "exams_without_verified_content": exams_without_content,
        }
    )


@api_view(["POST"])
@permission_classes([require_permission("content_ingestion.review")])
def admin_review_candidate(request, pk):
    cand = get_object_or_404(ExtractedQuestionCandidate, pk=pk)
    action = request.data.get("action")
    if action == "reject":
        cand.status = ContentStatus.REJECTED
        cand.reviewed_by = request.user
        cand.save(update_fields=["status", "reviewed_by", "updated_at"])
        return api_response({"id": str(cand.id), "status": cand.status})
    if action == "promote":
        topic = get_object_or_404(Topic, pk=request.data.get("topic_id"))
        mark_pyq = bool(request.data.get("mark_as_verified_pyq", False))
        try:
            q = promote_to_question_bank(
                cand, reviewer_user=request.user, topic=topic, mark_as_verified_pyq=mark_pyq
            )
        except ValueError as exc:
            return api_response(success=False, error={"code": "PROMOTION_BLOCKED", "message": str(exc)}, status=400)
        return api_response({"candidate_id": str(cand.id), "question_id": str(q.id), "source_type": q.source_type})
    return api_response(success=False, error={"code": "INVALID_ACTION", "message": "Use 'reject' or 'promote'."}, status=400)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def student_profiles_view(request):
    if request.method == "POST":
        exam = get_object_or_404(Exam, pk=request.data.get("exam_id"))
        profile = StudentExamProfile.objects.create(
            user=request.user,
            exam=exam,
            label=request.data.get("label") or exam.name,
            class_or_level=request.data.get("class_or_level", ""),
            selected_subjects=request.data.get("selected_subjects") or [],
            is_active=bool(request.data.get("is_active", True)),
        )
        return api_response({"id": str(profile.id), "label": profile.label, "is_active": profile.is_active}, status=201)
    items = list(
        StudentExamProfile.objects.filter(user=request.user).values(
            "id", "exam_id", "label", "class_or_level", "selected_subjects", "is_active"
        )
    )
    return api_response({"profiles": items})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def activate_student_profile(request, pk):
    profile = get_object_or_404(StudentExamProfile, pk=pk, user=request.user)
    profile.is_active = True
    profile.save()
    return api_response({"id": str(profile.id), "is_active": True})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_filtered_content(request):
    qs = filter_candidates_for_student(request.user)
    data = [
        {
            "id": str(c.id),
            "question_text": c.question_text,
            "options": c.options_json,
            "subject_name": c.subject_name,
            "language": c.language,
            "source_type": c.source_type,
        }
        for c in qs[:50]
    ]
    return api_response({"questions": data})
