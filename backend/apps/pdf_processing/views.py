from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from .models import PDFDocument, PDFExtractedQuestion, PDFStudyProgress
from .services import approve_and_publish_pdf_question, get_next_pdf_question_for_student


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_list(_request):
    docs = list(
        PDFDocument.objects.values(
            "id", "title", "class_or_level", "subject_name", "total_pages",
            "processed_pages", "failed_pages", "status", "created_at"
        ).order_by("-created_at")[:100]
    )
    return api_response({"documents": docs})


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_extracted_questions(_request):
    rows = PDFExtractedQuestion.objects.select_related("document").filter(
        review_status__in=("pending_preview", "edited", "approved")
    ).order_by("document__created_at", "page_number", "question_index")[:200]
    return api_response({"questions": [
        {"id": str(q.id), "document_id": str(q.document_id), "document_title": q.document.title,
         "page_number": q.page_number, "question_index": q.question_index,
         "question_text": q.question_text, "options": q.options_json,
         "answer_key": q.answer_key, "explanation": q.explanation,
         "is_duplicate": q.is_duplicate, "quality_flags": q.quality_flags,
         "review_status": q.review_status}
        for q in rows
    ]})


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_failed_pages(_request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)
    failed = list(
        doc.pages.filter(status__in=["failed", "ocr_needed"]).values(
            "page_number", "status", "ocr_provider_status", "error_message"
        )
    )
    return api_response({"document_id": str(doc.id), "failed_pages": failed})


@api_view(["POST"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_publish_question(request, pk):
    pq = get_object_or_404(PDFExtractedQuestion, pk=pk)
    try:
        updated = approve_and_publish_pdf_question(
            pq,
            actor=request.user,
            content_origin=request.data.get("content_origin", "teacher_verified"),
            verification_status=request.data.get("verification_status", "source_verified"),
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response({"id": str(updated.id), "review_status": updated.review_status, "knowledge_item_id": str(updated.published_item_id)})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def student_pdf_resume(request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)
    if request.method == "POST":
        progress, _ = PDFStudyProgress.objects.get_or_create(user=request.user, document=doc)
        progress.last_page_number = int(request.data.get("page_number", progress.last_page_number))
        progress.last_question_index = int(request.data.get("question_index", progress.last_question_index))
        progress.completed_count += 1
        progress.save(update_fields=["last_page_number", "last_question_index", "completed_count", "updated_at"])
        return api_response({"saved": True, "last_page": progress.last_page_number, "last_q": progress.last_question_index})
    return api_response(get_next_pdf_question_for_student(request.user, doc))
