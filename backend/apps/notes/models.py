from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Topic

class Note(TimeStampedUUIDModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notes")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=160)
    body = models.TextField()
    sync_version = models.PositiveIntegerField(default=1)

class FormulaCard(TimeStampedUUIDModel):
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="formula_cards")
    title = models.CharField(max_length=160)
    formula_latex = models.TextField()
    explanation = models.TextField(blank=True)

class Flashcard(TimeStampedUUIDModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="flashcards")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    front_text = models.TextField()
    back_text = models.TextField()
