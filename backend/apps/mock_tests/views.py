from datetime import timedelta
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import MockTestTemplate, TestAttempt, TestResult
from .services import start_test_attempt, submit_test_attempt


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_mock_tests(request):
    qs = MockTestTemplate.objects.filter(is_published=True).select_related("exam")
    exam_slug = (request.GET.get("exam_slug") or "").strip().lower()
    if exam_slug:
        qs = qs.filter(exam__slug__iexact=exam_slug)
    items = [
        {
            "id": str(t.id),
            "exam_id": str(t.exam_id),
            "exam_slug": t.exam.slug,
            "exam_name": t.exam.name,
            "title": t.title,
            "test_mode": t.test_mode,
            "duration_minutes": t.duration_minutes,
            "marks_per_correct": str(t.marks_per_correct),
            "negative_marks": str(t.negative_marks),
        }
        for t in qs.order_by("-created_at")
    ]
    return api_response({"mock_tests": items})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def mock_test_leaderboard(request):
    """Tamper-proof server-scored Mock Test Leaderboard (All Time / This Month / This Week).

    Ranks real students strictly by their highest server-verified mock test percentage
    (tie-broken by faster completion time and earlier submission). Zero fake/demo entries.
    """
    period = (request.GET.get("period") or "all_time").strip().lower()
    exam_slug = (request.GET.get("exam_slug") or "").strip().lower()

    qs = TestResult.objects.select_related(
        "attempt__user",
        "attempt__version__template__exam",
    ).filter(attempt__status="submitted")

    now = timezone.now()
    if period == "week":
        qs = qs.filter(attempt__submitted_at__gte=now - timedelta(days=7))
    elif period == "month":
        qs = qs.filter(attempt__submitted_at__gte=now - timedelta(days=30))
    else:
        period = "all_time"

    if exam_slug:
        qs = qs.filter(attempt__version__template__exam__slug__iexact=exam_slug)

    # Aggregate best server-verified attempt per student
    best_by_user: dict[str, dict] = {}
    attempts_by_user: dict[str, int] = {}

    for res in qs:
        att = res.attempt
        uid = str(att.user_id)
        attempts_by_user[uid] = attempts_by_user.get(uid, 0) + 1
        pct = float(res.percentage)
        elapsed_sec = (
            max(1, int((att.submitted_at - att.started_at).total_seconds()))
            if att.submitted_at and att.started_at
            else 999999
        )
        submitted_ts = att.submitted_at.timestamp() if att.submitted_at else 0.0
        candidate = {
            "user_id": uid,
            "name": (att.user.full_name or att.user.email.split("@")[0]).strip(),
            "percentage": round(pct, 2),
            "correct_count": res.correct_count,
            "total_questions": res.total_questions,
            "exam_name": att.version.template.exam.name,
            "elapsed_seconds": elapsed_sec,
            "submitted_ts": submitted_ts,
        }
        prev = best_by_user.get(uid)
        if prev is None or (
            candidate["percentage"],
            -candidate["elapsed_seconds"],
            -candidate["submitted_ts"],
        ) > (
            prev["percentage"],
            -prev["elapsed_seconds"],
            -prev["submitted_ts"],
        ):
            best_by_user[uid] = candidate

    ranked_raw = sorted(
        best_by_user.values(),
        key=lambda x: (-x["percentage"], x["elapsed_seconds"], x["submitted_ts"]),
    )

    leaderboard = []
    my_rank_payload = {
        "ranked": False,
        "rank": None,
        "in_top_10": False,
        "percentage": None,
        "attempts_count": 0,
    }
    current_uid = str(request.user.id)

    for idx, row in enumerate(ranked_raw, start=1):
        entry = {
            "rank": idx,
            "name": row["name"],
            "initials": "".join(p[0].upper() for p in row["name"].split()[:2]) or "S",
            "percentage": row["percentage"],
            "score_label": f"{int(round(row['percentage']))}%",
            "correct_count": row["correct_count"],
            "total_questions": row["total_questions"],
            "exam_name": row["exam_name"],
            "attempts_count": attempts_by_user.get(row["user_id"], 1),
            "is_me": row["user_id"] == current_uid,
        }
        if idx <= 50:
            leaderboard.append(entry)
        if row["user_id"] == current_uid:
            my_rank_payload = {
                "ranked": True,
                "rank": idx,
                "in_top_10": idx <= 10,
                "percentage": row["percentage"],
                "score_label": f"{int(round(row['percentage']))}%",
                "attempts_count": attempts_by_user.get(row["user_id"], 1),
            }

    return api_response(
        {
            "period": period,
            "exam_slug": exam_slug,
            "total_ranked": len(ranked_raw),
            "top_three": leaderboard[:3],
            "entries": leaderboard[3:],
            "all_entries": leaderboard,
            "my_rank": my_rank_payload,
        }
    )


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
