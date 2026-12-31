from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class WorkflowApproval(TimeStampedUUIDModel):
    """Dual-approval governance record for high-value refunds, payouts & restores."""
    action_type = models.CharField(max_length=64, db_index=True)
    target_module = models.CharField(max_length=64)
    target_id = models.CharField(max_length=128)
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="approval_requests")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.PROTECT, related_name="approval_decisions")
    status = models.CharField(max_length=24, default="pending")  # pending, approved, rejected
    amount_inr = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)


class HomeBanner(TimeStampedUUIDModel):
    """Admin-managed swipeable Home hero banners (shown in Android & Web carousel)."""
    title = models.CharField(max_length=160)
    subtitle = models.CharField(max_length=240, blank=True, default="")
    image_url = models.URLField(max_length=1000)
    target_screen = models.CharField(max_length=40, default="leaderboard")
    sort_order = models.PositiveIntegerField(default=10)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["sort_order", "-created_at"]

    def __str__(self) -> str:
        return f"{self.title} ({'active' if self.is_active else 'hidden'})"
