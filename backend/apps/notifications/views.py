from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import Notification, NotificationPreference


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def my_notifications(request):
    qs = Notification.objects.filter(user=request.user).order_by("-created_at")
    return api_response({"notifications": list(qs.values("id", "category", "title", "body", "is_read", "created_at")[:50])})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def mark_read(request, pk):
    notif = get_object_or_404(Notification, pk=pk, user=request.user)
    notif.is_read = True
    notif.save(update_fields=["is_read", "updated_at"])
    return api_response({"id": str(notif.id), "is_read": True})


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def my_preferences(request):
    pref, _ = NotificationPreference.objects.get_or_create(user=request.user)
    if request.method == "PATCH":
        for field in ("push_enabled", "email_enabled", "sms_enabled"):
            if field in request.data:
                setattr(pref, field, bool(request.data[field]))
        pref.save()
    return api_response(
        {
            "push_enabled": pref.push_enabled,
            "email_enabled": pref.email_enabled,
            "sms_enabled": pref.sms_enabled,
        }
    )
