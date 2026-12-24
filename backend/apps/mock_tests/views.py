from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import MockTestTemplate, TestAttempt
from .services import start_test_attempt, submit_test_attempt


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_mock_tests(_request):
    items = list(
        MockTestTemplate.objects.filter(is_published=True).values(
            "id", "exam_id", "title", "test_mode", "duration_minutes", "marks_per_correct", "negative_marks"
        )
    )
    return api_response({"mock_tests": items})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_attempt_view(request, pk):
    template = get_object_or_404(MockTestTemplate, pk=pk, is_published=True)
    attempt = start_test_attempt(request.user, template)
    # Never leak correct_option_key while attempt is active!
    safe_questions = [
        {"question_id": q["question_id"], "prompt_text": q["prompt_text"], "options": q["options"]}
        for q in attempt.version.frozen_questions_json
    ]
    return api_response(
        {
            "attempt_id": str(attempt.id),
            "expires_at": attempt.expires_at.isoformat(),
            "questions": safe_questions,
        },
        status=201,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def recover_attempt_view(request, attempt_id):
    """Part E: interrupted test recovery with server-authoritative remaining seconds."""
    attempt = get_object_or_404(TestAttempt.objects.select_related("version"), pk=attempt_id, user=request.user)
    now = timezone.now()
    remaining_seconds = max(0, int((attempt.expires_at - now).total_seconds()))
    if attempt.status == "in_progress" and remaining_seconds == 0:
        attempt.status = "expired"
        attempt.save(update_fields=["status", "updated_at"])
    saved = {r.question_id_str: r.selected_option_key for r in attempt.responses.all()}
    safe_questions = [
        {"question_id": q["question_id"], "prompt_text": q["prompt_text"], "options": q["options"]}
        for q in attempt.version.frozen_questions_json
    ]
    return api_response(
        {
            "attempt_id": str(attempt.id),
            "status": attempt.status,
            "expires_at": attempt.expires_at.isoformat(),
            "remaining_seconds": remaining_seconds,
            "saved_answers": saved,
            "questions": safe_questions if attempt.status == "in_progress" else [],
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_attempt_view(request, attempt_id):
    attempt = get_object_or_404(TestAttempt, pk=attempt_id, user=request.user)
    answers = request.data.get("answers") or {}
    try:
        result = submit_test_attempt(attempt, answers)
    except ValueError as exc:
        return api_response(success=False, error={"code": "ALREADY_SUBMITTED", "message": str(exc)}, status=400)
    return api_response(
        {
            "attempt_id": str(attempt.id),
            "status": attempt.status,
            "total_questions": result.total_questions,
            "correct_count": result.correct_count,
            "wrong_count": result.wrong_count,
            "unanswered_count": result.unanswered_count,
            "raw_score": str(result.raw_score),
            "max_score": str(result.max_score),
            "percentage": str(result.percentage),
        }
    )
