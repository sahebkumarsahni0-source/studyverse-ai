"""Server-authoritative CBT attempt start & exact Decimal scoring service."""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from django.db import transaction
from django.utils import timezone

from .models import AttemptResponse, MockTestTemplate, MockTestVersion, TestAttempt, TestResult


@transaction.atomic
def start_test_attempt(user, template: MockTestTemplate) -> TestAttempt:
    version = template.versions.order_by("-version_number").first()
    if not version:
        frozen = [
            {
                "question_id": str(item.question_id),
                "prompt_text": item.question.prompt_text,
                "options": item.question.options_json,
                "correct_option_key": item.question.correct_option_key,
            }
            for item in template.items.select_related("question").all()
        ]
        version = MockTestVersion.objects.create(
            template=template,
            version_number=1,
            frozen_questions_json=frozen,
            marks_per_correct=template.marks_per_correct,
            negative_marks=template.negative_marks,
            duration_minutes=template.duration_minutes,
        )
    now = timezone.now()
    return TestAttempt.objects.create(
        user=user,
        version=version,
        started_at=now,
        expires_at=now + timedelta(minutes=version.duration_minutes),
        status="in_progress",
    )


@transaction.atomic
def submit_test_attempt(attempt: TestAttempt, answers: dict[str, str]) -> TestResult:
    if attempt.status != "in_progress":
        raise ValueError("This attempt has already been submitted or expired.")

    now = timezone.now()
    is_expired = now > attempt.expires_at
    version = attempt.version
    questions = version.frozen_questions_json

    correct = 0
    wrong = 0
    unanswered = 0
    for q in questions:
        qid = q["question_id"]
        selected = (answers.get(qid) or "").strip()
        AttemptResponse.objects.update_or_create(
            attempt=attempt,
            question_id_str=qid,
            defaults={"selected_option_key": selected},
        )
        if not selected:
            unanswered += 1
        elif selected == q["correct_option_key"]:
            correct += 1
        else:
            wrong += 1

    total = len(questions)
    raw = (Decimal(correct) * version.marks_per_correct) - (Decimal(wrong) * version.negative_marks)
    max_score = Decimal(total) * version.marks_per_correct
    pct = Decimal("0.00")
    if max_score > 0:
        pct = ((raw / max_score) * Decimal("100")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    attempt.submitted_at = now
    attempt.status = "expired" if is_expired else "submitted"
    attempt.save(update_fields=["submitted_at", "status", "updated_at"])

    return TestResult.objects.create(
        attempt=attempt,
        total_questions=total,
        correct_count=correct,
        wrong_count=wrong,
        unanswered_count=unanswered,
        raw_score=raw.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        max_score=max_score.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
        percentage=pct,
    )
