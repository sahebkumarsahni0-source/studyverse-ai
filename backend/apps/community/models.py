from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Topic

class DoubtThread(TimeStampedUUIDModel):
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doubt_threads")
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    title = models.CharField(max_length=200)
    body = models.TextField()
    is_resolved = models.BooleanField(default=False)
    is_hidden = models.BooleanField(default=False)

class DoubtReply(TimeStampedUUIDModel):
    thread = models.ForeignKey(DoubtThread, on_delete=models.CASCADE, related_name="replies")
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="doubt_replies")
    body = models.TextField()
    is_accepted_solution = models.BooleanField(default=False)
