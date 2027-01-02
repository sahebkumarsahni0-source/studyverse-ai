from __future__ import annotations
from decimal import Decimal
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class Plan(TimeStampedUUIDModel):
    slug = models.SlugField(max_length=32, unique=True)  # free, pro, premium
    name = models.CharField(max_length=64)
    price_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    duration_days = models.PositiveIntegerField(default=30)
    quotas_json = models.JSONField(default=dict)
    is_active = models.BooleanField(default=True)

class Subscription(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="subscriptions")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    status = models.CharField(max_length=24, default="pending")
    starts_at = models.DateTimeField(null=True, blank=True)
    ends_at = models.DateTimeField(null=True, blank=True)
    auto_renew_opt_in = models.BooleanField(default=False)

class PaymentOrder(TimeStampedUUIDModel):
    """ZERO raw card/CVV/UPI PIN fields allowed anywhere in schema."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="payment_orders")
    plan = models.ForeignKey(Plan, on_delete=models.PROTECT)
    gateway_order_id = models.CharField(max_length=128, unique=True, blank=True)
    amount_inr = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=24, default="created")
    backend_verified = models.BooleanField(default=False)  # NEVER activate from frontend alone!

class WebhookEvent(TimeStampedUUIDModel):
    gateway = models.CharField(max_length=32, default="razorpay")
    event_id = models.CharField(max_length=128, unique=True)  # Idempotent dedupe
    signature_valid = models.BooleanField(default=False)
    payload_sanitized = models.JSONField(default=dict)
    processed = models.BooleanField(default=False)

class Invoice(TimeStampedUUIDModel):
    order = models.OneToOneField(PaymentOrder, on_delete=models.PROTECT, related_name="invoice")
    invoice_number = models.CharField(max_length=64, unique=True)
    subtotal_inr = models.DecimalField(max_digits=10, decimal_places=2)
    gst_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    total_inr = models.DecimalField(max_digits=10, decimal_places=2)

    def delete(self, *args, **kwargs):
        raise ValueError("Finalized invoices cannot be deleted.")


class FeeRefundClaim(TimeStampedUUIDModel):
    """Selection / Topper 100% Fee-Back Guarantee Claim (server-verified paid total + admin review)."""
    EXAM_TYPE_CHOICES = (("competitive", "Competitive Exam"), ("board", "Board Exam (90%+ / Topper)"))
    STATUS_CHOICES = (
        ("pending", "Pending Verification"),
        ("approved", "Approved"),
        ("paid", "Refund Paid"),
        ("rejected", "Rejected"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="fee_refund_claims")
    exam_name = models.CharField(max_length=160)
    exam_type = models.CharField(max_length=24, choices=EXAM_TYPE_CHOICES, default="competitive")
    roll_number = models.CharField(max_length=80)
    score_or_rank = models.CharField(max_length=80)
    proof_url = models.URLField(max_length=500, blank=True, default="")
    upi_id = models.CharField(max_length=120)
    testimonial_consent = models.BooleanField(default=True)
    testimonial_quote = models.CharField(max_length=280, blank=True, default="")
    calculated_refund_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    mock_tests_completed = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="pending")
    admin_note = models.CharField(max_length=300, blank=True, default="")
    payout_utr = models.CharField(max_length=100, blank=True, default="")
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        null=True,
        blank=True,
        on_delete=models.SET_NULL,
        related_name="reviewed_refund_claims",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
