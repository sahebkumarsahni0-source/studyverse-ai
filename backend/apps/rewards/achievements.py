"""Student Achievement Center API (Certificates, Daily Streak, Study Badges, Personal Best, Monthly Milestones)."""
from __future__ import annotations

import hashlib
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from apps.mock_tests.models import MonthlyLiveAttempt, TestResult


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_achievements_view(request):
    user = request.user
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    results = list(
        TestResult.objects.filter(attempt__user=user)
        .select_related("attempt__version__template")
        .order_by("-created_at")[:100]
    )
    monthly_results = [r for r in results if r.created_at >= month_start]
    live_attempts = list(
        MonthlyLiveAttempt.objects.filter(user=user).select_related("live_test").order_by("-submitted_at")[:20]
    )

    total_tests = len(results) + len(live_attempts)
    pct_scores = [float(r.percentage or 0) for r in results] + [float(getattr(a, "score", 0) or 0) for a in live_attempts]
    best_score = round(max(pct_scores), 2) if pct_scores else 0.0

    active_dates = sorted({r.created_at.date() for r in results}, reverse=True)
    streak_days = 0
    expected = now.date()
    for d in active_dates:
        if d == expected or (streak_days == 0 and (expected - d).days == 1):
            streak_days += 1
            expected = d.fromordinal(d.toordinal() - 1)
        else:
            break

    badges = [
        {
            "id": "first_step",
            "title": "First Mock Completed",
            "description": "Apna pehla Mock Test complete karein",
            "unlocked": total_tests >= 1,
            "progress": f"{min(total_tests, 1)}/1",
        },
        {
            "id": "streak_7",
            "title": "7-Day Study Streak",
            "description": "Lagataar 7 din roz practice karein",
            "unlocked": streak_days >= 7,
            "progress": f"{min(streak_days, 7)}/7 days",
        },
        {
            "id": "test_warrior",
            "title": "Mock Test Warrior",
            "description": "10 Mock Tests complete karein",
            "unlocked": total_tests >= 10,
            "progress": f"{min(total_tests, 10)}/10",
        },
        {
            "id": "topper_score",
            "title": "80%+ Accuracy Star",
            "description": "Kisi test me 80%+ score haasil karein",
            "unlocked": best_score >= 80,
            "progress": f"{best_score}%/80%",
        },
    ]

    certificates = []
    for r in results[:10]:
        cert_code = "SV-CERT-" + hashlib.sha256(f"{user.id}:{r.id}".encode()).hexdigest()[:8].upper()
        tpl_title = getattr(getattr(r.attempt.version, "template", None), "title", "Mock Test")
        certificates.append(
            {
                "certificate_id": cert_code,
                "student_name": user.full_name or user.email,
                "title": f"Exam Completion Certificate ({tpl_title})",
                "score": round(float(r.percentage or 0), 2),
                "issued_on": r.created_at.date().isoformat(),
            }
        )

    milestones = [
        {"title": "Complete 5 Mock Tests", "done": total_tests >= 5, "current": total_tests, "target": 5},
        {"title": "Monthly Practice Target (10 Tests)", "done": len(monthly_results) >= 10, "current": len(monthly_results), "target": 10},
        {"title": "Join a Monthly Live Mega Prize Test", "done": len(live_attempts) >= 1, "current": len(live_attempts), "target": 1},
    ]

    return api_response(
        {
            "daily_streak_days": streak_days,
            "personal_best_score": best_score,
            "total_exams_completed": total_tests,
            "monthly_tests_completed": len(monthly_results),
            "badges": badges,
            "certificates": certificates,
            "milestones": milestones,
        }
    )
