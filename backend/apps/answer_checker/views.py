from decimal import Decimal

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.ai_teacher.services import evaluate_descriptive_answer
from apps.core.models import StoredFile
from apps.core.responses import api_response
from .models import HandwrittenSubmission, OCRProcessingJob, RubricEvaluation


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def submissions(request):
    if request.method == "GET":
        qs = HandwrittenSubmission.objects.filter(owner=request.user).order_by("-created_at")[:50]
        data = [
            {
                "id": str(s.id),
                "prompt_text": s.prompt_text,
                "status": s.status,
                "ocr_status": s.ocr_job.status if hasattr(s, "ocr_job") else "not_started",
                "evaluations": list(
                    s.evaluations.values("id", "score_awarded", "max_score", "feedback", "is_ai_estimate", "disclaimer", "is_teacher_reviewed")
                ),
            }
            for s in qs
        ]
        return api_response({"submissions": data})

    file_id = request.data.get("file_id")
    if not file_id:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "file_id is required."}, status=400)
    sf = get_object_or_404(StoredFile, pk=file_id, is_private=True)
    sub = HandwrittenSubmission.objects.create(
        owner=request.user,
        file=sf,
        prompt_text=(request.data.get("prompt_text") or "").strip(),
        status="queued",
    )
    OCRProcessingJob.objects.create(submission=sub, status="queued", is_simulated=True)
    return api_response({"id": str(sub.id), "status": sub.status, "ocr_status": "queued"}, status=201)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def submission_detail(request, pk):
    sub = get_object_or_404(HandwrittenSubmission, pk=pk, owner=request.user)
    evals = list(
        RubricEvaluation.objects.filter(submission=sub).values(
            "id", "score_awarded", "max_score", "feedback", "is_ai_estimate", "disclaimer", "is_teacher_reviewed"
        )
    )
    return api_response(
        {
            "id": str(sub.id),
            "prompt_text": sub.prompt_text,
            "status": sub.status,
            "ocr_status": sub.ocr_job.status if hasattr(sub, "ocr_job") else "not_started",
            "extracted_text": sub.ocr_job.extracted_text if hasattr(sub, "ocr_job") else "",
            "evaluations": evals,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def evaluate_submission(request, pk):
    """Connect HandwrittenSubmission + OCRProcessingJob to deterministic rubric evaluation with OCR confidence gate."""
    sub = get_object_or_404(HandwrittenSubmission, pk=pk, owner=request.user)
    ocr_text = (request.data.get("confirmed_text") or (sub.ocr_job.extracted_text if hasattr(sub, "ocr_job") else "") or "").strip()
    expected_keywords = request.data.get("expected_keywords") or []
    if not isinstance(expected_keywords, list):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "expected_keywords must be a list."}, status=400)
    max_marks = float(request.data.get("max_marks") or 10.0)
    ocr_conf_raw = request.data.get("ocr_confidence")
    ocr_conf = float(ocr_conf_raw) if ocr_conf_raw is not None else None

    result = evaluate_descriptive_answer(
        ocr_text,
        expected_keywords,
        max_marks=max_marks,
        formula_terms=request.data.get("formula_terms") if isinstance(request.data.get("formula_terms"), list) else None,
        ocr_confidence=ocr_conf,
    )
    if result.get("needs_ocr_confirmation"):
        sub.status = "needs_ocr_confirmation"
        sub.save(update_fields=["status", "updated_at"])
        return api_response({"submission_id": str(sub.id), **result})

    ev = RubricEvaluation.objects.create(
        submission=sub,
        score_awarded=Decimal(result["marks_awarded"]),
        max_score=Decimal(result["max_marks"]),
        feedback=result["feedback"],
        is_ai_estimate=True,
    )
    if hasattr(sub, "ocr_job"):
        sub.ocr_job.extracted_text = ocr_text
        sub.ocr_job.status = "completed"
        sub.ocr_job.save(update_fields=["extracted_text", "status", "updated_at"])
    sub.status = "evaluated"
    sub.save(update_fields=["status", "updated_at"])
    return api_response(
        {"submission_id": str(sub.id), "evaluation_id": str(ev.id), "status": sub.status, **result},
        status=201,
    )
