from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class ParentStudentLink(TimeStampedUUIDModel):
    """Student-approved, revocable consent link (Part 17)."""
    STATUS_CHOICES = [("pending", "Pending"), ("approved", "Approved"), ("revoked", "Revoked")]
    parent = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="linked_students")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="linked_parents")
    status = models.CharField(max_length=16, choices=STATUS_CHOICES, default="pending")

    class Meta:
        unique_together = ("parent", "student")

class Assignment(TimeStampedUUIDModel):
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="created_assignments")
    title = models.CharField(max_length=160)
    assignment_type = models.CharField(max_length=32, default="practice")
    instructions = models.TextField(blank=True)
    due_at = models.DateTimeField(null=True, blank=True)

class AssignmentSubmission(TimeStampedUUIDModel):
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name="submissions")
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="assignment_submissions")
    status = models.CharField(max_length=24, default="submitted")
    answer_text = models.TextField(blank=True)
    teacher_feedback = models.TextField(blank=True)
