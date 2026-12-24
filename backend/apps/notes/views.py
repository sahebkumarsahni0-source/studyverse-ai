from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import Flashcard, FormulaCard, Note


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_notes(request):
    if request.method == "GET":
        qs = Note.objects.filter(owner=request.user).order_by("-updated_at")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(title__icontains=q)
        return api_response({"notes": list(qs.values("id", "title", "body", "topic_id", "sync_version", "updated_at")[:100])})
    title = (request.data.get("title") or "").strip()
    body = (request.data.get("body") or "").strip()
    if not title:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title is required."}, status=400)
    n = Note.objects.create(owner=request.user, title=title, body=body, topic_id=request.data.get("topic_id") or None)
    return api_response({"id": str(n.id), "title": n.title, "sync_version": n.sync_version}, status=201)


@api_view(["PATCH", "DELETE"])
@permission_classes([IsAuthenticated])
def note_detail(request, pk):
    note = get_object_or_404(Note, pk=pk, owner=request.user)
    if request.method == "DELETE":
        note.delete()
        return api_response({"deleted": True})
    if "title" in request.data:
        note.title = (request.data["title"] or "").strip() or note.title
    if "body" in request.data:
        note.body = request.data["body"]
    note.sync_version += 1
    note.save(update_fields=["title", "body", "sync_version", "updated_at"])
    return api_response({"id": str(note.id), "sync_version": note.sync_version})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def formula_cards(request):
    qs = FormulaCard.objects.select_related("topic").all()
    topic_id = request.GET.get("topic_id")
    if topic_id:
        qs = qs.filter(topic_id=topic_id)
    return api_response({"formulas": list(qs.values("id", "topic_id", "title", "formula_latex", "explanation")[:100])})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def my_flashcards(request):
    if request.method == "GET":
        qs = Flashcard.objects.filter(owner=request.user).order_by("-created_at")
        return api_response({"flashcards": list(qs.values("id", "topic_id", "front_text", "back_text")[:100])})
    front = (request.data.get("front_text") or "").strip()
    back = (request.data.get("back_text") or "").strip()
    if not front or not back:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "front_text and back_text required."}, status=400)
    fc = Flashcard.objects.create(owner=request.user, front_text=front, back_text=back, topic_id=request.data.get("topic_id") or None)
    return api_response({"id": str(fc.id)}, status=201)
