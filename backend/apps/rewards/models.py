from __future__ import annotations

from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class BalanceType(models.TextChoices):
    LEARNING_POINTS = "learning_points", "Learning Points"
    PROMO_CREDITS = "promo_credits", "Promotional Credits"
    REFERRAL_REWARDS = "referral_rewards", "Referral Rewards"
    AFFILIATE_COMMISSION = "affiliate_commission", "Affiliate Commission"
    REFUND_BALANCE = "refund_balance", "Refund Balance"


class RewardLedger(TimeStampedUUIDModel):
    """Append-only separated monetary & points ledger (Part 21/26 unified)."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="reward_ledger")
    balance_type = models.CharField(max_length=32, choices=BalanceType.choices, db_index=True)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    reference_key = models.CharField(max_length=128, unique=True)  # Idempotency dedupe
    reason = models.CharField(max_length=255)

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValueError("RewardLedger is append-only and cannot be modified.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("RewardLedger is append-only and cannot be deleted.")


class AffiliateProfile(TimeStampedUUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="affiliate_profile")
    code = models.CharField(max_length=32, unique=True)
    is_verified = models.BooleanField(default=False)
    commission_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)


class ReferralProgramConfig(TimeStampedUUIDModel):
    """Admin-configurable Refer & Earn rules (defaults to ₹1,000 reward & ₹1,000/day cap)."""
    name = models.CharField(max_length=64, unique=True, default="default")
    reward_per_referral_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1000.00"))
    daily_earning_cap_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("1000.00"))
    min_withdrawal_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("100.00"))
    requires_admin_approval = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)


class ReferralCode(TimeStampedUUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="referral_code")
    code = models.CharField(max_length=24, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)


class ReferralRecord(TimeStampedUUIDModel):
    STATUS_CHOICES = [
        ("pending", "Pending Verification"),
        ("rewarded", "Qualified & Rewarded"),
        ("capped", "Qualified (Daily Cap Reached)"),
        ("rejected", "Rejected"),
    ]
    referrer = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="referrals_made")
    referred_user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="referral_received")
    code_used = models.CharField(max_length=24)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)
    reward_amount_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("0.00"))
    notes = models.CharField(max_length=255, blank=True)

    def clean(self) -> None:
        if self.referrer_id and self.referred_user_id and self.referrer_id == self.referred_user_id:
            raise ValidationError("Self-referral is not allowed.")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class WithdrawalRequest(TimeStampedUUIDModel):
    STATUS_CHOICES = [
        ("pending", "Pending Admin Approval"),
        ("approved", "Approved (Payout Processing)"),
        ("paid", "Paid"),
        ("rejected", "Rejected (Refunded to Wallet)"),
    ]
    PAYOUT_METHODS = [
        ("upi", "UPI"),
        ("bank", "Bank Transfer"),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="withdrawal_requests")
    balance_type = models.CharField(max_length=32, choices=BalanceType.choices, default=BalanceType.REFERRAL_REWARDS)
    amount_inr = models.DecimalField(max_digits=10, decimal_places=2)
    payout_method = models.CharField(max_length=16, choices=PAYOUT_METHODS, default="upi")
    payout_destination = models.CharField(max_length=160)  # Stored for payout; masked in logs/shared views
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)
    reference_key = models.CharField(max_length=128, unique=True)
    payout_reference = models.CharField(max_length=128, blank=True)
    review_notes = models.CharField(max_length=255, blank=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="reviewed_withdrawals")
