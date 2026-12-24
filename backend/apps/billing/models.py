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
