from __future__ import annotations
from django.db import models
from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam
from apps.question_bank.models import ContentLicense

class VideoCourse(TimeStampedUUIDModel):
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="video_courses")
    title = models.CharField(max_length=160)
    license = models.ForeignKey(ContentLicense, null=True, blank=True, on_delete=models.PROTECT)
    is_published = models.BooleanField(default=False)

class VideoLesson(TimeStampedUUIDModel):
    course = models.ForeignKey(VideoCourse, on_delete=models.CASCADE, related_name="lessons")
    title = models.CharField(max_length=160)
    stream_url = models.URLField(max_length=512, blank=True)
    duration_seconds = models.PositiveIntegerField(default=0)
    offline_allowed = models.BooleanField(default=False)  # Licensed-only offline!
    order = models.PositiveSmallIntegerField(default=1)
