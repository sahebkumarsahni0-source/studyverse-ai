from decimal import Decimal
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from .models import BalanceType, ReferralRecord, RewardLedger, WithdrawalRequest
from .services import (
    admin_process_withdrawal,
    apply_referral_code,
    get_balance,
    get_or_create_referral_code,
    get_referral_config,
    get_today_referral_earned,
    mask_destination,
    qualify_and_reward_referral,
    request_withdrawal,
)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_wallet(request):
    balances = {}
    for bt, _label in BalanceType.choices:
        total = RewardLedger.objects.filter(user=request.user, balance_type=bt).aggregate(s=Sum("amount"))["s"]
        val = Decimal(str(total)) if total is not None else Decimal("0.00")
        balances[bt] = str(val.quantize(Decimal("0.01")))
    recent = list(
        RewardLedger.objects.filter(user=request.user)
        .order_by("-created_at")
        .values("id", "balance_type", "amount", "reason", "created_at")[:50]
    )
    return api_response({"balances": balances, "ledger": recent})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def referral_dashboard(request):
    cfg = get_referral_config()
    code_obj = get_or_create_referral_code(request.user)
    wallet_bal = get_balance(request.user, BalanceType.REFERRAL_REWARDS)
    today_earned = get_today_referral_earned(request.user)
    referrals = [
        {
            "id": str(r.id),
            "code_used": r.code_used,
            "status": r.status,
            "reward_amount_inr": str(r.reward_amount_inr),
            "notes": r.notes,
            "created_at": r.created_at.isoformat(),
        }
        for r in ReferralRecord.objects.filter(referrer=request.user).order_by("-created_at")[:50]
    ]
    withdrawals = [
        {
            "id": str(w.id),
            "amount_inr": str(w.amount_inr),
            "payout_method": w.payout_method,
            "payout_destination_masked": mask_destination(w.payout_destination),
            "status": w.status,
            "payout_reference": w.payout_reference,
            "created_at": w.created_at.isoformat(),
        }
        for w in WithdrawalRequest.objects.filter(user=request.user).order_by("-created_at")[:50]
    ]
    return api_response(
        {
            "referral_code": code_obj.code,
            "config": {
                "reward_per_referral_inr": str(cfg.reward_per_referral_inr),
                "daily_earning_cap_inr": str(cfg.daily_earning_cap_inr),
                "min_withdrawal_inr": str(cfg.min_withdrawal_inr),
                "is_active": cfg.is_active,
            },
            "wallet": {
                "referral_balance_inr": str(wallet_bal),
                "today_earned_inr": str(today_earned),
                "remaining_daily_cap_inr": str(max(Decimal("0.00"), cfg.daily_earning_cap_inr - today_earned)),
            },
            "referrals": referrals,
            "withdrawals": withdrawals,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def apply_referral_view(request):
    try:
        rec = apply_referral_code(request.user, request.data.get("code", ""))
    except ValueError as exc:
        return api_response(success=False, error={"code": "REFERRAL_ERROR", "message": str(exc)}, status=400)
    return api_response({"id": str(rec.id), "status": rec.status, "code_used": rec.code_used}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def withdraw_view(request):
    try:
        req = request_withdrawal(
            request.user,
            amount_inr=request.data.get("amount_inr"),
            payout_method=(request.data.get("payout_method") or "upi").strip().lower(),
            payout_destination=request.data.get("payout_destination") or "",
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "WITHDRAWAL_ERROR", "message": str(exc)}, status=400)
    return api_response(
        {
            "id": str(req.id),
            "amount_inr": str(req.amount_inr),
            "payout_method": req.payout_method,
            "payout_destination_masked": mask_destination(req.payout_destination),
            "status": req.status,
            "remaining_balance_inr": str(get_balance(request.user, BalanceType.REFERRAL_REWARDS)),
        },
        status=201,
    )


@api_view(["POST"])
@permission_classes([require_permission("rewards.manage")])
def admin_qualify_referral_view(request, pk):
    rec = get_object_or_404(ReferralRecord, pk=pk)
    updated = qualify_and_reward_referral(rec, notes=request.data.get("notes", ""))
    return api_response(
        {
            "id": str(updated.id),
            "status": updated.status,
            "reward_amount_inr": str(updated.reward_amount_inr),
            "notes": updated.notes,
        }
    )


@api_view(["POST"])
@permission_classes([require_permission("rewards.manage")])
def admin_process_withdrawal_view(request, pk):
    req = get_object_or_404(WithdrawalRequest, pk=pk)
    try:
        updated = admin_process_withdrawal(
            req,
            action=request.data.get("action", ""),
            actor=request.user,
            payout_reference=request.data.get("payout_reference", ""),
            notes=request.data.get("notes", ""),
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "INVALID_STATE", "message": str(exc)}, status=400)
    return api_response({"id": str(updated.id), "status": updated.status, "payout_reference": updated.payout_reference})
