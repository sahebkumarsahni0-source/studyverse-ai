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
from .models import Invoice, PaymentOrder, Plan, Subscription, WebhookEvent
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
        return api_response(None, success=False, error_code="FORBIDDEN", error_message="Admin access required.", status_code=403)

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
