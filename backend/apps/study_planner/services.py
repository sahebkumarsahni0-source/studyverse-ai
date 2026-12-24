"""Part C Adaptive Daily Study Planner & SM-2 Spaced-Repetition Revision Engine."""
from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal
from typing import Any

from django.db import transaction
from django.utils import timezone

from apps.personalization.models import ChapterMastery, Recommendation, SubjectMastery
from apps.personalization.services import get_or_create_profile
from .models import PlannerConfig, RevisionSchedule, StudyPlan, StudyPlannerHistory, StudyTask

DEFAULT_INTERVALS = [1, 3, 7, 15, 30]


def get_planner_config() -> PlannerConfig:
    cfg, created = PlannerConfig.objects.get_or_create(
        key="default",
        defaults={"revision_intervals_json": DEFAULT_INTERVALS},
    )
    if not cfg.revision_intervals_json:
        cfg.revision_intervals_json = DEFAULT_INTERVALS
        cfg.save(update_fields=["revision_intervals_json", "updated_at"])
    return cfg


def compute_exam_countdown_strategy(exam_date: date | None, today: date | None = None) -> tuple[str, int | None]:
    """Never assumes countdown when exam_date is absent."""
    if not exam_date:
        return "general", None
    ref = today or timezone.localdate()
    days_left = (exam_date - ref).days
    if days_left <= 14:
        return "final_revision", max(0, days_left)
    if days_left <= 60:
        return "practice", days_left
    return "foundation", days_left


def _intervals_list(cfg: PlannerConfig) -> list[int]:
    vals = [int(x) for x in (cfg.revision_intervals_json or DEFAULT_INTERVALS) if int(x) > 0]
    return vals or DEFAULT_INTERVALS


def schedule_or_get_revision(
    user,
    *,
    entity_type: str,
    entity_id: str,
    subject_name: str,
    chapter_name: str = "",
    topic_name: str = "",
    exam_slug: str = "",
    base_date: date | None = None,
) -> tuple[RevisionSchedule, bool]:
    """Idempotent revision scheduling guarded by DB unique_together (user, entity_type, entity_id)."""
    cfg = get_planner_config()
    intervals = _intervals_list(cfg)
    today = base_date or timezone.localdate()
    obj, created = RevisionSchedule.objects.get_or_create(
        user=user,
        entity_type=(entity_type or "topic").strip().lower(),
        entity_id=str(entity_id).strip(),
        defaults={
            "subject_name": subject_name,
            "chapter_name": chapter_name,
            "topic_name": topic_name or chapter_name or subject_name,
            "exam_slug": exam_slug,
            "first_learned_date": today,
            "interval_days": intervals[0],
            "next_review_date": today + timedelta(days=intervals[0]),
            "status": "scheduled",
        },
    )
    if created:
        StudyPlannerHistory.objects.create(
            user=user,
            event_type="revision_scheduled",
            summary=f"Scheduled first revision for {obj.topic_name} in {obj.interval_days} day(s).",
            details_json={"revision_id": str(obj.id), "interval_days": obj.interval_days},
        )
    return obj, created


def complete_revision(
    user,
    revision: RevisionSchedule,
    quality: str,
    *,
    review_date: date | None = None,
) -> dict[str, Any]:
    """SM-2-inspired interval update. Single wrong answer reduces interval but NEVER declares permanent weakness."""
    if revision.user_id != user.id:
        raise PermissionError("Forbidden")

    cfg = get_planner_config()
    intervals = _intervals_list(cfg)
    today = review_date or timezone.localdate()
    q = (quality or "good").strip().lower()
    if q not in ("easy", "good", "hard", "wrong"):
        raise ValueError("quality must be one of: easy, good, hard, wrong")

    old_interval = revision.interval_days
    ease = float(revision.ease_factor)

    with transaction.atomic():
        if q == "wrong":
            revision.interval_days = intervals[0]
            revision.consecutive_failures += 1
            ease = max(1.30, ease - 0.20)
            retention = max(0.0, float(revision.retention_estimate) - 20.0)
            # Only flag needs_relearn after repeated failures (>=2), never from 1 wrong answer
            revision.status = "needs_relearn" if revision.consecutive_failures >= 2 else "scheduled"
            event_type = "revision_failed"
            if revision.consecutive_failures >= 2:
                Recommendation.objects.create(
                    user=user,
                    target_type="chapter_practice",
                    target_id=(revision.chapter_name or revision.subject_name)[:64],
                    reason_text=f"Repeated revision misses in {revision.topic_name} — re-learn basics first.",
                    priority=1,
                    metadata_json={"source": "spaced_repetition", "failures": revision.consecutive_failures},
                )
        else:
            revision.consecutive_failures = 0
            # Advance along configured interval ladder [1, 3, 7, 15, 30]
            next_ladder = next((d for d in intervals if d > old_interval), None)
            if q == "easy":
                revision.interval_days = next_ladder if next_ladder else int(round(old_interval * 1.6))
                ease = min(3.00, ease + 0.15)
                retention = min(100.0, float(revision.retention_estimate) + 25.0)
            elif q == "good":
                revision.interval_days = next_ladder if next_ladder else int(round(old_interval * 1.35))
                retention = min(100.0, float(revision.retention_estimate) + 15.0)
            else:  # hard
                revision.interval_days = max(intervals[0], int(round(old_interval * 1.2)))
                ease = max(1.30, ease - 0.05)
                retention = min(100.0, float(revision.retention_estimate) + 8.0)
            revision.status = "scheduled"
            event_type = "revision_completed"

        revision.revision_count += 1
        revision.last_revision_date = today
        revision.next_review_date = today + timedelta(days=revision.interval_days)
        revision.ease_factor = Decimal(str(round(ease, 2)))
        revision.retention_estimate = Decimal(str(round(retention, 2)))
        revision.previous_performance = q
        revision.save()

        StudyPlannerHistory.objects.create(
            user=user,
            event_type=event_type,
            summary=f"Revision ({q}) for {revision.topic_name}: interval {old_interval}d -> {revision.interval_days}d.",
            details_json={
                "revision_id": str(revision.id),
                "quality": q,
                "old_interval": old_interval,
                "new_interval": revision.interval_days,
                "next_review_date": revision.next_review_date.isoformat(),
                "consecutive_failures": revision.consecutive_failures,
            },
        )

    return {
        "revision_id": str(revision.id),
        "quality": q,
        "old_interval_days": old_interval,
        "new_interval_days": revision.interval_days,
        "next_review_date": revision.next_review_date.isoformat(),
        "revision_count": revision.revision_count,
        "retention_estimate": str(revision.retention_estimate),
        "consecutive_failures": revision.consecutive_failures,
        "status": revision.status,
    }


def generate_daily_study_plan(
    user,
    *,
    target_date: date | None = None,
    available_minutes: int | None = None,
    force_regenerate: bool = False,
) -> tuple[StudyPlan, bool]:
    """Transaction-safe adaptive daily plan combining due revisions, weak subjects & balanced syllabus progress."""
    cfg = get_planner_config()
    profile = get_or_create_profile(user)
    plan_day = target_date or timezone.localdate()

    with transaction.atomic():
        existing = StudyPlan.objects.select_for_update().filter(user=user, plan_date=plan_day, is_active=True).first()
        if existing and not force_regenerate:
            return existing, False
        if existing and force_regenerate:
            existing.is_active = False
            existing.save(update_fields=["is_active", "updated_at"])

        total_budget = int(available_minutes or profile.daily_study_minutes or cfg.default_daily_minutes)
        total_budget = max(15, total_budget)
        strategy, days_left = compute_exam_countdown_strategy(profile.exam_date, plan_day)

        plan = StudyPlan.objects.create(
            user=user,
            title=f"Daily Plan — {plan_day.isoformat()}",
            plan_date=plan_day,
            strategy_phase=strategy,
            is_active=True,
            generation_reason=(
                f"Adaptive plan ({strategy}"
                + (f", {days_left} days to exam" if days_left is not None else "")
                + f", budget={total_budget}m)."
            ),
        )

        minutes_used = 0
        task_count = 0

        # 1. Schedule due revisions first (capped at max_revision_load_pct so syllabus keeps moving!)
        rev_cap_min = max(10, int(total_budget * (cfg.max_revision_load_pct / 100.0)))
        due_revs = list(
            RevisionSchedule.objects.filter(user=user, next_review_date__lte=plan_day)
            .exclude(status="completed")
            .order_by("next_review_date", "consecutive_failures")[:3]
        )
        for rev in due_revs:
            if task_count >= cfg.max_daily_tasks or minutes_used + 15 > total_budget or (minutes_used + 15 > rev_cap_min and task_count > 0):
                break
            dur = min(20, max(10, total_budget - minutes_used))
            StudyTask.objects.create(
                plan=plan,
                title=f"Revision: {rev.topic_name or rev.subject_name}",
                scheduled_date=plan_day,
                subject_name=rev.subject_name,
                chapter_name=rev.chapter_name,
                topic_name=rev.topic_name,
                task_type="revision",
                estimated_minutes=dur,
                priority=1,
                difficulty=rev.difficulty,
                learning_objective=f"Recall and reinforce {rev.topic_name or rev.subject_name}.",
                recommended_question_count=5,
                reason_text=f"Due spaced revision (interval {rev.interval_days}d).",
                related_revision=rev,
            )
            minutes_used += dur
            task_count += 1

        # 2. Gather subjects & weight weak subjects higher WITHOUT starving strong/other subjects
        subjects = list(profile.selected_subjects_json or [])
        weak_subjs = set(
            SubjectMastery.objects.filter(user=user, classification="weak").values_list("subject_name", flat=True)
        )
        weak_chaps = {
            c.subject_name: c.chapter_name
            for c in ChapterMastery.objects.filter(user=user, classification="weak")
        }
        if not subjects:
            subjects = sorted(weak_subjs) or ["General Studies", "Mathematics"]

        remaining = total_budget - minutes_used
        slots_left = max(1, min(cfg.max_daily_tasks - task_count, len(subjects)))
        weights = [float(cfg.weakness_extra_weight) if s in weak_subjs else 1.0 for s in subjects[:slots_left]]
        w_sum = sum(weights) or 1.0

        for s, w in zip(subjects[:slots_left], weights):
            if task_count >= cfg.max_daily_tasks or remaining <= 0:
                break
            raw_dur = int(round(remaining * (w / w_sum)))
            dur = max(10, min(raw_dur, total_budget - minutes_used))
            if dur <= 0:
                continue
            is_weak = s in weak_subjs
            if strategy == "final_revision":
                t_type = "mock_test" if not is_weak else "weak_topic_practice"
            elif strategy == "practice":
                t_type = "weak_topic_practice" if is_weak else "important_questions"
            else:
                t_type = "weak_topic_practice" if is_weak else "new_learning"

            chap = weak_chaps.get(s, "")
            StudyTask.objects.create(
                plan=plan,
                title=f"{s}" + (f" — {chap}" if chap else "") + (" (Weak Focus)" if is_weak else ""),
                scheduled_date=plan_day,
                subject_name=s,
                chapter_name=chap,
                task_type=t_type,
                estimated_minutes=dur,
                priority=1 if is_weak else 3,
                difficulty="easy" if is_weak else "medium",
                learning_objective=f"Balanced {strategy} study block for {s}.",
                recommended_question_count=10 if is_weak else 5,
                reason_text=f"{'Extra time allocated for weak subject' if is_weak else 'Balanced syllabus coverage'} ({strategy}).",
            )
            minutes_used += dur
            task_count += 1

        plan.total_allocated_minutes = minutes_used
        plan.save(update_fields=["total_allocated_minutes", "updated_at"])

        StudyPlannerHistory.objects.create(
            user=user,
            event_type="plan_regenerated" if force_regenerate else "plan_created",
            summary=f"Generated {strategy} plan for {plan_day.isoformat()} ({task_count} tasks, {minutes_used} min).",
            details_json={"plan_id": str(plan.id), "strategy": strategy, "minutes": minutes_used, "task_count": task_count},
        )
        return plan, True


def transition_task_status(user, task: StudyTask, new_status: str, new_date: date | None = None) -> StudyTask:
    if task.plan.user_id != user.id:
        raise PermissionError("Forbidden")
    task.status = new_status
    if new_status == "completed":
        task.is_completed = True
    elif new_status in ("pending", "started", "skipped", "rescheduled"):
        task.is_completed = False
    if new_status == "rescheduled" and new_date:
        task.scheduled_date = new_date
    task.save()
    StudyPlannerHistory.objects.create(
        user=user,
        event_type=f"task_{new_status}",
        summary=f"Task '{task.title}' marked {new_status}.",
        details_json={"task_id": str(task.id), "scheduled_date": task.scheduled_date.isoformat()},
    )
    return task
