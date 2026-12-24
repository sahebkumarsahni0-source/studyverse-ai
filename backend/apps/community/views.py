from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import DoubtReply, DoubtThread


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def threads(request):
    if request.method == "GET":
        qs = DoubtThread.objects.filter(is_hidden=False).order_by("-created_at")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))
        data = [
            {
                "id": str(t.id),
                "title": t.title,
                "body": t.body,
                "is_resolved": t.is_resolved,
                "reply_count": t.replies.count(),
                "created_at": t.created_at.isoformat(),
            }
            for t in qs[:50]
        ]
        return api_response({"threads": data})

    title = (request.data.get("title") or "").strip()
    body = (request.data.get("body") or "").strip()
    if not title or not body:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title and body are required."}, status=400)
    t = DoubtThread.objects.create(author=request.user, title=title, body=body, topic_id=request.data.get("topic_id") or None)
    return api_response({"id": str(t.id), "title": t.title}, status=201)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def thread_replies(request, pk):
    thread = get_object_or_404(DoubtThread, pk=pk, is_hidden=False)
    if request.method == "GET":
        replies = list(thread.replies.order_by("created_at").values("id", "body", "is_accepted_solution", "created_at"))
        return api_response({"thread_id": str(thread.id), "replies": replies})
    body = (request.data.get("body") or "").strip()
    if not body:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "body is required."}, status=400)
    r = DoubtReply.objects.create(thread=thread, author=request.user, body=body)
    return api_response({"id": str(r.id), "body": r.body}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def mark_resolved(request, pk):
    thread = get_object_or_404(DoubtThread, pk=pk, author=request.user)
    thread.is_resolved = True
    thread.save(update_fields=["is_resolved", "updated_at"])
    return api_response({"id": str(thread.id), "is_resolved": True})
