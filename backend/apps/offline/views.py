"""Offline Revision Vault API (cloud backup for saved notes, photo doubts & wrong MCQs)."""
from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import OfflineRevisionItem

VALID_ITEM_TYPES = {"note", "doubt", "wrong_mcq", "pdf_bookmark"}


def _serialize_item(item: OfflineRevisionItem) -> dict:
    return {
        "id": str(item.id),
        "item_type": item.item_type,
        "title": item.title,
        "subject": item.subject,
        "content_text": item.content_text,
        "metadata": item.metadata_json or {},
        "is_mastered": item.is_mastered,
        "created_at": item.created_at.isoformat(),
    }


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def offline_vault_list_create_view(request):
    if request.method == "GET":
        item_type = (request.query_params.get("item_type") or "").strip().lower()
        qs = OfflineRevisionItem.objects.filter(user=request.user)
        if item_type in VALID_ITEM_TYPES:
            qs = qs.filter(item_type=item_type)
        items = [_serialize_item(it) for it in qs[:100]]
        return api_response({"items": items, "count": len(items)})

    item_type = (request.data.get("item_type") or "note").strip().lower()
    if item_type not in VALID_ITEM_TYPES:
        item_type = "note"
    title = (request.data.get("title") or "").strip()[:200]
    content_text = (request.data.get("content_text") or "").strip()[:8000]
    subject = (request.data.get("subject") or "").strip()[:80]
    metadata = request.data.get("metadata") if isinstance(request.data.get("metadata"), dict) else {}

    if not title or not content_text:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "title and content_text are required."},
            status=400,
        )

    item = OfflineRevisionItem.objects.create(
        user=request.user,
        item_type=item_type,
        title=title,
        subject=subject,
        content_text=content_text,
        metadata_json=metadata,
    )
    return api_response({"item": _serialize_item(item)}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def offline_vault_toggle_mastered_view(request, item_id):
    item = get_object_or_404(OfflineRevisionItem, pk=item_id, user=request.user)
    item.is_mastered = not item.is_mastered
    item.save(update_fields=["is_mastered", "updated_at"])
    return api_response({"item": _serialize_item(item)})


@api_view(["POST", "DELETE"])
@permission_classes([IsAuthenticated])
def offline_vault_delete_view(request, item_id):
    item = get_object_or_404(OfflineRevisionItem, pk=item_id, user=request.user)
    item.delete()
    return api_response({"deleted": True, "id": str(item_id)})
