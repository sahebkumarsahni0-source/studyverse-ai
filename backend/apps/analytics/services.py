"""Part F Unified Student Performance Dashboard, Readiness Intelligence, Recommendations & Weekly/Monthly Reports."""
from __future__ import annotations

from collections import Counter
from datetime import timedelta
from typing import Any

from django.utils import timezone

from apps.ai_teacher.models import TeachingAttempt
from apps.mock_tests.models import TestResult
from apps.personalization.models import ChapterMastery, Recommendation, SubjectMastery
from apps.personalization.services import get_or_create_profile
from apps.study_planner.models import RevisionSchedule, StudyTask
from apps.study_planner.services import compute_exam_countdown_strategy
from .models import PerformanceReport


def build_student_dashboard(user) -> dict[str, Any]:
    """Aggregate real-only data across Part B, C, D & E. NEVER fabricates readiness when data is insufficient."""
    today = timezone.localdate()
    profile = get_or_create_profile(user)

    # Part B: Subject & Chapter mastery
    subj_qs = list(SubjectMastery.objects.filter(user=user))
    chap_qs = list(ChapterMastery.objects.filter(user=user))
    strong_topics = [c.chapter_name for c in chap_qs if c.classification == "strong"]
    weak_topics = [c.chapter_name for c in chap_qs if c.classification == "weak"]

    # Part C: Planner & Revision
    all_tasks = StudyTask.objects.filter(plan__user=user, plan__is_active=True)
    today_tasks = all_tasks.filter(scheduled_date=today)
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(is_completed=True).count()
    due_revisions = RevisionSchedule.objects.filter(user=user, next_review_date__lte=today).exclude(status="completed").count()
    completed_revisions = RevisionSchedule.objects.filter(user=user, revision_count__gt=0).count()

    # Part E: Teaching attempts & root cause intelligence
    attempts = list(TeachingAttempt.objects.filter(session__owner=user).order_by("-created_at")[:200])
    total_attempts = len(attempts)
    correct_attempts = sum(1 for a in attempts if a.is_correct)
    study_seconds = sum(a.time_taken_seconds for a in attempts)
    root_cause_counts = Counter(a.root_cause for a in attempts if not a.is_correct and a.root_cause != "none")
    repeated_mistakes = [
        {"root_cause": rc, "count": cnt} for rc, cnt in root_cause_counts.most_common(5) if cnt >= 2
    ]

    # Mock Test results & trend
    mock_results = list(
        TestResult.objects.filter(attempt__user=user).select_related("attempt__version__template").order_by("-created_at")[:10]
    )
    mock_scores = [
        {
            "test_title": r.attempt.version.template.title,
            "test_mode": r.attempt.version.template.test_mode,
            "raw_score": str(r.raw_score),
            "max_score": str(r.max_score),
            "percentage": str(r.percentage),
            "date": r.created_at.date().isoformat(),
        }
        for r in mock_results
    ]
    improvement_delta = None
    if len(mock_results) >= 2:
        improvement_delta = round(float(mock_results[0].percentage) - float(mock_results[1].percentage), 2)

    # Honest exam readiness calculation (NEVER misleading on low data!)
    data_points = total_attempts + len(mock_results)
    accuracy_pct = round((correct_attempts / total_attempts) * 100, 2) if total_attempts else None
    task_rate = (completed_tasks / total_tasks) * 100 if total_tasks else 0.0

    if data_points < 5:
        readiness_score = None
        readiness_confidence = "insufficient_data"
        readiness_method = "Requires at least 5 combined teaching/mock-test data points before computing readiness."
    else:
        acc_part = accuracy_pct if accuracy_pct is not None else 0.0
        mock_part = float(mock_results[0].percentage) if mock_results else acc_part
        readiness_score = round(0.45 * acc_part + 0.35 * mock_part + 0.20 * task_rate, 2)
        readiness_confidence = "high" if data_points >= 25 else "medium"
        readiness_method = "0.45 * learning_accuracy + 0.35 * latest_mock_pct + 0.20 * task_completion_pct"

    # Exam countdown strictly only when real exam_date exists
    strategy, days_left = compute_exam_countdown_strategy(profile.exam_date, today)

    return {
        "overall_preparation": {
            "readiness_score": readiness_score,
            "readiness_confidence": readiness_confidence,
            "calculation_method": readiness_method,
            "learning_accuracy_pct": accuracy_pct,
            "total_attempts": total_attempts,
            "study_time_minutes": round(study_seconds / 60.0, 1),
            "strategy_phase": strategy,
            "exam_date": profile.exam_date.isoformat() if profile.exam_date else None,
            "days_to_exam": days_left,
        },
        "subjects": [
            {
                "subject_name": s.subject_name,
                "accuracy_pct": str(s.accuracy_pct),
                "classification": s.classification,
            }
            for s in subj_qs
        ],
        "strong_topics": strong_topics,
        "weak_topics": weak_topics,
        "planner": {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "today_tasks_count": today_tasks.count(),
            "completion_rate_pct": round(task_rate, 1),
            "pending_revisions": due_revisions,
            "completed_revisions": completed_revisions,
        },
        "mock_tests": {
            "count": len(mock_results),
            "recent": mock_scores,
            "improvement_delta_pct": improvement_delta,
        },
        "performance_intelligence": {
            "repeated_mistakes": repeated_mistakes,
            "root_cause_breakdown": dict(root_cause_counts),
        },
    }


def generate_deduplicated_recommendations(user) -> list[dict[str, Any]]:
    """Generate actionable, deduplicated student recommendations with reason & priority."""
    dash = build_student_dashboard(user)
    created_or_existing = []

    def _upsert(target_type: str, target_id: str, reason: str, priority: int):
        existing = Recommendation.objects.filter(
            user=user, target_type=target_type, target_id=target_id[:64]
        ).exclude(feedback_status="dismissed").first()
        if not existing:
            existing = Recommendation.objects.create(
                user=user,
                target_type=target_type,
                target_id=target_id[:64],
                reason_text=reason,
                priority=priority,
                metadata_json={"source": "part_f_engine"},
            )
        created_or_existing.append(
            {
                "id": str(existing.id),
                "target_type": existing.target_type,
                "target_id": existing.target_id,
                "reason": existing.reason_text,
                "priority": existing.priority,
            }
        )

    if dash["planner"]["pending_revisions"] > 0:
        _upsert(
            "revision",
            "due-revisions",
            f"You have {dash['planner']['pending_revisions']} due spaced revision(s) ready to reinforce memory.",
            1,
        )
    for topic in dash["weak_topics"][:3]:
        _upsert("weak_topic_practice", topic, f"Low mastery detected in '{topic}' — practice step-by-step basics.", 1)
    for rm in dash["performance_intelligence"]["repeated_mistakes"][:2]:
        _upsert(
            "mistake_fix",
            rm["root_cause"],
            f"Repeated mistake pattern: '{rm['root_cause']}' occurred {rm['count']} time(s).",
            2,
        )
    if dash["mock_tests"]["count"] == 0:
        _upsert("mock_test", "first-mini-test", "Take a Daily Mini Test to establish your mock test baseline.", 2)

    return created_or_existing


def generate_periodic_report(user, report_type: str = "weekly") -> PerformanceReport:
    """Create & persist an honest weekly or monthly PerformanceReport strictly from real DB records."""
    days = 7 if report_type == "weekly" else 30
    since = timezone.now() - timedelta(days=days)
    dash = build_student_dashboard(user)
    period_attempts = TeachingAttempt.objects.filter(session__owner=user, created_at__gte=since)
    p_total = period_attempts.count()
    p_correct = period_attempts.filter(is_correct=True).count()
    p_minutes = round(sum(period_attempts.values_list("time_taken_seconds", flat=True)) / 60.0, 1)

    summary = {
        "period": report_type,
        "window_days": days,
        "study_time_minutes": p_minutes,
        "questions_attempted": p_total,
        "questions_correct": p_correct,
        "accuracy_pct": round((p_correct / p_total) * 100, 1) if p_total else None,
        "completed_tasks": dash["planner"]["completed_tasks"],
        "pending_tasks": dash["planner"]["total_tasks"] - dash["planner"]["completed_tasks"],
        "pending_revisions": dash["planner"]["pending_revisions"],
        "weak_topics": dash["weak_topics"],
        "mock_tests_count": dash["mock_tests"]["count"],
        "improvement_delta_pct": dash["mock_tests"]["improvement_delta_pct"],
        "next_priorities": (
            [f"Revise due items ({dash['planner']['pending_revisions']})"] if dash["planner"]["pending_revisions"] else []
        )
        + [f"Strengthen {t}" for t in dash["weak_topics"][:3]],
    }
    return PerformanceReport.objects.create(
        user=user,
        report_type=report_type,
        summary_json=summary,
        is_estimate=False,
    )
