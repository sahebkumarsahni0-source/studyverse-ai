"""Part B Student Intelligence, Diagnostic Baseline, Learning Speed & Weakness Services."""
from __future__ import annotations

from collections import Counter, defaultdict
from decimal import Decimal
from typing import Any
from uuid import UUID

from django.db import IntegrityError, transaction
from django.utils import timezone

from .models import (
    ChapterMastery,
    DiagnosticAssessment,
    DiagnosticResponse,
    IntelligenceConfig,
    Recommendation,
    StudentLearningProfile,
    StudentProgressHistory,
    SubjectMastery,
)
from apps.question_bank.models import Question, VerificationStatus

DIFFICULTY_ORDER = ("easy", "medium", "hard")


def get_intelligence_config() -> IntelligenceConfig:
    cfg, _ = IntelligenceConfig.objects.get_or_create(key="default")
    return cfg


def get_or_create_profile(user) -> StudentLearningProfile:
    profile, _ = StudentLearningProfile.objects.get_or_create(user=user)
    return profile


def classify_mastery(attempts: int, correct: int, cfg: IntelligenceConfig) -> tuple[Decimal, str]:
    if attempts <= 0:
        return Decimal("0.00"), "insufficient_data"
    pct = (Decimal(correct) * Decimal("100") / Decimal(attempts)).quantize(Decimal("0.01"))
    # Strict rule: NEVER declare weakness or strength from a single wrong answer
    if attempts < cfg.min_attempts_for_weakness:
        return pct, "insufficient_data"
    if pct < cfg.weakness_accuracy_threshold:
        return pct, "weak"
    if pct >= cfg.strength_accuracy_threshold:
        return pct, "strong"
    return pct, "developing"


def _next_difficulty(current: str, is_correct: bool) -> str:
    idx = DIFFICULTY_ORDER.index(current) if current in DIFFICULTY_ORDER else 1
    if is_correct and idx < len(DIFFICULTY_ORDER) - 1:
        return DIFFICULTY_ORDER[idx + 1]
    if not is_correct and idx > 0:
        return DIFFICULTY_ORDER[idx - 1]
    return DIFFICULTY_ORDER[idx]


def serialize_diagnostic_question(question: Question) -> dict[str, Any]:
    """Return only student-visible question fields; never expose the answer key."""
    return {
        "question_key": str(question.id),
        "prompt_text": question.prompt_text,
        "prompt_text_hi": question.prompt_text_hi,
        "options": question.options_json,
        "subject_name": question.topic.chapter.subject.name,
        "chapter_name": question.topic.chapter.name,
        "topic_name": question.topic.name,
        "difficulty": question.difficulty,
        "question_type": question.question_type,
    }


def get_next_diagnostic_question(assessment: DiagnosticAssessment) -> Question | None:
    qs = Question.objects.filter(
        topic__chapter__subject__stage__version__exam__slug=assessment.exam_slug,
        topic__chapter__subject__stage__version__is_current=True,
        verification_status=VerificationStatus.PUBLISHED,
        is_outdated=False,
        has_conflicting_answer=False,
    ).select_related("topic__chapter__subject__stage__version__exam")
    if assessment.target_subjects_json:
        qs = qs.filter(topic__chapter__subject__name__in=assessment.target_subjects_json)
    answered = []
    for key in assessment.responses.values_list("question_key", flat=True):
        try:
            answered.append(UUID(key))
        except (TypeError, ValueError):
            continue
    qs = qs.exclude(id__in=answered)
    preferred = qs.filter(difficulty=assessment.current_difficulty).order_by("created_at").first()
    return preferred or qs.order_by("created_at").first()


def start_diagnostic_assessment(user, exam_slug: str = "", subjects: list[str] | None = None) -> DiagnosticAssessment:
    profile = get_or_create_profile(user)
    target_subjects = subjects if subjects is not None else (profile.selected_subjects_json or [])
    assessment = DiagnosticAssessment.objects.create(
        user=user,
        exam_slug=exam_slug or profile.selected_exam,
        target_subjects_json=target_subjects,
        current_difficulty="medium",
        status=DiagnosticAssessment.STATUS_IN_PROGRESS,
    )
    return assessment


def submit_diagnostic_answer(user, assessment: DiagnosticAssessment, payload: dict[str, Any]) -> dict[str, Any]:
    """Score answers exclusively on the server using a published question's stored answer key."""
    if assessment.user_id != user.id:
        raise PermissionError("Forbidden")
    if assessment.status != DiagnosticAssessment.STATUS_IN_PROGRESS:
        raise ValueError("Diagnostic assessment is already closed.")

    cfg = get_intelligence_config()
    question_key = str(payload.get("question_key") or "").strip()
    answer = str(payload.get("answer") or "").strip()
    if not question_key or not answer:
        raise ValueError("question_key and answer are required.")
    try:
        question_uuid = UUID(question_key)
    except (TypeError, ValueError) as exc:
        raise ValueError("question_key must identify a published question.") from exc
    question = Question.objects.filter(
        pk=question_uuid,
        topic__chapter__subject__stage__version__exam__slug=assessment.exam_slug,
        topic__chapter__subject__stage__version__is_current=True,
        verification_status=VerificationStatus.PUBLISHED,
        is_outdated=False,
        has_conflicting_answer=False,
    ).select_related("topic__chapter__subject").first()
    if question is None:
        raise ValueError("Question is not part of this published diagnostic exam.")
    if assessment.target_subjects_json and question.topic.chapter.subject.name not in assessment.target_subjects_json:
        raise ValueError("Question is outside the selected diagnostic subjects.")
    if assessment.responses.filter(question_key=str(question.id)).exists():
        raise ValueError("DUPLICATE_ATTEMPT")
    expected_question = get_next_diagnostic_question(assessment)
    if expected_question is None or expected_question.id != question.id:
        raise ValueError("QUESTION_NOT_CURRENT")
    if not any(str((opt.get("key") if isinstance(opt, dict) else "")) == answer for opt in (question.options_json or [])):
        raise ValueError("Answer must match one of the published option keys.")

    is_correct = answer.casefold() == question.correct_option_key.strip().casefold()
    time_taken = max(0, int(payload.get("time_taken_seconds", 0)))
    is_guessed = bool(payload.get("is_guessed", False)) or (time_taken > 0 and time_taken < cfg.guessing_time_seconds)
    error_cat = (payload.get("error_category") or "").strip().lower()
    allowed_errors = {choice for choice, _label in DiagnosticResponse.ERROR_CHOICES if choice}
    if not is_correct and error_cat not in allowed_errors:
        error_cat = "guessing" if is_guessed else "conceptual"

    try:
        with transaction.atomic():
            resp = DiagnosticResponse.objects.create(
                assessment=assessment,
                question_key=str(question.id),
                subject_name=question.topic.chapter.subject.name,
                chapter_name=question.topic.chapter.name,
                difficulty=question.difficulty,
                is_correct=is_correct,
                is_guessed=is_guessed,
                time_taken_seconds=time_taken,
                error_category="" if is_correct else error_cat,
            )
            assessment.current_difficulty = _next_difficulty(assessment.current_difficulty, is_correct)
            assessment.save(update_fields=["current_difficulty", "updated_at"])
    except IntegrityError as exc:
        raise ValueError("DUPLICATE_ATTEMPT") from exc

    target_count = cfg.default_diagnostic_questions
    next_question = None if assessment.responses.count() >= target_count else get_next_diagnostic_question(assessment)
    return {
        "response_id": str(resp.id),
        "question_key": resp.question_key,
        "is_correct": resp.is_correct,
        "is_guessed": resp.is_guessed,
        "error_category": resp.error_category,
        "next_difficulty": assessment.current_difficulty,
        "next_question": serialize_diagnostic_question(next_question) if next_question else None,
        "is_complete": next_question is None,
    }

def complete_diagnostic_assessment(user, assessment: DiagnosticAssessment) -> dict[str, Any]:
    if assessment.user_id != user.id:
        raise PermissionError("Forbidden")
    if assessment.status == DiagnosticAssessment.STATUS_COMPLETED:
        return assessment.report_json

    cfg = get_intelligence_config()
    responses = list(assessment.responses.all())
    total = len(responses)
    if total == 0:
        raise ValueError("Cannot complete an empty diagnostic assessment.")

    total_correct = sum(1 for r in responses if r.is_correct)
    avg_time = sum(r.time_taken_seconds for r in responses) / total
    overall_acc = (Decimal(total_correct) * Decimal("100") / Decimal(total)).quantize(Decimal("0.01"))

    # Group by subject & chapter
    subj_map: dict[str, list[DiagnosticResponse]] = defaultdict(list)
    chap_map: dict[tuple[str, str], list[DiagnosticResponse]] = defaultdict(list)
    error_counts: Counter[str] = Counter()

    for r in responses:
        subj_map[r.subject_name].append(r)
        if r.chapter_name:
            chap_map[(r.subject_name, r.chapter_name)].append(r)
        if not r.is_correct and r.error_category:
            error_counts[r.error_category] += 1

    strong_topics: list[str] = []
    weak_topics: list[str] = []

    with transaction.atomic():
        for subj, items in subj_map.items():
            sm, _ = SubjectMastery.objects.get_or_create(user=user, subject_name=subj)
            sm.attempts += len(items)
            sm.correct += sum(1 for x in items if x.is_correct)
            sm.accuracy_pct, sm.classification = classify_mastery(sm.attempts, sm.correct, cfg)
            sm.save()

        for (subj, chap), items in chap_map.items():
            cm, _ = ChapterMastery.objects.get_or_create(user=user, subject_name=subj, chapter_name=chap)
            total_time_prev = float(cm.avg_time_seconds) * cm.attempts
            new_attempts = cm.attempts + len(items)
            new_correct = cm.correct + sum(1 for x in items if x.is_correct)
            new_avg_time = (total_time_prev + sum(x.time_taken_seconds for x in items)) / new_attempts
            cm.attempts = new_attempts
            cm.correct = new_correct
            cm.avg_time_seconds = Decimal(str(round(new_avg_time, 2)))
            cm.accuracy_pct, cm.classification = classify_mastery(cm.attempts, cm.correct, cfg)
            cm.save()
            label = f"{subj}: {chap}"
            if cm.classification == "weak":
                weak_topics.append(label)
            elif cm.classification == "strong":
                strong_topics.append(label)

        # Learning Speed estimation (kept strictly separate from raw accuracy!)
        guessed_count = sum(1 for r in responses if r.is_guessed)
        speed_score = max(0.0, min(100.0, float(overall_acc) * 0.7 + (30.0 if avg_time <= 45 else 15.0) - guessed_count * 5.0))
        if total < cfg.min_attempts_for_weakness:
            speed_label = "calibrating"
        elif speed_score >= 75:
            speed_label = "fast"
        elif speed_score >= 45:
            speed_label = "steady"
        else:
            speed_label = "careful"

        profile = get_or_create_profile(user)
        profile.journey_stage = "active_learning"
        profile.actual_accuracy_pct = overall_acc
        profile.estimated_learning_speed = speed_label
        profile.learning_speed_score = Decimal(str(round(speed_score, 2)))
        profile.strong_topics_json = strong_topics
        profile.weak_topics_json = weak_topics
        profile.last_learning_activity_at = timezone.now()
        profile.save()

        # Structured Recommendations for Part C Adaptive Study Planner
        for wt in weak_topics:
            Recommendation.objects.create(
                user=user,
                target_type="chapter_practice",
                target_id=wt[:64],
                reason_text=f"Weakness detected in {wt} (below {cfg.weakness_accuracy_threshold}% threshold).",
                priority=1,
                metadata_json={"action": "basic_concept_then_easy_mcq"},
            )
        for st in strong_topics:
            Recommendation.objects.create(
                user=user,
                target_type="chapter_revision",
                target_id=st[:64],
                reason_text=f"Strong grasp in {st} — schedule spaced revision.",
                priority=3,
                metadata_json={"action": "spaced_revision"},
            )

        report = {
            "assessment_id": str(assessment.id),
            "total_questions": total,
            "correct": total_correct,
            "actual_accuracy_pct": str(overall_acc),
            "avg_time_seconds": round(avg_time, 2),
            "guessed_count": guessed_count,
            "estimated_learning_speed": speed_label,
            "learning_speed_score": round(speed_score, 2),
            "error_breakdown": dict(error_counts),
            "weak_topics": weak_topics,
            "strong_topics": strong_topics,
        }
        assessment.status = DiagnosticAssessment.STATUS_COMPLETED
        assessment.completed_at = timezone.now()
        assessment.report_json = report
        assessment.save()

        # Append-only immutable history
        StudentProgressHistory.objects.create(
            user=user,
            event_type="diagnostic_completed",
            summary=f"Completed diagnostic ({total_correct}/{total}, {overall_acc}% accuracy, speed={speed_label}).",
            snapshot_json=report,
        )
        return report


def update_profile_from_activity(user, event_type: str, summary: str, snapshot: dict[str, Any] | None = None) -> StudentProgressHistory:
    profile = get_or_create_profile(user)
    profile.last_learning_activity_at = timezone.now()
    profile.save(update_fields=["last_learning_activity_at", "updated_at"])
    return StudentProgressHistory.objects.create(
        user=user,
        event_type=event_type,
        summary=summary[:255],
        snapshot_json=snapshot or {},
    )
