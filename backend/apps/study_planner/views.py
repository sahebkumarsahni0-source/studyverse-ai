"""Study Planner & Spaced-Repetition Revision Engine API views (Part C upgraded, backward-compatible)."""
from __future__ import annotations

from datetime import date, timedelta

from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from apps.core.responses import api_response
from .models import PlannerAuditLog, RevisionSchedule, StudyPlan, StudyPlannerHistory, StudyTask
from .services import (
    complete_revision,
    generate_daily_study_plan,
    get_planner_config,
    schedule_or_get_revision,
    transition_task_status,
)


def _serialize_task(t: StudyTask) -> dict:
    return {
        "id": str(t.id),
        "plan_id": str(t.plan_id),
        "title": t.title,
        "scheduled_date": t.scheduled_date.isoformat(),
        "is_rest_day": t.is_rest_day,
        "is_completed": t.is_completed,
        "subject_name": t.subject_name,
        "chapter_name": t.chapter_name,
        "topic_name": t.topic_name,
        "task_type": t.task_type,
        "estimated_minutes": t.estimated_minutes,
        "priority": t.priority,
        "difficulty": t.difficulty,
        "learning_objective": t.learning_objective,
        "status": t.status,
        "recommended_question_count": t.recommended_question_count,
        "reason_text": t.reason_text,
        "related_revision_id": str(t.related_revision_id) if t.related_revision_id else None,
    }


def _serialize_plan(p: StudyPlan) -> dict:
    tasks = list(p.tasks.order_by("priority", "scheduled_date", "created_at"))
    return {
        "id": str(p.id),
        "title": p.title,
        "is_active": p.is_active,
        "plan_date": p.plan_date.isoformat() if p.plan_date else None,
        "strategy_phase": p.strategy_phase,
        "total_allocated_minutes": p.total_allocated_minutes,
        "generation_reason": p.generation_reason,
        "tasks": [_serialize_task(t) for t in tasks],
    }


def _serialize_revision(r: RevisionSchedule) -> dict:
    return {
        "id": str(r.id),
        "entity_type": r.entity_type,
        "entity_id": r.entity_id,
        "exam_slug": r.exam_slug,
        "subject_name": r.subject_name,
        "chapter_name": r.chapter_name,
        "topic_name": r.topic_name,
        "first_learned_date": r.first_learned_date.isoformat() if r.first_learned_date else None,
        "last_revision_date": r.last_revision_date.isoformat() if r.last_revision_date else None,
        "next_review_date": r.next_review_date.isoformat(),
        "interval_days": r.interval_days,
        "revision_count": r.revision_count,
        "ease_factor": str(r.ease_factor),
        "retention_estimate": str(r.retention_estimate),
        "difficulty": r.difficulty,
        "previous_performance": r.previous_performance,
        "consecutive_failures": r.consecutive_failures,
        "status": r.status,
    }


def _parse_date(raw: str | None) -> date | None:
    if not raw:
        return None
    try:
        return date.fromisoformat(str(raw).strip())
    except ValueError:
        return None


# ── EXISTING ENDPOINTS (PRESERVED) ───────────────────────────────────────────

@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_plans(request):
    if request.method == "GET":
        plans = []
        for p in StudyPlan.objects.filter(user=request.user).order_by("-created_at")[:20]:
            plans.append(
                {
                    "id": str(p.id),
                    "title": p.title,
                    "is_active": p.is_active,
                    "tasks": list(p.tasks.order_by("scheduled_date").values("id", "title", "scheduled_date", "is_rest_day", "is_completed")),
                }
            )
        return api_response({"plans": plans})
    title = (request.data.get("title") or "").strip()
    if not title:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title is required."}, status=400)
    plan = StudyPlan.objects.create(user=request.user, title=title, exam_id=request.data.get("exam_id") or None)
    return api_response({"id": str(plan.id), "title": plan.title}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def add_task(request, pk):
    plan = get_object_or_404(StudyPlan, pk=pk, user=request.user)
    title = (request.data.get("title") or "").strip()
    sched_date = request.data.get("scheduled_date")
    if not title or not sched_date:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title and scheduled_date required."}, status=400)
    t = StudyTask.objects.create(
        plan=plan,
        title=title,
        scheduled_date=sched_date,
        is_rest_day=bool(request.data.get("is_rest_day", False)),
    )
    return api_response({"id": str(t.id), "title": t.title}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def toggle_task(request, pk):
    task = get_object_or_404(StudyTask, pk=pk, plan__user=request.user)
    task.is_completed = not task.is_completed
    task.status = "completed" if task.is_completed else "pending"
    task.save(update_fields=["is_completed", "status", "updated_at"])
    return api_response({"id": str(task.id), "is_completed": task.is_completed})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def revision_due(request):
    qs = RevisionSchedule.objects.filter(user=request.user).order_by("next_review_date")[:50]
    return api_response({"revisions": list(qs.values("id", "entity_type", "entity_id", "next_review_date", "interval_days"))})


# ── PART C: ADAPTIVE DAILY STUDY PLANNER ENDPOINTS ───────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def today_plan(request):
    target = _parse_date(request.query_params.get("date")) or timezone.localdate()
    plan, created = generate_daily_study_plan(request.user, target_date=target, force_regenerate=False)
    return api_response({"plan": _serialize_plan(plan), "created": created})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def weekly_plan(request):
    start = _parse_date(request.query_params.get("start_date")) or timezone.localdate()
    end = start + timedelta(days=6)
    plans = StudyPlan.objects.filter(
        user=request.user,
        is_active=True,
        plan_date__gte=start,
        plan_date__lte=end,
    ).order_by("plan_date")
    due_revs = RevisionSchedule.objects.filter(
        user=request.user,
        next_review_date__gte=start,
        next_review_date__lte=end,
    ).exclude(status="completed").order_by("next_review_date")
    return api_response(
        {
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "plans": [_serialize_plan(p) for p in plans],
            "scheduled_revisions": [_serialize_revision(r) for r in due_revs],
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def monthly_plan(request):
    today = timezone.localdate()
    start = today.replace(day=1)
    next_month = (start.replace(day=28) + timedelta(days=4)).replace(day=1)
    end = next_month - timedelta(days=1)
    plans = StudyPlan.objects.filter(
        user=request.user,
        is_active=True,
        plan_date__gte=start,
        plan_date__lte=end,
    ).order_by("plan_date")
    revs = RevisionSchedule.objects.filter(
        user=request.user,
        next_review_date__gte=start,
        next_review_date__lte=end,
    ).exclude(status="completed").order_by("next_review_date")
    return api_response(
        {
            "month": start.strftime("%Y-%m"),
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "plans_count": plans.count(),
            "plans": [_serialize_plan(p) for p in plans],
            "upcoming_revisions": [_serialize_revision(r) for r in revs],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_plan_view(request):
    target = _parse_date(request.data.get("target_date")) or timezone.localdate()
    avail_raw = request.data.get("available_minutes")
    available_minutes = None
    if avail_raw is not None:
        try:
            available_minutes = int(avail_raw)
        except (TypeError, ValueError):
            return api_response(
                success=False,
                error={"code": "VALIDATION_ERROR", "message": "available_minutes must be an integer."},
                status=400,
            )
    force = bool(request.data.get("force_regenerate", False))
    plan, created = generate_daily_study_plan(
        request.user,
        target_date=target,
        available_minutes=available_minutes,
        force_regenerate=force,
    )
    return api_response({"plan": _serialize_plan(plan), "created": created}, status=201 if created else 200)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_tasks(request):
    qs = StudyTask.objects.filter(plan__user=request.user).select_related("plan").order_by("scheduled_date", "priority")
    status_filter = (request.query_params.get("status") or "").strip().lower()
    if status_filter:
        qs = qs.filter(status=status_filter)
    date_filter = _parse_date(request.query_params.get("date"))
    if date_filter:
        qs = qs.filter(scheduled_date=date_filter)
    return api_response({"tasks": [_serialize_task(t) for t in qs[:100]]})


def _handle_task_transition(request, pk, target_status: str):
    task = get_object_or_404(StudyTask, pk=pk, plan__user=request.user)
    new_date = None
    if target_status == "rescheduled":
        new_date = _parse_date(request.data.get("new_date"))
        if not new_date:
            return api_response(
                success=False,
                error={"code": "VALIDATION_ERROR", "message": "valid ISO new_date is required to reschedule."},
                status=400,
            )
    task = transition_task_status(request.user, task, target_status, new_date=new_date)
    return api_response({"task": _serialize_task(task)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_task(request, pk):
    return _handle_task_transition(request, pk, "started")


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def complete_task(request, pk):
    return _handle_task_transition(request, pk, "completed")


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def skip_task(request, pk):
    return _handle_task_transition(request, pk, "skipped")


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def reschedule_task(request, pk):
    return _handle_task_transition(request, pk, "rescheduled")


# ── PART C: SPACED-REPETITION REVISION ENGINE ENDPOINTS ──────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def revisions_due_list(request):
    ref_date = _parse_date(request.query_params.get("date")) or timezone.localdate()
    qs = (
        RevisionSchedule.objects.filter(user=request.user, next_review_date__lte=ref_date)
        .exclude(status="completed")
        .order_by("next_review_date", "-consecutive_failures")
    )
    return api_response({"date": ref_date.isoformat(), "revisions": [_serialize_revision(r) for r in qs[:100]]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def revisions_history(request):
    history = StudyPlannerHistory.objects.filter(
        user=request.user,
        event_type__startswith="revision_",
    ).order_by("-created_at")[:100]
    return api_response(
        {
            "history": [
                {
                    "id": str(h.id),
                    "event_type": h.event_type,
                    "summary": h.summary,
                    "details": h.details_json,
                    "created_at": h.created_at.isoformat(),
                }
                for h in history
            ]
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def schedule_revision_view(request):
    entity_type = (request.data.get("entity_type") or "topic").strip().lower()
    entity_id = str(request.data.get("entity_id") or "").strip()
    subject_name = (request.data.get("subject_name") or "").strip()
    if not entity_id or not subject_name:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "entity_id and subject_name are required."},
            status=400,
        )
    base_date = _parse_date(request.data.get("base_date"))
    obj, created = schedule_or_get_revision(
        request.user,
        entity_type=entity_type,
        entity_id=entity_id,
        subject_name=subject_name,
        chapter_name=(request.data.get("chapter_name") or "").strip(),
        topic_name=(request.data.get("topic_name") or "").strip(),
        exam_slug=(request.data.get("exam_slug") or "").strip(),
        base_date=base_date,
    )
    return api_response({"revision": _serialize_revision(obj), "created": created}, status=201 if created else 200)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def complete_revision_view(request, pk):
    revision = get_object_or_404(RevisionSchedule, pk=pk, user=request.user)
    quality = (request.data.get("quality") or "good").strip().lower()
    review_date = _parse_date(request.data.get("review_date"))
    try:
        result = complete_revision(request.user, revision, quality, review_date=review_date)
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response(result)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def planner_progress(request):
    today = timezone.localdate()
    all_tasks = StudyTask.objects.filter(plan__user=request.user, plan__is_active=True)
    total_tasks = all_tasks.count()
    completed_tasks = all_tasks.filter(status="completed").count()
    skipped_tasks = all_tasks.filter(status="skipped").count()
    due_revs = RevisionSchedule.objects.filter(user=request.user, next_review_date__lte=today).exclude(status="completed").count()
    needs_relearn = RevisionSchedule.objects.filter(user=request.user, status="needs_relearn").count()
    history = StudyPlannerHistory.objects.filter(user=request.user).order_by("-created_at")[:25]
    return api_response(
        {
            "total_tasks": total_tasks,
            "completed_tasks": completed_tasks,
            "skipped_tasks": skipped_tasks,
            "completion_rate_pct": round((completed_tasks / total_tasks) * 100, 1) if total_tasks else 0.0,
            "due_revisions_count": due_revs,
            "needs_relearn_count": needs_relearn,
            "recent_history": [
                {
                    "id": str(h.id),
                    "event_type": h.event_type,
                    "summary": h.summary,
                    "created_at": h.created_at.isoformat(),
                }
                for h in history
            ],
        }
    )


# ── PART C: ADMIN CONFIGURATION ENDPOINT ─────────────────────────────────────

@api_view(["GET", "POST"])
@permission_classes([IsAdminUser])
def admin_planner_config(request):
    cfg = get_planner_config()
    if request.method == "GET":
        return api_response(
            {
                "config": {
                    "key": cfg.key,
                    "default_daily_minutes": cfg.default_daily_minutes,
                    "max_daily_tasks": cfg.max_daily_tasks,
                    "max_revision_load_pct": cfg.max_revision_load_pct,
                    "revision_intervals": cfg.revision_intervals_json,
                    "weakness_extra_weight": str(cfg.weakness_extra_weight),
                    "auto_regenerate_on_miss": cfg.auto_regenerate_on_miss,
                }
            }
        )

    changes = {}
    for field in ("default_daily_minutes", "max_daily_tasks", "max_revision_load_pct"):
        if field in request.data:
            try:
                val = int(request.data[field])
            except (TypeError, ValueError):
                return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": f"{field} must be integer."}, status=400)
            setattr(cfg, field, val)
            changes[field] = val
    if "revision_intervals" in request.data:
        intervals = request.data["revision_intervals"]
        if not isinstance(intervals, list) or not intervals or not all(isinstance(x, int) and x > 0 for x in intervals):
            return api_response(
                success=False,
                error={"code": "VALIDATION_ERROR", "message": "revision_intervals must be a non-empty list of positive ints."},
                status=400,
            )
        cfg.revision_intervals_json = sorted(intervals)
        changes["revision_intervals"] = cfg.revision_intervals_json
    if "weakness_extra_weight" in request.data:
        cfg.weakness_extra_weight = request.data["weakness_extra_weight"]
        changes["weakness_extra_weight"] = str(cfg.weakness_extra_weight)
    if "auto_regenerate_on_miss" in request.data:
        cfg.auto_regenerate_on_miss = bool(request.data["auto_regenerate_on_miss"])
        changes["auto_regenerate_on_miss"] = cfg.auto_regenerate_on_miss

    cfg.save()
    PlannerAuditLog.objects.create(
        actor=request.user,
        action="update_planner_config",
        details_json={"changes": changes},
    )
    return api_response(
        {
            "config": {
                "key": cfg.key,
                "default_daily_minutes": cfg.default_daily_minutes,
                "max_daily_tasks": cfg.max_daily_tasks,
                "max_revision_load_pct": cfg.max_revision_load_pct,
                "revision_intervals": cfg.revision_intervals_json,
                "weakness_extra_weight": str(cfg.weakness_extra_weight),
                "auto_regenerate_on_miss": cfg.auto_regenerate_on_miss,
            }
        }
    )
