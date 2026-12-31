"""Unified Admin Control Center Overview API (real live DB metrics, zero fake numbers)."""
from django.db import connection, transaction
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes

from apps.accounts.models import AccountState, User
from apps.accounts.permissions import require_permission
from apps.billing.models import PaymentOrder, Subscription
from apps.content_ingestion.models import ContentSource, DiscoveredDocument, ExtractedQuestionCandidate
from apps.core.responses import api_response
from apps.exams.models import Exam, ExamCategory, Subject, Topic
from apps.integrations.models import IntegrationCategory, IntegrationConfiguration
from apps.knowledge_base.models import KnowledgeItem
from apps.moderation.models import ModerationAction
from apps.pdf_processing.models import PDFDocument, PDFPageResult
from apps.question_bank.models import Question
from apps.security.models import AuditLog, SecurityAlert
from apps.core.models import FeatureFlag
from apps.support.models import SupportTicket


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_dashboard_overview(_request):
    db_ok = True
    try:
        with connection.cursor() as cur:
            cur.execute("SELECT 1")
    except Exception:
        db_ok = False

    return api_response(
        {
            "database_healthy": db_ok,
            "users": User.objects.count(),
            "exams": {
                "categories": ExamCategory.objects.count(),
                "exams": Exam.objects.count(),
                "subjects": Subject.objects.count(),
                "topics": Topic.objects.count(),
            },
            "content": {
                "questions": Question.objects.count(),
                "knowledge_items": KnowledgeItem.objects.count(),
                "sources": ContentSource.objects.count(),
                "discovered_documents": DiscoveredDocument.objects.count(),
                "question_candidates": ExtractedQuestionCandidate.objects.count(),
            },
            "pdf_processing": {
                "documents": PDFDocument.objects.count(),
                "failed_or_ocr_pages": PDFPageResult.objects.filter(status__in=["failed", "ocr_needed"]).count(),
            },
            "integrations": {
                "categories": IntegrationCategory.objects.count(),
                "configurations": IntegrationConfiguration.objects.count(),
                "enabled": IntegrationConfiguration.objects.filter(is_enabled=True).count(),
            },
            "billing": {
                "subscriptions": Subscription.objects.count(),
                "payment_orders": PaymentOrder.objects.count(),
            },
            "operations": {
                "moderation_queue": ModerationAction.objects.count(),
                "support_tickets": SupportTicket.objects.count(),
                "security_audit_logs": AuditLog.objects.count(),
            },
        }
    )


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_users_list(request):
    """Paginated, secret-free user directory for authorized staff."""
    qs = User.objects.prefetch_related("roles").order_by("-created_at")
    search = (request.GET.get("q") or "").strip()
    if search:
        qs = qs.filter(email__icontains=search) | qs.filter(full_name__icontains=search)
    try:
        limit = max(1, min(int(request.GET.get("limit", 50)), 100))
        offset = max(0, int(request.GET.get("offset", 0)))
    except (TypeError, ValueError):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "limit and offset must be integers."}, status=400)
    total = qs.count()
    rows = qs[offset:offset + limit]
    return api_response({"total": total, "limit": limit, "offset": offset, "users": [
        {"id": str(u.id), "email": u.email, "full_name": u.full_name,
         "account_state": u.account_state, "is_active": u.is_active,
         "is_staff": u.is_staff, "is_superuser": u.is_superuser,
         "roles": list(u.roles.filter(is_active=True).values_list("role", flat=True)),
         "created_at": u.created_at.isoformat()}
        for u in rows
    ]})


@api_view(["PATCH"])
@permission_classes([require_permission("admin_center.view")])
def admin_update_user_state(request, pk):
    """Only a superuser can change account state; never mutate another superuser here."""
    if not request.user.is_superuser:
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Superuser approval is required for account-state changes."}, status=403)
    state = request.data.get("account_state")
    valid = {choice for choice, _label in AccountState.choices}
    if state not in valid:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "Invalid account_state."}, status=400)
    with transaction.atomic():
        user = get_object_or_404(User.objects.select_for_update(), pk=pk)
        if user.pk == request.user.pk or user.is_superuser:
            return api_response(success=False, error={"code": "PROTECTED_ACCOUNT", "message": "The current superuser and other superuser accounts cannot be changed here."}, status=409)
        previous = user.account_state
        user.account_state = state
        user.is_active = state == AccountState.ACTIVE
        user.save(update_fields=["account_state", "is_active", "updated_at"])
        AuditLog.objects.create(actor=request.user, action="admin.account_state_changed", target_module="accounts", target_id=str(user.pk), metadata={"previous": previous, "new": state})
    return api_response({"id": str(user.id), "account_state": user.account_state, "is_active": user.is_active})


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_payment_orders(request):
    """Read-only payment ledger. Payment status is changed only by verified gateway webhooks."""
    qs = PaymentOrder.objects.select_related("user", "plan").order_by("-created_at")
    status_filter = (request.GET.get("status") or "").strip()
    if status_filter:
        qs = qs.filter(status=status_filter)
    rows = qs[:100]
    return api_response({"orders": [
        {"id": str(o.id), "email": o.user.email, "plan": o.plan.name,
         "amount_inr": str(o.amount_inr), "status": o.status,
         "backend_verified": o.backend_verified, "gateway_order_id": o.gateway_order_id,
         "created_at": o.created_at.isoformat()}
        for o in rows
    ]})


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_feature_flags(request):
    flags = list(FeatureFlag.objects.order_by("key").values("id", "key", "is_enabled", "rollout_percentage", "description"))
    return api_response({"flags": flags})


@api_view(["PATCH"])
@permission_classes([require_permission("admin_center.view")])
def admin_update_feature_flag(request, pk):
    if not request.user.is_superuser:
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Superuser approval is required to change platform feature flags."}, status=403)
    flag = FeatureFlag.objects.filter(pk=pk).first()
    if flag is None:
        return api_response(success=False, error={"code": "NOT_FOUND", "message": "Feature flag not found."}, status=404)
    updates = {}
    if "is_enabled" in request.data:
        if not isinstance(request.data["is_enabled"], bool):
            return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "is_enabled must be boolean."}, status=400)
        updates["is_enabled"] = request.data["is_enabled"]
    if "rollout_percentage" in request.data:
        try:
            pct = int(request.data["rollout_percentage"])
        except (TypeError, ValueError):
            return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "rollout_percentage must be an integer from 0 to 100."}, status=400)
        if pct < 0 or pct > 100:
            return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "rollout_percentage must be from 0 to 100."}, status=400)
        updates["rollout_percentage"] = pct
    if not updates:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "No supported fields supplied."}, status=400)
    for key, value in updates.items():
        setattr(flag, key, value)
    flag.save(update_fields=[*updates.keys(), "updated_at"])
    AuditLog.objects.create(actor=request.user, action="admin.feature_flag_updated", target_module="core", target_id=str(flag.pk), metadata={"key": flag.key, **updates})
    return api_response({"id": str(flag.id), "key": flag.key, "is_enabled": flag.is_enabled, "rollout_percentage": flag.rollout_percentage})


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_audit_logs(request):
    """Filterable, secret-free audit log viewer for authorized admins."""
    action_prefix = (request.GET.get("action") or "").strip()
    try:
        limit = max(1, min(200, int(request.GET.get("limit") or 50)))
    except ValueError:
        limit = 50
    qs = AuditLog.objects.select_related("actor").order_by("-created_at")
    if action_prefix:
        qs = qs.filter(action__startswith=action_prefix)
    logs = [
        {
            "id": str(log.id),
            "actor_email": log.actor.email if log.actor else None,
            "action": log.action,
            "target_module": log.target_module,
            "target_id": log.target_id,
            "metadata": log.metadata,
            "created_at": log.created_at.isoformat(),
        }
        for log in qs[:limit]
    ]
    return api_response({"logs": logs})


@api_view(["GET"])
@permission_classes([require_permission("admin_center.view")])
def admin_security_threats(request):
    """Live Security Shield intrusion log showing caught attack attempts."""
    qs = SecurityAlert.objects.order_by("-created_at")
    unresolved_only = (request.GET.get("unresolved") or "").lower() in ("1", "true", "yes")
    if unresolved_only:
        qs = qs.filter(is_resolved=False)
    alerts = [
        {
            "id": str(a.id),
            "severity": a.severity,
            "title": a.title,
            "details": a.details,
            "is_resolved": a.is_resolved,
            "created_at": a.created_at.isoformat(),
        }
        for a in qs[:100]
    ]
    return api_response(
        {
            "total_alerts": SecurityAlert.objects.count(),
            "unresolved_alerts": SecurityAlert.objects.filter(is_resolved=False).count(),
            "alerts": alerts,
        }
    )


@api_view(["POST"])
@permission_classes([require_permission("admin_center.view")])
def admin_resolve_security_threat(request, pk):
    alert = get_object_or_404(SecurityAlert, pk=pk)
    alert.is_resolved = True
    alert.save(update_fields=["is_resolved", "updated_at"])
    return api_response({"id": str(alert.id), "is_resolved": True})
