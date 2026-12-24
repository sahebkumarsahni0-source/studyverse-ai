"""Real transactional services for Refer & Earn (₹1,000 default / configurable), Wallet & Withdrawal."""
from __future__ import annotations

import secrets
import uuid
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from .models import (
    BalanceType,
    ReferralCode,
    ReferralProgramConfig,
    ReferralRecord,
    RewardLedger,
    WithdrawalRequest,
)


def _money(val) -> Decimal:
    return (Decimal(str(val)) if val is not None else Decimal("0.00")).quantize(Decimal("0.01"))


def mask_destination(dest: str) -> str:
    clean = (dest or "").strip()
    if len(clean) <= 4:
        return "****"
    return f"{'*' * (len(clean) - 4)}{clean[-4:]}"


def get_referral_config() -> ReferralProgramConfig:
    cfg, _ = ReferralProgramConfig.objects.get_or_create(
        name="default",
        defaults={
            "reward_per_referral_inr": Decimal("1000.00"),
            "daily_earning_cap_inr": Decimal("1000.00"),
            "min_withdrawal_inr": Decimal("100.00"),
            "requires_admin_approval": True,
            "is_active": True,
        },
    )
    return cfg


def get_or_create_referral_code(user) -> ReferralCode:
    existing = ReferralCode.objects.filter(user=user).first()
    if existing:
        return existing
    for _ in range(10):
        code = f"SV{secrets.token_hex(3).upper()}"
        if not ReferralCode.objects.filter(code=code).exists():
            return ReferralCode.objects.create(user=user, code=code)
    raise RuntimeError("Could not generate unique referral code.")


def get_balance(user, balance_type: str = BalanceType.REFERRAL_REWARDS) -> Decimal:
    total = RewardLedger.objects.filter(user=user, balance_type=balance_type).aggregate(s=Sum("amount"))["s"]
    return _money(total)


def get_today_referral_earned(user) -> Decimal:
    today = timezone.localdate()
    total = RewardLedger.objects.filter(
        user=user,
        balance_type=BalanceType.REFERRAL_REWARDS,
        amount__gt=0,
        created_at__date=today,
        reference_key__startswith="ref-reward:",
    ).aggregate(s=Sum("amount"))["s"]
    return _money(total)


@transaction.atomic
def apply_referral_code(referred_user, raw_code: str) -> ReferralRecord:
    code_str = (raw_code or "").strip().upper()
    if not code_str:
        raise ValueError("Referral code आवश्यक है।")
    cfg = get_referral_config()
    if not cfg.is_active:
        raise ValueError("Refer & Earn program अभी सक्रिय नहीं है।")
    if ReferralRecord.objects.filter(referred_user=referred_user).exists():
        raise ValueError("आप पहले ही एक referral code उपयोग कर चुके हैं।")
    ref_code = ReferralCode.objects.select_related("user").filter(code=code_str, is_active=True).first()
    if not ref_code:
        raise ValueError("अमान्य या निष्क्रिय referral code।")
    if ref_code.user_id == referred_user.id:
        raise ValueError("आप अपना खुद का referral code उपयोग नहीं कर सकते।")

    return ReferralRecord.objects.create(
        referrer=ref_code.user,
        referred_user=referred_user,
        code_used=code_str,
        status="pending",
    )


@transaction.atomic
def qualify_and_reward_referral(record: ReferralRecord, *, notes: str = "") -> ReferralRecord:
    """Idempotent atomic reward credit enforcing configured ₹1,000/day cap."""
    record = ReferralRecord.objects.select_for_update().select_related("referrer").get(pk=record.pk)
    if record.status == "rewarded":
        return record
    cfg = get_referral_config()
    today_earned = get_today_referral_earned(record.referrer)
    remaining = max(Decimal("0.00"), cfg.daily_earning_cap_inr - today_earned)
    if remaining <= Decimal("0.00"):
        record.status = "capped"
        record.notes = notes or f"Daily referral earning cap (₹{cfg.daily_earning_cap_inr}) reached."
        record.save(update_fields=["status", "notes", "updated_at"])
        return record

    credit = min(cfg.reward_per_referral_inr, remaining).quantize(Decimal("0.01"))
    RewardLedger.objects.get_or_create(
        reference_key=f"ref-reward:{record.id}",
        defaults={
            "user": record.referrer,
            "balance_type": BalanceType.REFERRAL_REWARDS,
            "amount": credit,
            "reason": f"Qualified referral reward ({record.code_used})",
        },
    )
    record.status = "rewarded"
    record.reward_amount_inr = credit
    record.notes = notes or f"Credited ₹{credit} to referral wallet."
    record.save(update_fields=["status", "reward_amount_inr", "notes", "updated_at"])
    return record


@transaction.atomic
def request_withdrawal(user, *, amount_inr, payout_method: str, payout_destination: str) -> WithdrawalRequest:
    cfg = get_referral_config()
    amount = _money(amount_inr)
    dest = (payout_destination or "").strip()
    if payout_method not in ("upi", "bank"):
        raise ValueError("Payout method must be 'upi' or 'bank'.")
    if not dest or len(dest) < 5:
        raise ValueError("मान्य UPI ID या Bank Account विवरण दर्ज करें।")
    if amount < cfg.min_withdrawal_inr:
        raise ValueError(f"न्यूनतम withdrawal राशि ₹{cfg.min_withdrawal_inr} है।")

    available = get_balance(user, BalanceType.REFERRAL_REWARDS)
    if amount > available:
        raise ValueError(f"अपर्याप्त Referral Wallet balance (उपलब्ध: ₹{available})।")

    ref_key = f"withdraw-hold:{uuid.uuid4()}"
    req = WithdrawalRequest.objects.create(
        user=user,
        balance_type=BalanceType.REFERRAL_REWARDS,
        amount_inr=amount,
        payout_method=payout_method,
        payout_destination=dest,
        status="pending",
        reference_key=ref_key,
    )
    # Immediate atomic debit prevents double-withdrawal race conditions
    RewardLedger.objects.create(
        user=user,
        balance_type=BalanceType.REFERRAL_REWARDS,
        amount=-amount,
        reference_key=ref_key,
        reason=f"Withdrawal hold ({payout_method.upper()} {mask_destination(dest)})",
    )
    return req


@transaction.atomic
def admin_process_withdrawal(
    req: WithdrawalRequest,
    *,
    action: str,
    actor=None,
    payout_reference: str = "",
    notes: str = "",
) -> WithdrawalRequest:
    req = WithdrawalRequest.objects.select_for_update().get(pk=req.pk)
    if req.status in ("paid", "rejected"):
        raise ValueError(f"Withdrawal already finalized with status '{req.status}'.")
    if action not in ("approved", "paid", "rejected"):
        raise ValueError("action must be 'approved', 'paid', or 'rejected'.")

    req.status = action
    req.payout_reference = payout_reference or req.payout_reference
    req.review_notes = notes
    req.reviewed_by = actor
    req.save(update_fields=["status", "payout_reference", "review_notes", "reviewed_by", "updated_at"])

    if action == "rejected":
        RewardLedger.objects.get_or_create(
            reference_key=f"withdraw-refund:{req.id}",
            defaults={
                "user": req.user,
                "balance_type": req.balance_type,
                "amount": req.amount_inr,
                "reason": f"Withdrawal rejected refund ({notes or 'admin rejected'})",
            },
        )
    return req
