"""Subscription Plans, Quota Status & Server-Verified Razorpay Checkout Views."""
from __future__ import annotations

import hashlib
import hmac
import os
import uuid
from datetime import timedelta
from decimal import Decimal

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.core.responses import api_response
from django.db.models import Sum
from .models import FeeRefundClaim, Invoice, PaymentOrder, Plan, Subscription, WebhookEvent
from .plans_catalog import ensure_default_plans, get_user_ticket_status


@api_view(["GET"])
@permission_classes([AllowAny])
def list_plans(_request):
    plans = ensure_default_plans()
    return api_response(
        {
            "plans": [
                {
                    "id": str(p.id),
                    "slug": p.slug,
                    "name": p.name,
                    "price_inr": str(p.price_inr),
                    "duration_days": p.duration_days,
                    "quotas": p.quotas_json,
                }
                for p in sorted(plans, key=lambda x: x.price_inr)
            ]
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_subscription_view(request):
    status_data = get_user_ticket_status(request.user)
    orders = list(
        PaymentOrder.objects.filter(user=request.user)
        .select_related("plan")
        .order_by("-created_at")[:20]
    )
    return api_response(
        {
            "subscription": status_data,
            "payment_history": [
                {
                    "id": str(o.id),
                    "plan_name": o.plan.name,
                    "amount_inr": str(o.amount_inr),
                    "status": o.status,
                    "backend_verified": o.backend_verified,
                    "created_at": o.created_at.isoformat(),
                }
                for o in orders
            ],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def create_razorpay_order(request):
    """Create a server-side PaymentOrder (NEVER activates subscription without backend webhook/signature verify)."""
    ensure_default_plans()
    plan_slug = (request.data.get("plan_slug") or "").strip().lower()
    plan = get_object_or_404(Plan, slug=plan_slug, is_active=True)
    if plan.price_inr <= 0:
        return api_response(
            success=False,
            error={"code": "INVALID_PLAN", "message": "Free plan does not require payment."},
            status=400,
        )

    rzp_key_id = os.environ.get("RAZORPAY_KEY_ID", "").strip()
    rzp_key_secret = os.environ.get("RAZORPAY_KEY_SECRET", "").strip()
    gateway_order_id = f"order_sv_{uuid.uuid4().hex[:16]}"
    gateway_ready = bool(rzp_key_id and rzp_key_secret)

    order = PaymentOrder.objects.create(
        user=request.user,
        plan=plan,
        gateway_order_id=gateway_order_id,
        amount_inr=plan.price_inr,
        status="created",
        backend_verified=False,
    )
    return api_response(
        {
            "order_id": str(order.id),
            "gateway_order_id": order.gateway_order_id,
            "plan_slug": plan.slug,
            "plan_name": plan.name,
            "amount_inr": str(order.amount_inr),
            "amount_paise": int(plan.price_inr * 100),
            "currency": "INR",
            "razorpay_key_id": rzp_key_id if gateway_ready else None,
            "gateway_ready": gateway_ready,
            "notice": (
                "Razorpay checkout ready."
                if gateway_ready
                else "Order saved! Admin Panel / Render env me RAZORPAY_KEY_ID aur RAZORPAY_KEY_SECRET add karte hi live UPI/Card payment start ho jayega."
            ),
        },
        status=201,
    )


def _activate_paid_order(order: PaymentOrder) -> Subscription:
    now = timezone.now()
    order.status = "paid"
    order.backend_verified = True
    order.save(update_fields=["status", "backend_verified", "updated_at"])

    sub = Subscription.objects.create(
        user=order.user,
        plan=order.plan,
        status="active",
        starts_at=now,
        ends_at=now + timedelta(days=order.plan.duration_days),
        auto_renew_opt_in=False,
    )
    if not hasattr(order, "invoice"):
        gst = (order.amount_inr * Decimal("0.18") / Decimal("1.18")).quantize(Decimal("0.01"))
        subtotal = (order.amount_inr - gst).quantize(Decimal("0.01"))
        Invoice.objects.create(
            order=order,
            invoice_number=f"SV-{now.strftime('%Y%m%d')}-{str(order.id)[:8].upper()}",
            subtotal_inr=subtotal,
            gst_inr=gst,
            total_inr=order.amount_inr,
        )
    return sub


@csrf_exempt
@api_view(["POST"])
@permission_classes([AllowAny])
def razorpay_webhook_view(request):
    """Strict HMAC-SHA256 verified, idempotent Razorpay payment webhook."""
    secret = os.environ.get("RAZORPAY_WEBHOOK_SECRET", "").strip()
    if not secret:
        return api_response(
            success=False,
            error={"code": "WEBHOOK_NOT_CONFIGURED", "message": "RAZORPAY_WEBHOOK_SECRET is not configured."},
            status=503,
        )

    signature = (request.META.get("HTTP_X_RAZORPAY_SIGNATURE") or "").strip()
    expected = hmac.new(secret.encode("utf-8"), request.body, hashlib.sha256).hexdigest()
    sig_valid = bool(signature) and hmac.compare_digest(signature, expected)

    event_id = (request.META.get("HTTP_X_RAZORPAY_EVENT_ID") or f"evt_{uuid.uuid4().hex[:16]}").strip()
    if WebhookEvent.objects.filter(event_id=event_id).exists():
        return api_response({"deduplicated": True})

    payload = request.data if isinstance(request.data, dict) else {}
    evt = WebhookEvent.objects.create(
        gateway="razorpay",
        event_id=event_id,
        signature_valid=sig_valid,
        payload_sanitized={"event": payload.get("event", "")},
        processed=False,
    )
    if not sig_valid:
        return api_response(
            success=False,
            error={"code": "INVALID_SIGNATURE", "message": "Webhook signature verification failed."},
            status=400,
        )

    gw_order_id = (
        payload.get("payload", {}).get("payment", {}).get("entity", {}).get("order_id")
        or payload.get("gateway_order_id")
        or ""
    )
    order = PaymentOrder.objects.select_related("plan", "user").filter(gateway_order_id=gw_order_id).first()
    if order and not order.backend_verified:
        _activate_paid_order(order)
    evt.processed = True
    evt.save(update_fields=["processed", "updated_at"])
    return api_response({"processed": True})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_live_class_enrollments(request):
    """Admin-only list of students who unlocked the ₹2,999 VIP Live Class Batch."""
    from apps.accounts.models import UserRole
    is_admin = request.user.is_staff or request.user.is_superuser or UserRole.objects.filter(
        user=request.user, role__in=("super_admin", "admin")
    ).exists()
    if not is_admin:
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)

    from apps.personalization.models import StudentLearningProfile
    now = timezone.now()
    subs = (
        Subscription.objects.select_related("user", "plan")
        .filter(status="active", ends_at__gt=now, plan__price_inr__gte=2999)
        .order_by("-starts_at")
    )
    rows = []
    for sub in subs:
        u = sub.user
        prof = StudentLearningProfile.objects.filter(user=u).first()
        rows.append({
            "student_name": u.full_name or u.email,
            "email": u.email,
            "phone": getattr(u, "phone", "") or "",
            "plan_slug": sub.plan.slug,
            "plan_name": sub.plan.name,
            "price_inr": str(sub.plan.price_inr),
            "selected_state": getattr(prof, "selected_state", "") if prof else "",
            "target_exam": getattr(prof, "target_exam", "") if prof else "",
            "class_level": getattr(prof, "class_level", "") if prof else "",
            "subjects": getattr(prof, "subjects", []) if prof else [],
            "started_at": sub.starts_at.isoformat() if sub.starts_at else None,
            "ends_at": sub.ends_at.isoformat() if sub.ends_at else None,
        })
    return api_response({"total_enrolled": len(rows), "enrollments": rows})


def _is_billing_admin(user) -> bool:
    from apps.accounts.models import UserRole
    return bool(
        user.is_staff
        or user.is_superuser
        or UserRole.objects.filter(user=user, role__in=("super_admin", "admin", "SUPER_ADMIN", "ADMIN")).exists()
    )


def _student_refund_metrics(user) -> dict:
    from apps.mock_tests.models import TestAttempt

    total_paid = (
        PaymentOrder.objects.filter(user=user, status="paid", backend_verified=True)
        .aggregate(total=Sum("amount_inr"))
        .get("total")
        or Decimal("0.00")
    ).quantize(Decimal("0.01"))
    mocks_done = TestAttempt.objects.filter(user=user, status="submitted").count()
    min_mocks = 15
    progress_pct = min(100, int((mocks_done / min_mocks) * 100)) if min_mocks > 0 else 100
    return {
        "total_paid_inr": str(total_paid),
        "total_paid_decimal": total_paid,
        "mock_tests_completed": mocks_done,
        "min_mock_tests_required": min_mocks,
        "progress_percent": progress_pct,
        "has_paid_subscription": total_paid > 0,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def fee_refund_status_view(request):
    """Return student's live 100% Fee-Back Guarantee progress, claims, rules, and verified Hall of Fame."""
    metrics = _student_refund_metrics(request.user)
    my_claims = [
        {
            "id": str(c.id),
            "exam_name": c.exam_name,
            "exam_type": c.exam_type,
            "roll_number": c.roll_number,
            "score_or_rank": c.score_or_rank,
            "calculated_refund_inr": str(c.calculated_refund_inr),
            "status": c.status,
            "admin_note": c.admin_note,
            "payout_utr": c.payout_utr,
            "created_at": c.created_at.isoformat(),
        }
        for c in FeeRefundClaim.objects.filter(user=request.user)[:10]
    ]
    hall_of_fame = [
        {
            "id": str(c.id),
            "student_name": c.user.full_name or "Verified Topper",
            "exam_name": c.exam_name,
            "score_or_rank": c.score_or_rank,
            "refunded_inr": str(c.calculated_refund_inr),
            "quote": c.testimonial_quote,
        }
        for c in FeeRefundClaim.objects.select_related("user")
        .filter(status__in=("approved", "paid"), testimonial_consent=True)[:15]
    ]
    return api_response(
        {
            "total_paid_inr": metrics["total_paid_inr"],
            "mock_tests_completed": metrics["mock_tests_completed"],
            "min_mock_tests_required": metrics["min_mock_tests_required"],
            "progress_percent": metrics["progress_percent"],
            "has_paid_subscription": metrics["has_paid_subscription"],
            "rules": [
                "Competitive Exams (BPSC, SSC, Railway, Police, NEET/JEE): Final Merit List / Selection par 100% paid subscription fees refund.",
                "Board Exams (Class 10 / Class 12): 90%+ marks ya State/District Top Rank par 100% paid subscription fees refund.",
                "Minimum 15 CBT Mock Tests app par complete hone chahiye aur official Roll Number / Result Admin dwara verify hoga.",
            ],
            "my_claims": my_claims,
            "hall_of_fame": hall_of_fame,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_fee_refund_claim_view(request):
    """Submit a 100% Fee-Back claim — refund amount is ALWAYS computed server-side from verified PaymentOrders."""
    metrics = _student_refund_metrics(request.user)
    if not metrics["has_paid_subscription"]:
        return api_response(
            success=False,
            error={
                "code": "NO_PAID_SUBSCRIPTION",
                "message": "100% Fee-Back Guarantee sirf paid subscription students ke liye hai. Pehle koi paid plan (₹199–₹2,999) activate karein.",
            },
            status=400,
        )

    exam_name = str(request.data.get("exam_name") or "").strip()[:160]
    exam_type = str(request.data.get("exam_type") or "competitive").strip().lower()
    if exam_type not in ("competitive", "board"):
        exam_type = "competitive"
    roll_number = str(request.data.get("roll_number") or "").strip()[:80]
    score_or_rank = str(request.data.get("score_or_rank") or "").strip()[:80]
    upi_id = str(request.data.get("upi_id") or "").strip()[:120]
    proof_url = str(request.data.get("proof_url") or "").strip()[:500]
    testimonial_quote = str(request.data.get("testimonial_quote") or "").strip()[:280]
    testimonial_consent = bool(request.data.get("testimonial_consent", True))

    if not exam_name or not roll_number or not score_or_rank or not upi_id:
        return api_response(
            success=False,
            error={
                "code": "VALIDATION_ERROR",
                "message": "Exam Name, Roll Number, Rank/Percentage aur UPI ID sabhi bharna zaroori hai.",
            },
            status=400,
        )

    if FeeRefundClaim.objects.filter(
        user=request.user, roll_number__iexact=roll_number, status__in=("pending", "approved", "paid")
    ).exists():
        return api_response(
            success=False,
            error={
                "code": "DUPLICATE_CLAIM",
                "message": "Is Roll Number ke liye aapka Fee Refund claim pehle se submit ho chuka hai.",
            },
            status=400,
        )

    claim = FeeRefundClaim.objects.create(
        user=request.user,
        exam_name=exam_name,
        exam_type=exam_type,
        roll_number=roll_number,
        score_or_rank=score_or_rank,
        proof_url=proof_url,
        upi_id=upi_id,
        testimonial_consent=testimonial_consent,
        testimonial_quote=testimonial_quote,
        calculated_refund_inr=metrics["total_paid_decimal"],
        mock_tests_completed=metrics["mock_tests_completed"],
        status="pending",
    )
    return api_response(
        {
            "id": str(claim.id),
            "calculated_refund_inr": str(claim.calculated_refund_inr),
            "status": claim.status,
            "message": f"Aapka ₹{claim.calculated_refund_inr} Fee-Back Claim submit ho gaya hai! Admin official Roll Number verify karke payout karega.",
        },
        status=201,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_fee_refund_claims_view(request):
    """Admin-only queue of student Fee-Back Guarantee claims."""
    if not _is_billing_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    claims = FeeRefundClaim.objects.select_related("user").all()[:100]
    return api_response(
        {
            "total": len(claims),
            "claims": [
                {
                    "id": str(c.id),
                    "student_name": c.user.full_name or c.user.email,
                    "email": c.user.email,
                    "phone": getattr(c.user, "phone", "") or "",
                    "exam_name": c.exam_name,
                    "exam_type": c.exam_type,
                    "roll_number": c.roll_number,
                    "score_or_rank": c.score_or_rank,
                    "proof_url": c.proof_url,
                    "upi_id": c.upi_id,
                    "calculated_refund_inr": str(c.calculated_refund_inr),
                    "mock_tests_completed": c.mock_tests_completed,
                    "status": c.status,
                    "admin_note": c.admin_note,
                    "payout_utr": c.payout_utr,
                    "created_at": c.created_at.isoformat(),
                }
                for c in claims
            ],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_review_fee_refund_claim_view(request, claim_id):
    """Admin approves, marks paid (with UTR), or rejects a student's Fee-Back claim."""
    if not _is_billing_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    claim = get_object_or_404(FeeRefundClaim, id=claim_id)
    new_status = str(request.data.get("status") or "").strip().lower()
    if new_status not in ("approved", "paid", "rejected"):
        return api_response(
            success=False,
            error={"code": "INVALID_STATUS", "message": "Status must be approved, paid, or rejected."},
            status=400,
        )
    claim.status = new_status
    claim.admin_note = str(request.data.get("admin_note") or "").strip()[:300]
    claim.payout_utr = str(request.data.get("payout_utr") or "").strip()[:100]
    claim.reviewed_by = request.user
    claim.reviewed_at = timezone.now()
    claim.save(update_fields=["status", "admin_note", "payout_utr", "reviewed_by", "reviewed_at", "updated_at"])
    return api_response(
        {
            "id": str(claim.id),
            "status": claim.status,
            "payout_utr": claim.payout_utr,
            "calculated_refund_inr": str(claim.calculated_refund_inr),
        }
    )
