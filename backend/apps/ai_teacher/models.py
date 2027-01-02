"""AI Teacher models (strict owner-only chat privacy + Part E one-question-at-a-time teaching engine)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Topic
from apps.question_bank.models import Question


class AIConversation(TimeStampedUUIDModel):
    MODE_CHOICES = [
        ("tutor", "Tutor"),
        ("doubt", "Doubt Solver"),
        ("revision", "Revision"),
        ("exam_prep", "Exam Strategy"),
        ("practice", "Practice"),
        ("concept_check", "Concept Check"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="ai_conversations")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=160, blank=True)
    mode = models.CharField(max_length=24, choices=MODE_CHOICES, default="tutor")
    level = models.CharField(max_length=16, default="beginner")
    language = models.CharField(max_length=16, default="hi")


class AIMessage(TimeStampedUUIDModel):
    conversation = models.ForeignKey(AIConversation, on_delete=models.CASCADE, related_name="messages")
    role = models.CharField(max_length=16, choices=[("user", "User"), ("assistant", "Assistant")])
    content = models.TextField()
    is_simulated = models.BooleanField(default=False)
    model_name = models.CharField(max_length=128, blank=True)


class RAGCitation(TimeStampedUUIDModel):
    message = models.ForeignKey(AIMessage, on_delete=models.CASCADE, related_name="citations")
    source_title = models.CharField(max_length=255)
    source_ref = models.CharField(max_length=255, blank=True)


# ── PART E: INTERACTIVE ONE-QUESTION-AT-A-TIME TEACHING & HISTORY ────────────

class TeachingSession(TimeStampedUUIDModel):
    LEVEL_CHOICES = [
        ("beginner", "Beginner"),
        ("intermediate", "Intermediate"),
        ("advanced", "Advanced"),
    ]
    STATUS_CHOICES = [
        ("active", "Active"),
        ("completed", "Completed"),
    ]
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="teaching_sessions")
    exam_slug = models.CharField(max_length=96, blank=True, default="")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL, related_name="teaching_sessions")
    level = models.CharField(max_length=16, choices=LEVEL_CHOICES, default="beginner")
    language = models.CharField(max_length=16, default="hi")
    current_question = models.ForeignKey(
        Question, null=True, blank=True, on_delete=models.SET_NULL, related_name="active_in_sessions"
    )
    total_questions = models.PositiveSmallIntegerField(default=5)
    answered_count = models.PositiveSmallIntegerField(default=0)
    correct_count = models.PositiveSmallIntegerField(default=0)
    consecutive_wrong = models.PositiveSmallIntegerField(default=0)
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="active")


class TeachingAttempt(TimeStampedUUIDModel):
    """Append-only student learning interaction history (never overwrites old records)."""
    ROOT_CAUSE_CHOICES = [
        ("none", "None (Correct)"),
        ("conceptual_mistake", "Conceptual Mistake"),
        ("memory_mistake", "Memory Mistake"),
        ("calculation_mistake", "Calculation Mistake"),
        ("misreading", "Misreading"),
        ("guessing", "Guessing"),
        ("time_management", "Time Management"),
        ("careless_mistake", "Careless Mistake"),
    ]
    session = models.ForeignKey(TeachingSession, on_delete=models.CASCADE, related_name="attempts")
    question = models.ForeignKey(Question, on_delete=models.PROTECT, related_name="teaching_attempts")
    student_answer = models.CharField(max_length=255)
    is_correct = models.BooleanField(default=False)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    hint_used = models.BooleanField(default=False)
    explanation_viewed = models.BooleanField(default=True)
    attempt_number = models.PositiveSmallIntegerField(default=1)
    root_cause = models.CharField(max_length=32, choices=ROOT_CAUSE_CHOICES, default="none")
    learning_outcome = models.CharField(max_length=32, default="in_progress")
    explanation_text = models.TextField(blank=True, default="")
    mastery_delta_note = models.CharField(max_length=255, blank=True, default="")


class CachedAIAnswer(TimeStampedUUIDModel):
    """Smart DB Answer Cache: serves repeat student questions at ₹0 API cost with strict exam/class scoping."""
    cache_key = models.CharField(max_length=64, unique=True, db_index=True)
    scope_label = models.CharField(max_length=180, blank=True, default="", db_index=True)
    language = models.CharField(max_length=16, default="hi")
    normalized_question = models.TextField()
    answer_text = models.TextField()
    model_name = models.CharField(max_length=128, blank=True, default="db-answer-cache")
    hit_count = models.PositiveIntegerField(default=0)
    estimated_saved_inr = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ["-hit_count", "-updated_at"]

    def __str__(self) -> str:
        return f"[{self.scope_label}] {self.normalized_question[:50]} (hits={self.hit_count})"
