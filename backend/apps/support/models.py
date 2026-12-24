from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class SupportTicket(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="support_tickets")
    category = models.CharField(max_length=64, db_index=True)
    subject = models.CharField(max_length=200)
    priority = models.CharField(max_length=16, default="normal")
    status = models.CharField(max_length=24, default="open")

class SupportTicketMessage(TimeStampedUUIDModel):
    ticket = models.ForeignKey(SupportTicket, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    body = models.TextField()
    is_internal = models.BooleanField(default=False)  # Hidden from end users!
