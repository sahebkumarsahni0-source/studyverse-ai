"""1-Tap Direct Support API (WhatsApp Direct + In-App Helpdesk Tickets + Admin Support Desk)."""
from __future__ import annotations

import os
from urllib.parse import quote

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.models import CanonicalRole
from apps.core.models import PlatformSetting
from apps.core.responses import api_response
from .models import SupportTicket, SupportTicketMessage

VALID_CATEGORIES = {"payment", "plan", "exam_form", "bug", "other"}
VALID_STATUSES = {"open", "in_progress", "resolved"}

SUPPORT_CONFIG_KEY = "support_whatsapp_config"
DEFAULT_SUPPORT_HOURS = "9:00 AM - 9:00 PM IST (Daily)"
DEFAULT_RESPONSE_SLA = "Usually replies within 15 minutes on WhatsApp"


def _normalize_whatsapp_digits(raw_phone: str) -> str:
    digits = "".join(ch for ch in (raw_phone or "") if ch.isdigit())
    if len(digits) == 10:
        return f"91{digits}"
    return digits


def _get_support_settings() -> dict:
    env_phone = (os.environ.get("STUDYVERSE_SUPPORT_WHATSAPP") or "919876543210").strip()
    fallback_digits = _normalize_whatsapp_digits(env_phone) or "919876543210"
    setting = PlatformSetting.objects.filter(key=SUPPORT_CONFIG_KEY).first()
    if setting and isinstance(setting.value_json, dict) and setting.value_json.get("whatsapp_number"):
        saved_digits = _normalize_whatsapp_digits(str(setting.value_json.get("whatsapp_number", "")))
        if saved_digits:
            return {
                "whatsapp_number": saved_digits,
                "support_hours": str(setting.value_json.get("support_hours") or DEFAULT_SUPPORT_HOURS).strip(),
                "response_sla": str(setting.value_json.get("response_sla") or DEFAULT_RESPONSE_SLA).strip(),
                "source": "admin_panel",
                "updated_at": setting.updated_at.isoformat(),
            }
    return {
        "whatsapp_number": fallback_digits,
        "support_hours": DEFAULT_SUPPORT_HOURS,
        "response_sla": DEFAULT_RESPONSE_SLA,
        "source": "env_default",
        "updated_at": None,
    }


def _is_support_admin(user) -> bool:
    return bool(
        user
        and user.is_authenticated
        and (
            user.is_superuser
            or user.is_staff
            or user.has_role(CanonicalRole.SUPER_ADMIN)
            or user.has_role(CanonicalRole.SUPPORT_ADMIN)
        )
    )


def _serialize_ticket(ticket: SupportTicket, include_internal: bool = False) -> dict:
    msgs_qs = ticket.messages.select_related("sender").order_by("created_at")
    if not include_internal:
        msgs_qs = msgs_qs.filter(is_internal=False)
    messages = [
        {
            "id": str(m.id),
            "sender_email": m.sender.email if m.sender else "system",
            "sender_name": (m.sender.full_name or m.sender.email) if m.sender else "STUDYVERSE Support",
            "is_staff_reply": bool(m.sender and (m.sender.is_staff or m.sender.is_superuser)),
            "body": m.body,
            "created_at": m.created_at.isoformat(),
        }
        for m in msgs_qs
    ]
    return {
        "id": str(ticket.id),
        "user_email": ticket.user.email,
        "user_name": ticket.user.full_name or ticket.user.email,
        "category": ticket.category,
        "subject": ticket.subject,
        "priority": ticket.priority,
        "status": ticket.status,
        "created_at": ticket.created_at.isoformat(),
        "updated_at": ticket.updated_at.isoformat(),
        "messages": messages,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def support_config_view(request):
    """Returns official WhatsApp Direct Support config for 1-tap student help."""
    cfg = _get_support_settings()
    digits = cfg["whatsapp_number"]
    student_label = (request.user.full_name or request.user.email or "Student").strip()
    prefill = f"Namaste STUDYVERSE AI Support, mera naam {student_label} ({request.user.email}) hai. Mujhe madad chahiye:"
    return api_response(
        {
            "whatsapp_number": digits,
            "whatsapp_url": f"https://wa.me/{digits}?text={quote(prefill)}",
            "support_hours": cfg["support_hours"],
            "response_sla": cfg["response_sla"],
            "source": cfg["source"],
            "categories": [
                {"code": "payment", "label": "Payment / UPI Issue"},
                {"code": "plan", "label": "Plan / Live Class Upgrade"},
                {"code": "exam_form", "label": "Monthly Live Test / Form"},
                {"code": "bug", "label": "App Problem / Bug"},
                {"code": "other", "label": "General Doubt / Help"},
            ],
        }
    )


@api_view(["GET", "POST", "PUT"])
@permission_classes([IsAuthenticated])
def admin_support_config_view(request):
    """Admin endpoint to view or update the live WhatsApp Direct Support number & hours."""
    if not _is_support_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)

    if request.method == "GET":
        cfg = _get_support_settings()
        cfg["whatsapp_preview_url"] = f"https://wa.me/{cfg['whatsapp_number']}?text={quote('Namaste STUDYVERSE AI Support!')}"
        return api_response(cfg)

    raw_number = str(request.data.get("whatsapp_number") or "").strip()
    digits = _normalize_whatsapp_digits(raw_number)
    if len(digits) < 10 or len(digits) > 15:
        return api_response(
            success=False,
            error={
                "code": "INVALID_WHATSAPP_NUMBER",
                "message": "Valid 10-digit mobile number ya country code ke saath (e.g. 919876543210) daalein.",
            },
            status=400,
        )

    support_hours = str(request.data.get("support_hours") or DEFAULT_SUPPORT_HOURS).strip()[:120] or DEFAULT_SUPPORT_HOURS
    response_sla = str(request.data.get("response_sla") or DEFAULT_RESPONSE_SLA).strip()[:160] or DEFAULT_RESPONSE_SLA

    setting, _ = PlatformSetting.objects.update_or_create(
        key=SUPPORT_CONFIG_KEY,
        defaults={
            "value_json": {
                "whatsapp_number": digits,
                "support_hours": support_hours,
                "response_sla": response_sla,
                "updated_by": request.user.email,
            },
            "description": "Live WhatsApp Direct Support number, hours, and response SLA managed from Admin Panel.",
            "is_public": True,
        },
    )
    return api_response(
        {
            "whatsapp_number": digits,
            "support_hours": support_hours,
            "response_sla": response_sla,
            "source": "admin_panel",
            "updated_at": setting.updated_at.isoformat(),
            "whatsapp_preview_url": f"https://wa.me/{digits}?text={quote('Namaste STUDYVERSE AI Support!')}",
            "message": f"WhatsApp Support number +{digits} saved live!",
        }
    )


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def student_support_tickets_view(request):
    if request.method == "GET":
        tickets = (
            SupportTicket.objects.filter(user=request.user)
            .prefetch_related("messages__sender")
            .order_by("-updated_at")[:50]
        )
        return api_response({"tickets": [_serialize_ticket(t) for t in tickets]})

    category = (request.data.get("category") or "other").strip().lower()
    if category not in VALID_CATEGORIES:
        category = "other"
    subject = (request.data.get("subject") or "").strip()[:200]
    message_body = (request.data.get("message") or "").strip()[:3000]
    priority = "high" if category in ("payment", "exam_form") else "normal"

    if not subject or not message_body:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Subject aur message dono likhna zaroori hai."},
            status=400,
        )

    ticket = SupportTicket.objects.create(
        user=request.user,
        category=category,
        subject=subject,
        priority=priority,
        status="open",
    )
    SupportTicketMessage.objects.create(
        ticket=ticket,
        sender=request.user,
        body=message_body,
        is_internal=False,
    )
    return api_response({"ticket": _serialize_ticket(ticket)}, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_support_tickets_list_view(request):
    if not _is_support_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    status_filter = (request.query_params.get("status") or "").strip().lower()
    qs = SupportTicket.objects.select_related("user").prefetch_related("messages__sender").order_by("-updated_at")
    if status_filter in VALID_STATUSES:
        qs = qs.filter(status=status_filter)
    tickets = [_serialize_ticket(t, include_internal=False) for t in qs[:100]]
    return api_response({"tickets": tickets, "count": len(tickets)})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_support_ticket_reply_view(request, ticket_id):
    if not _is_support_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    ticket = get_object_or_404(SupportTicket.objects.select_related("user"), pk=ticket_id)
    reply_body = (request.data.get("reply") or "").strip()[:3000]
    new_status = (request.data.get("status") or "resolved").strip().lower()
    if new_status not in VALID_STATUSES:
        new_status = "resolved"
    if not reply_body:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Reply text is required."},
            status=400,
        )
    SupportTicketMessage.objects.create(
        ticket=ticket,
        sender=request.user,
        body=reply_body,
        is_internal=False,
    )
    ticket.status = new_status
    ticket.save(update_fields=["status", "updated_at"])
    return api_response({"ticket": _serialize_ticket(ticket, include_internal=False)})
