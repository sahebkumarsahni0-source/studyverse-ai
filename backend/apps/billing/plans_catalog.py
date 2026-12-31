"""Profit-Protected Subscription Plans (₹0 Free + ₹99 to ₹1999) for STUDYVERSE AI.

Every paid tier enforces strict daily/monthly AI ticket caps, per-response output token caps,
and a hard API cost ceiling so the platform maintains 50%–70% net margin at 10K to 10L+ users.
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
            "tagline": "Start free — 5 AI doubts/day",
            "badge": "FREE",
        },
    },
    {
        "slug": "starter-99",
        "name": "Starter 99",
        "price_inr": Decimal("99.00"),
        "duration_days": 30,
        "quotas_json": {
            "daily_ai_tickets": 15,
            "monthly_ai_tickets": 300,
            "max_output_tokens": 400,
            "api_cost_ceiling_inr": 25,
            "mock_tests_per_week": 10,
            "scoped_pdfs": True,
            "topper_coach": False,
            "tagline": "Best for daily school & exam doubts (15 AI tickets/day)",
            "badge": "POPULAR",
        },
    },
    {
        "slug": "booster-299",
        "name": "Board Booster 299",
        "price_inr": Decimal("299.00"),
        "duration_days": 30,
        "quotas_json": {
            "daily_ai_tickets": 35,
            "monthly_ai_tickets": 900,
            "max_output_tokens": 550,
            "api_cost_ceiling_inr": 75,
            "mock_tests_per_week": 50,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "35 AI tickets/day + Unlimited Mock Tests + Scoped PDFs",
            "badge": "BEST VALUE",
        },
    },
    {
        "slug": "smart-399",
        "name": "Smart Learner 399",
        "price_inr": Decimal("399.00"),
        "duration_days": 30,
        "quotas_json": {
            "daily_ai_tickets": 50,
            "monthly_ai_tickets": 1300,
            "max_output_tokens": 600,
            "api_cost_ceiling_inr": 100,
            "mock_tests_per_week": 100,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "50 AI tickets/day + AI Topper Coach + Study Planner",
            "badge": "SMART",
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
            "tagline": "70 AI tickets/day + Full CBT Series + Weak-Topic Drills",
            "badge": "PRO",
        },
    },
    {
        "slug": "quarterly-699",
        "name": "Quarterly Starter 699",
        "price_inr": Decimal("699.00"),
        "duration_days": 90,
        "quotas_json": {
            "daily_ai_tickets": 25,
            "monthly_ai_tickets": 750,
            "max_output_tokens": 500,
            "api_cost_ceiling_inr": 180,
            "mock_tests_per_week": 50,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "3 Months • 25 AI tickets/day + All State & Central Exams",
            "badge": "3 MONTHS",
        },
    },
    {
        "slug": "quarterly-799",
        "name": "Quarterly Pro 799",
        "price_inr": Decimal("799.00"),
        "duration_days": 90,
        "quotas_json": {
            "daily_ai_tickets": 45,
            "monthly_ai_tickets": 1350,
            "max_output_tokens": 600,
            "api_cost_ceiling_inr": 220,
            "mock_tests_per_week": 100,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "3 Months • 45 AI tickets/day + AI Coach + Full Analytics",
            "badge": "3M PRO",
        },
    },
    {
        "slug": "halfyearly-999",
        "name": "Half-Yearly Mastery 999",
        "price_inr": Decimal("999.00"),
        "duration_days": 180,
        "quotas_json": {
            "daily_ai_tickets": 40,
            "monthly_ai_tickets": 1200,
            "max_output_tokens": 600,
            "api_cost_ceiling_inr": 280,
            "mock_tests_per_week": 100,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "6 Months • 40 AI tickets/day + Complete Exam Coverage",
            "badge": "6 MONTHS",
        },
    },
    {
        "slug": "annual-1599",
        "name": "Annual Scholar 1599",
        "price_inr": Decimal("1599.00"),
        "duration_days": 365,
        "quotas_json": {
            "daily_ai_tickets": 50,
            "monthly_ai_tickets": 1500,
            "max_output_tokens": 650,
            "api_cost_ceiling_inr": 450,
            "mock_tests_per_week": 200,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "12 Months • 50 AI tickets/day + Full Year Prep",
            "badge": "1 YEAR",
        },
    },
    {
        "slug": "annual-1799",
        "name": "Annual Ranker 1799",
        "price_inr": Decimal("1799.00"),
        "duration_days": 365,
        "quotas_json": {
            "daily_ai_tickets": 75,
            "monthly_ai_tickets": 2250,
            "max_output_tokens": 750,
            "api_cost_ceiling_inr": 520,
            "mock_tests_per_week": 500,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "12 Months • 75 AI tickets/day + Priority Multi-AI",
            "badge": "RANKER",
        },
    },
    {
        "slug": "annual-1999",
        "name": "Annual Topper VIP 1999",
        "price_inr": Decimal("1999.00"),
        "duration_days": 365,
        "quotas_json": {
            "daily_ai_tickets": 100,
            "monthly_ai_tickets": 3000,
            "max_output_tokens": 850,
            "api_cost_ceiling_inr": 600,
            "mock_tests_per_week": 999,
            "scoped_pdfs": True,
            "topper_coach": True,
            "tagline": "12 Months • 100 AI tickets/day + VIP Priority AI & Coach",
            "badge": "VIP TOPPER",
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
    """Idempotently seed all 11 profit-protected plans into PostgreSQL."""
    plans = []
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
            "Aapka aaj ka Free AI quota poora ho gaya hai! ₹99/month Starter Plan lekar roz bina rukawat padhai karein."
            if plan.price_inr == 0 and remaining <= 0
            else (
                "Aapke plan ki aaj ki AI ticket limit poori ho gayi hai. Kal reset hoga ya higher plan upgrade karein."
                if remaining <= 0
                else ""
            )
        ),
    }
