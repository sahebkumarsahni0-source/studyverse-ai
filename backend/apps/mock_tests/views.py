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


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_bulk_import_mcqs(request):
    """Admin-only Bulk JSON/CSV MCQ Importer (GitHub/Open-Source Question Banks -> PostgreSQL at ₹0 API cost)."""
    import csv
    import io
    from decimal import Decimal
    from django.utils.text import slugify
    from apps.accounts.models import UserRole
    from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
    from apps.question_bank.models import Question, SourceType, VerificationStatus
    from .models import MockTestQuestion, MockTestTemplate, MockTestVersion

    is_admin = request.user.is_staff or request.user.is_superuser or UserRole.objects.filter(
        user=request.user, role__in=("super_admin", "admin")
    ).exists()
    if not is_admin:
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)

    exam_slug = slugify(str(request.data.get("exam_slug") or "general-practice")) or "general-practice"
    exam_name = str(request.data.get("exam_name") or exam_slug.replace("-", " ").title())[:120]
    subject_name = str(request.data.get("subject_name") or "General Studies").strip()[:120]
    topic_name = str(request.data.get("topic_name") or "Imported Practice Set").strip()[:120]
    publish_mock_title = str(request.data.get("publish_mock_title") or "").strip()[:160]
    mark_verified = bool(request.data.get("mark_verified", False))

    raw_items = request.data.get("questions")
    csv_text = request.data.get("csv_text")
    parsed_rows = []
    if isinstance(raw_items, list):
        parsed_rows = raw_items
    elif isinstance(csv_text, str) and csv_text.strip():
        reader = csv.DictReader(io.StringIO(csv_text.strip()))
        for row in reader:
            parsed_rows.append(
                {
                    "prompt": row.get("prompt") or row.get("question") or "",
                    "prompt_hi": row.get("prompt_hi") or "",
                    "options": [
                        {"key": "A", "text": (row.get("option_a") or row.get("A") or "").strip()},
                        {"key": "B", "text": (row.get("option_b") or row.get("B") or "").strip()},
                        {"key": "C", "text": (row.get("option_c") or row.get("C") or "").strip()},
                        {"key": "D", "text": (row.get("option_d") or row.get("D") or "").strip()},
                    ],
                    "correct": (row.get("correct") or row.get("answer") or "A").strip().upper()[:1],
                    "explanation": (row.get("explanation") or "").strip(),
                    "difficulty": (row.get("difficulty") or "medium").strip().lower(),
                }
            )

    if not parsed_rows:
        return api_response(
            success=False,
            error={"code": "EMPTY_IMPORT", "message": "Provide a non-empty 'questions' JSON list or 'csv_text'."},
            status=400,
        )

    cat, _ = ExamCategory.objects.get_or_create(slug="state-exams", defaults={"name": "State & Central Exams"})
    authority, _ = BoardAuthority.objects.get_or_create(code="SVBANK", defaults={"name": "StudyVerse Question Bank"})
    exam, _ = Exam.objects.get_or_create(slug=exam_slug, defaults={"name": exam_name, "category": cat, "authority": authority})
    cfg, _ = ExamConfigVersion.objects.get_or_create(exam=exam, version_number=1)
    stage, _ = ExamStage.objects.get_or_create(version=cfg, name="Main Stage")
    subject, _ = Subject.objects.get_or_create(stage=stage, name=subject_name)
    chapter, _ = Chapter.objects.get_or_create(subject=subject, name=f"{subject_name} Core")
    topic, _ = Topic.objects.get_or_create(chapter=chapter, name=topic_name)

    existing_prompts = set(
        p.strip().lower() for p in Question.objects.filter(topic=topic).values_list("prompt_text", flat=True)
    )
    created_questions = []
    skipped_duplicates = 0

    for item in parsed_rows[:500]:
        prompt_text = str(item.get("prompt") or item.get("prompt_text") or "").strip()
        if not prompt_text:
            continue
        if prompt_text.lower() in existing_prompts:
            skipped_duplicates += 1
            continue
        opts = item.get("options") or []
        clean_opts = [
            {"key": str(o.get("key") or chr(65 + idx)).upper()[:1], "text": str(o.get("text") or "").strip()}
            for idx, o in enumerate(opts)
            if str(o.get("text") or "").strip()
        ]
        if len(clean_opts) < 2:
            continue
        correct_key = str(item.get("correct") or item.get("correct_option_key") or "A").strip().upper()[:1]
        diff = str(item.get("difficulty") or "medium").lower()
        if diff not in ("easy", "medium", "hard"):
            diff = "medium"

        q = Question.objects.create(
            topic=topic,
            source_type=SourceType.OFFICIAL_QUESTION_BANK if mark_verified else SourceType.UNVERIFIED_IMPORTED,
            verification_status=VerificationStatus.PUBLISHED if mark_verified else VerificationStatus.PENDING_REVIEW,
            difficulty=diff,
            prompt_text=prompt_text,
            prompt_text_hi=str(item.get("prompt_hi") or "").strip(),
            options_json=clean_opts,
            correct_option_key=correct_key,
            explanation=str(item.get("explanation") or "").strip(),
        )
        existing_prompts.add(prompt_text.lower())
        created_questions.append(q)

    published_mock_id = None
    if publish_mock_title and created_questions:
        tpl = MockTestTemplate.objects.create(
            exam=exam,
            title=publish_mock_title,
            test_mode="chapter",
            duration_minutes=max(10, len(created_questions) * 2),
            marks_per_correct=Decimal("1.00"),
            negative_marks=Decimal("0.25"),
            is_published=True,
        )
        frozen = []
        for idx, q in enumerate(created_questions, start=1):
            MockTestQuestion.objects.create(template=tpl, question=q, order=idx)
            frozen.append(
                {
                    "id": str(q.id),
                    "prompt_text": q.prompt_text,
                    "options": q.options_json,
                    "correct_option_key": q.correct_option_key,
                    "explanation": q.explanation,
                }
            )
        MockTestVersion.objects.create(
            template=tpl,
            version_number=1,
            frozen_questions_json=frozen,
            marks_per_correct=tpl.marks_per_correct,
            negative_marks=tpl.negative_marks,
            duration_minutes=tpl.duration_minutes,
        )
        published_mock_id = str(tpl.id)

    return api_response(
        {
            "exam_slug": exam.slug,
            "subject": subject.name,
            "topic": topic.name,
            "imported_count": len(created_questions),
            "skipped_duplicates": skipped_duplicates,
            "published_mock_test_id": published_mock_id,
        },
        status=201,
    )
