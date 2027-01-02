"""Profit-Protected Subscription Plans (₹0 Free + ₹199, ₹499, ₹999, ₹2999 VIP Live Class) for STUDYVERSE AI.

Every paid tier enforces strict daily/monthly AI ticket caps, per-response output token caps,
and a hard API cost ceiling so the platform maintains 50%–70%+ net margin at 10K to 10L+ users.
"""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from django.utils import timezone

from .models import Plan, Subscription

PLAN_CATALOG = [
    {
        "slug": "free",
        "name": "Free Starter",
        "price_inr": Decimal("0.00"),
        "duration_days": 3650,
        "quotas_json": {
            "daily_ai_tickets": 5,
            "monthly_ai_tickets": 100,
            "max_output_tokens": 350,
            "api_cost_ceiling_inr": 5,
            "mock_tests_per_week": 2,
            "scoped_pdfs": True,
            "topper_coach": False,
            "includes_live_class": False,
            "tagline": "Start free — 5 AI doubts/day",
            "badge": "FREE",
        },
    },
    {
        "slug": "starter-199",
        "name": "Starter 199",
        "price_inr": Decimal("199.00"),
        "duration_days": 30,
        "quotas_json": {
            "daily_ai_tickets": 25,
            "monthly_ai_tickets": 700,
            "max_output_tokens": 450,
            "api_cost_ceiling_inr": 45,
            "mock_tests_per_week": 25,
            "scoped_pdfs": True,
            "topper_coach": False,
            "includes_live_class": False,
            "tagline": "1 Month • 25 AI tickets/day + Mock Tests + Scoped PDFs",
            "badge": "POPULAR",
        },
    },
    {
        "slug": "pro-499",
        "name": "Exam Pro 499",
        "price_inr": Decimal("499.00"),
        "duration_days": 30,
        "quotas_json": {
            "daily_ai_tickets": 70,
            "monthly_ai_tickets": 1800,
            "max_output_tokens": 700,
            "api_cost_ceiling_inr": 130,
            "mock_tests_per_week": 200,
            "scoped_pdfs": True,
            "topper_coach": True,
            "includes_live_class": False,
            "tagline": "1 Month • 70 AI tickets/day + AI Topper Coach + Full CBT Series",
            "badge": "PRO",
        },
    },
    {
        "slug": "master-999",
        "name": "Mastery 999",
        "price_inr": Decimal("999.00"),
        "duration_days": 180,
        "quotas_json": {
            "daily_ai_tickets": 45,
            "monthly_ai_tickets": 1350,
            "max_output_tokens": 650,
            "api_cost_ceiling_inr": 280,
            "mock_tests_per_week": 200,
            "scoped_pdfs": True,
            "topper_coach": True,
            "includes_live_class": False,
            "tagline": "6 Months • 45 AI tickets/day + All State & Central Exams + AI Coach",
            "badge": "6 MONTHS",
        },
    },
    {
        "slug": "live-class-2999",
        "name": "VIP Private Live Class Batch",
        "price_inr": Decimal("2999.00"),
        "duration_days": 90,
        "quotas_json": {
            "daily_ai_tickets": 120,
            "monthly_ai_tickets": 3600,
            "max_output_tokens": 750,
            "api_cost_ceiling_inr": 250,
            "mock_tests_per_week": 300,
            "scoped_pdfs": True,
            "topper_coach": True,
            "includes_live_class": True,
            "tagline": "Private Live Class • Daily 1-by-1 Subject VVI Q&A + Direct Teacher Contact",
            "badge": "VIP LIVE",
        },
    },
]


def ensure_default_plans() -> list[Plan]:
    """Idempotently seed ONLY the 5 active plans (₹0, ₹199, ₹499, ₹999, ₹2999) and deactivate legacy slugs."""
    plans = []
    active_slugs = [spec["slug"] for spec in PLAN_CATALOG]
    for spec in PLAN_CATALOG:
        plan, _ = Plan.objects.update_or_create(
            slug=spec["slug"],
            defaults={
                "name": spec["name"],
                "price_inr": spec["price_inr"],
                "duration_days": spec["duration_days"],
                "quotas_json": spec["quotas_json"],
                "is_active": True,
            },
        )
        plans.append(plan)
    # Safely deactivate any legacy intermediate plans without breaking existing Subscription/Order FKs
    Plan.objects.exclude(slug__in=active_slugs).filter(is_active=True).update(is_active=False)
    return plans


def get_user_active_plan(user) -> tuple[Plan, Subscription | None]:
    """Return the user's active paid Subscription + Plan, or the Free Plan."""
    ensure_default_plans()
    now = timezone.now()
    sub = (
        Subscription.objects.select_related("plan")
        .filter(user=user, status="active", ends_at__gt=now)
        .order_by("-plan__price_inr", "-ends_at")
        .first()
    )
    if sub:
        return sub.plan, sub
    free_plan = Plan.objects.get(slug="free")
    return free_plan, None


def get_user_ticket_status(user) -> dict:
    """Compute real server-side daily AI ticket usage vs active plan quota."""
    from apps.ai_teacher.models import AIMessage

    plan, sub = get_user_active_plan(user)
    quotas = plan.quotas_json or {}
    daily_limit = int(quotas.get("daily_ai_tickets", 5))
    since_24h = timezone.now() - timedelta(hours=24)
    used_today = AIMessage.objects.filter(
        conversation__owner=user,
        role="user",
        created_at__gte=since_24h,
    ).count()
    remaining = max(0, daily_limit - used_today)
    return {
        "plan_slug": plan.slug,
        "plan_name": plan.name,
        "price_inr": str(plan.price_inr),
        "is_paid": plan.price_inr > 0,
        "has_live_class": bool(quotas.get("includes_live_class", False)) or plan.price_inr >= Decimal("2999.00"),
        "ends_at": sub.ends_at.isoformat() if sub and sub.ends_at else None,
        "daily_ai_tickets_limit": daily_limit,
        "daily_ai_tickets_used": used_today,
        "daily_ai_tickets_remaining": remaining,
        "max_output_tokens": int(quotas.get("max_output_tokens", 350)),
        "upgrade_required": remaining <= 0,
        "upgrade_message": (
            "Aapka aaj ka Free AI quota poora ho gaya hai! ₹199/month Starter Plan lekar roz bina rukawat padhai karein."
            if plan.price_inr == 0 and remaining <= 0
            else (
                "Aapke plan ki aaj ki AI ticket limit poori ho gayi hai. Kal reset hoga ya higher plan upgrade karein."
                if remaining <= 0
                else ""
            )
        ),
    }
