"""Study Planner & unified Spaced-Repetition RevisionSchedule models (Part C upgraded, backward-compatible)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam, Topic


class PlannerConfig(TimeStampedUUIDModel):
    """Admin-configurable rules for Adaptive Study Planner & SM-2 Revision Engine."""
    key = models.CharField(max_length=32, unique=True, default="default")
    default_daily_minutes = models.PositiveSmallIntegerField(default=60)
    max_daily_tasks = models.PositiveSmallIntegerField(default=6)
    max_revision_load_pct = models.PositiveSmallIntegerField(default=40)
    revision_intervals_json = models.JSONField(default=list, blank=True)  # defaults to [1, 3, 7, 15, 30]
    weakness_extra_weight = models.DecimalField(max_digits=4, decimal_places=2, default=1.50)
    auto_regenerate_on_miss = models.BooleanField(default=True)


class StudyPlan(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="study_plans")
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=160)
    is_active = models.BooleanField(default=True)
    # Part C adaptive fields (all backward-compatible nullable/default)
    plan_date = models.DateField(null=True, blank=True, db_index=True)
    strategy_phase = models.CharField(max_length=32, default="general")  # general, foundation, practice, final_revision
    total_allocated_minutes = models.PositiveSmallIntegerField(default=0)
    generation_reason = models.TextField(blank=True, default="")


class RevisionSchedule(TimeStampedUUIDModel):
    """Unified spaced-repetition schedule (SM-2 inspired, DB-level duplicate prevention)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="revision_schedules")
    entity_type = models.CharField(max_length=32)  # topic, note, question, flashcard
    entity_id = models.CharField(max_length=64)
    next_review_date = models.DateField(db_index=True)
    interval_days = models.PositiveSmallIntegerField(default=1)
    # Part C SM-2 intelligence fields
    exam_slug = models.CharField(max_length=64, blank=True, default="")
    subject_name = models.CharField(max_length=96, blank=True, default="", db_index=True)
    chapter_name = models.CharField(max_length=128, blank=True, default="")
    topic_name = models.CharField(max_length=128, blank=True, default="")
    first_learned_date = models.DateField(null=True, blank=True)
    last_revision_date = models.DateField(null=True, blank=True)
    revision_count = models.PositiveSmallIntegerField(default=0)
    ease_factor = models.DecimalField(max_digits=4, decimal_places=2, default=2.50)
    retention_estimate = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    difficulty = models.CharField(max_length=16, default="medium")
    previous_performance = models.CharField(max_length=32, blank=True, default="")
    consecutive_failures = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=24, default="scheduled", db_index=True)  # scheduled, due, completed, needs_relearn

    class Meta:
        unique_together = ("user", "entity_type", "entity_id")


class StudyTask(TimeStampedUUIDModel):
    TASK_TYPE_CHOICES = (
        ("new_learning", "New Learning"),
        ("topic_practice", "Topic Practice"),
        ("important_questions", "Important Questions"),
        ("revision", "Revision"),
        ("weak_topic_practice", "Weak Topic Practice"),
        ("chapter_test", "Chapter Test"),
        ("mini_test", "Mini Test"),
        ("mock_test", "Mock Test"),
        ("exam_preparation", "Exam Preparation"),
    )
    STATUS_CHOICES = (
        ("pending", "Pending"),
        ("started", "Started"),
        ("completed", "Completed"),
        ("skipped", "Skipped"),
        ("rescheduled", "Rescheduled"),
    )

    plan = models.ForeignKey(StudyPlan, on_delete=models.CASCADE, related_name="tasks")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=160)
    scheduled_date = models.DateField(db_index=True)
    is_rest_day = models.BooleanField(default=False)
    is_completed = models.BooleanField(default=False)
    # Part C task intelligence fields
    subject_name = models.CharField(max_length=96, blank=True, default="")
    chapter_name = models.CharField(max_length=128, blank=True, default="")
    topic_name = models.CharField(max_length=128, blank=True, default="")
    task_type = models.CharField(max_length=32, choices=TASK_TYPE_CHOICES, default="new_learning")
    estimated_minutes = models.PositiveSmallIntegerField(default=30)
    priority = models.PositiveSmallIntegerField(default=3)
    difficulty = models.CharField(max_length=16, default="medium")
    learning_objective = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="pending")
    recommended_question_count = models.PositiveSmallIntegerField(default=0)
    reason_text = models.CharField(max_length=255, blank=True, default="")
    related_revision = models.ForeignKey(RevisionSchedule, null=True, blank=True, on_delete=models.SET_NULL, related_name="study_tasks")


class StudyPlannerHistory(TimeStampedUUIDModel):
    """Append-only student planner & revision history (never overwrites old records)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="planner_history")
    event_type = models.CharField(max_length=48, db_index=True)
    summary = models.CharField(max_length=255)
    details_json = models.JSONField(default=dict, blank=True)


class PlannerAuditLog(TimeStampedUUIDModel):
    """Audit log for Admin Planner & Revision rule changes."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="planner_audit_logs")
    action = models.CharField(max_length=64)
    details_json = models.JSONField(default=dict, blank=True)
