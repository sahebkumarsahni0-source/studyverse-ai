"""Multi-Scope All-India Leaderboard (India, State, District, Exam, Daily, Weekly, Friends)."""
from __future__ import annotations

from datetime import timedelta
from django.db.models import Avg, Count, Sum
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from apps.mock_tests.models import TestResult
from apps.personalization.models import StudentLearningProfile
from apps.rewards.models import ReferralRecord

VALID_SCOPES = {"india", "state", "district", "exam", "daily", "weekly", "friends"}


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def multi_scope_leaderboard_view(request):
    scope = (request.GET.get("scope") or "india").strip().lower()
    if scope not in VALID_SCOPES:
        scope = "india"
    district_q = (request.GET.get("district") or "").strip().lower()

    my_prof = StudentLearningProfile.objects.filter(user=request.user).first()
    qs = TestResult.objects.select_related("attempt__user")

    now = timezone.now()
    if scope == "daily":
        qs = qs.filter(created_at__gte=now - timedelta(days=1))
    elif scope == "weekly":
        qs = qs.filter(created_at__gte=now - timedelta(days=7))
    elif scope == "state" and my_prof and my_prof.selected_state:
        state_user_ids = StudentLearningProfile.objects.filter(selected_state=my_prof.selected_state).values_list("user_id", flat=True)
        qs = qs.filter(attempt__user_id__in=state_user_ids)
    elif scope == "exam" and my_prof and my_prof.selected_exam:
        exam_user_ids = StudentLearningProfile.objects.filter(selected_exam=my_prof.selected_exam).values_list("user_id", flat=True)
        qs = qs.filter(attempt__user_id__in=exam_user_ids)
    elif scope == "friends":
        ref_ids = set(
            ReferralRecord.objects.filter(referrer=request.user).values_list("referred_user_id", flat=True)
        )
        ref_ids.add(request.user.id)
        qs = qs.filter(attempt__user_id__in=ref_ids)

    grouped = (
        qs.values("attempt__user_id", "attempt__user__full_name", "attempt__user__email")
        .annotate(total_score=Sum("raw_score"), avg_score=Avg("percentage"), tests_taken=Count("id"))
        .order_by("-total_score", "-avg_score")[:50]
    )

    prof_map = {
        p.user_id: p
        for p in StudentLearningProfile.objects.filter(user_id__in=[row["attempt__user_id"] for row in grouped])
    }

    rankings = []
    for row in grouped:
        uid = row["attempt__user_id"]
        p = prof_map.get(uid)
        state_code = p.selected_state if p else ""
        exam_code = p.selected_exam if p else ""
        if scope == "district" and district_q and district_q not in (state_code or "").lower():
            continue
        rankings.append(
            {
                "rank": len(rankings) + 1,
                "name": row["attempt__user__full_name"] or (row["attempt__user__email"] or "Student").split("@")[0],
                "is_me": uid == request.user.id,
                "state": state_code or "IN",
                "exam": exam_code or "All Exams",
                "total_score": round(float(row["total_score"] or 0), 2),
                "avg_score": round(float(row["avg_score"] or 0), 2),
                "tests_taken": int(row["tests_taken"] or 0),
            }
        )

    return api_response(
        {
            "scope": scope,
            "my_state": my_prof.selected_state if my_prof else "",
            "my_exam": my_prof.selected_exam if my_prof else "",
            "total_ranked": len(rankings),
            "rankings": rankings,
        }
    )
