"""Analytics API views (existing mastery/reports preserved + Part F dashboard, recommendations, reports & admin health)."""
from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from apps.ai_core.models import AIAnswerCache, AIProviderQuota
from apps.core.responses import api_response
from apps.exam_intelligence.models import SyllabusNotification
from apps.exams.models import Exam
from apps.question_bank.models import Question, VerificationStatus
from .models import PerformanceReport, TopicMasterySnapshot
from .services import (
    build_student_dashboard,
    generate_deduplicated_recommendations,
    generate_periodic_report,
)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_mastery(request):
    qs = TopicMasterySnapshot.objects.select_related("topic").filter(user=request.user).order_by("-updated_at")
    data = [
        {
            "id": str(m.id),
            "topic_id": str(m.topic_id),
            "topic_name": m.topic.name,
            "attempts_count": m.attempts_count,
            "accuracy_pct": str(m.accuracy_pct) if m.accuracy_pct is not None else None,
            "classification": m.classification,
        }
        for m in qs[:100]
    ]
    return api_response({"mastery": data})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_reports(request):
    qs = PerformanceReport.objects.select_related("exam").filter(user=request.user).order_by("-created_at")
    report_type = request.GET.get("report_type")
    if report_type:
        qs = qs.filter(report_type=report_type)
    data = [
        {
            "id": str(r.id),
            "exam": r.exam.slug if r.exam else None,
            "report_type": r.report_type,
            "summary": r.summary_json,
            "is_estimate": r.is_estimate,
            "created_at": r.created_at.isoformat(),
        }
        for r in qs[:50]
    ]
    return api_response({"reports": data})


# ── PART F: UNIFIED STUDENT DASHBOARD, RECOMMENDATIONS & REPORTS ─────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_dashboard(request):
    return api_response({"dashboard": build_student_dashboard(request.user)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_recommendations(request):
    return api_response({"recommendations": generate_deduplicated_recommendations(request.user)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_weekly_report(request):
    report = generate_periodic_report(request.user, "weekly")
    return api_response(
        {"id": str(report.id), "report_type": report.report_type, "summary": report.summary_json},
        status=201,
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_monthly_report(request):
    report = generate_periodic_report(request.user, "monthly")
    return api_response(
        {"id": str(report.id), "report_type": report.report_type, "summary": report.summary_json},
        status=201,
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_system_health(_request):
    """Unified Admin Control Center health snapshot across Parts A–F (ZERO secrets exposed!)."""
    return api_response(
        {
            "ai_core": {
                "cached_answers": AIAnswerCache.objects.count(),
                "provider_quotas": AIProviderQuota.objects.count(),
                "paid_auto_enable_locked": not AIProviderQuota.objects.filter(
                    is_paid_provider=True, allow_paid_auto_enable=True
                ).exists(),
            },
            "exam_intelligence": {
                "active_exams": Exam.objects.filter(is_active=True).count(),
                "published_questions": Question.objects.filter(
                    verification_status=VerificationStatus.PUBLISHED, is_outdated=False
                ).count(),
                "outdated_questions": Question.objects.filter(is_outdated=True).count(),
                "active_syllabus_notifications": SyllabusNotification.objects.filter(is_active=True).count(),
            },
            "reports_generated": PerformanceReport.objects.count(),
        }
    )
