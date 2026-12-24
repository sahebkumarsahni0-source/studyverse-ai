"""Part E: Adaptive Question Selection, Wrong-Answer Root Cause, Explanation & Descriptive Evaluation Engine."""
from __future__ import annotations

from decimal import Decimal
from typing import Any

from django.db import transaction

from apps.personalization.models import ChapterMastery
from apps.question_bank.models import Question, SourceType, VerificationStatus
from .models import TeachingAttempt, TeachingSession

_SOURCE_PRIORITY = {
    SourceType.VERIFIED_PYQ: 1,
    SourceType.OFFICIAL_SAMPLE: 2,
    SourceType.OFFICIAL_QUESTION_BANK: 3,
    SourceType.TEACHER_VERIFIED: 4,
    SourceType.AI_GENERATED: 5,
    SourceType.UNVERIFIED_IMPORTED: 6,
}


def serialize_single_question(q: Question) -> dict[str, Any]:
    """Return ONLY safe student-facing question data (never leaks correct_option_key before answer!)."""
    return {
        "id": str(q.id),
        "topic_id": str(q.topic_id),
        "topic_name": q.topic.name,
        "chapter_name": q.topic.chapter.name,
        "subject_name": q.topic.chapter.subject.name,
        "difficulty": q.difficulty,
        "question_type": q.question_type,
        "prompt_text": q.prompt_text,
        "prompt_text_hi": q.prompt_text_hi,
        "options": q.options_json,
        "marks": str(q.marks) if q.marks is not None else "1.00",
        "source_type": q.source_type,
        "source_type_label": q.get_source_type_display(),
        "verification_status": q.verification_status,
        "exam_year": q.exam_year,
    }


def select_next_question(
    user,
    *,
    exam_slug: str = "",
    topic=None,
    difficulty: str | None = None,
    exclude_ids: list | None = None,
) -> Question | None:
    """Select strictly PUBLISHED, non-outdated question prioritizing Verified Official PYQs over AI practice."""
    qs = Question.objects.filter(
        verification_status=VerificationStatus.PUBLISHED,
        is_outdated=False,
    ).select_related("topic__chapter__subject")

    if exam_slug:
        qs = qs.filter(topic__chapter__subject__stage__version__exam__slug=exam_slug)
    if topic is not None:
        qs = qs.filter(topic=topic)
    if exclude_ids:
        qs = qs.exclude(id__in=exclude_ids)

    candidates = list(qs[:50])
    if not candidates:
        return None

    # Sort by: exact difficulty match first, then verified source priority
    def rank_key(item: Question):
        diff_match = 0 if (difficulty and item.difficulty == difficulty) else 1
        return (_SOURCE_PRIORITY.get(item.source_type, 9), diff_match)

    candidates.sort(key=rank_key)
    return candidates[0]


def classify_wrong_answer_root_cause(
    *,
    is_correct: bool,
    time_taken_seconds: int = 0,
    consecutive_wrong: int = 0,
    subject_name: str = "",
    hint_used: bool = False,
    declared_reason: str = "",
) -> str:
    """Classify wrong answer into exact 7 root-cause categories without permanent weakness declaration."""
    if is_correct:
        return "none"
    allowed = {
        "conceptual_mistake",
        "memory_mistake",
        "calculation_mistake",
        "misreading",
        "guessing",
        "time_management",
        "careless_mistake",
    }
    if declared_reason in allowed:
        return declared_reason
    if time_taken_seconds > 0 and time_taken_seconds < 5:
        return "guessing"
    if time_taken_seconds >= 120:
        return "time_management"
    subj_l = (subject_name or "").lower()
    if any(k in subj_l for k in ("math", "phys", "quant", "reason")):
        return "conceptual_mistake" if consecutive_wrong >= 2 else "calculation_mistake"
    if any(k in subj_l for k in ("hist", "geo", "polity", "gk", "bio")):
        return "memory_mistake"
    if hint_used:
        return "conceptual_mistake"
    return "misreading" if consecutive_wrong == 1 else "conceptual_mistake"


def build_adaptive_explanation(
    question: Question,
    *,
    student_answer: str,
    is_correct: bool,
    level: str = "beginner",
    language: str = "hi",
    root_cause: str = "none",
    consecutive_wrong: int = 0,
) -> dict[str, Any]:
    """Generate structured adaptive teaching explanation tailored to level, language & mistake root cause."""
    correct_key = question.correct_option_key
    base_exp = (question.explanation_hi if language == "hi" and question.explanation_hi else question.explanation) or ""
    if not base_exp:
        base_exp = (
            f"सही उत्तर {correct_key} है। इस प्रश्न के मुख्य concept ({question.topic.name}) को ध्यान से समझें।"
            if language == "hi"
            else f"The correct answer is {correct_key}. Focus on the core concept of {question.topic.name}."
        )

    if is_correct:
        tone = (
            "शाबाश! आपका उत्तर सही है।" if language == "hi" else "Great job! Your answer is correct."
        )
        next_step = (
            "अब इसी topic का थोड़ा कठिन या अगला प्रश्न प्रयास करें।"
            if language == "hi"
            else "Proceed to the next question or a slightly higher difficulty."
        )
    elif consecutive_wrong >= 2:
        tone = (
            f"कोई बात नहीं — लगातार {consecutive_wrong} गलतियों से पता चलता है कि पहले इस concept की जड़ (root cause: {root_cause}) समझना जरूरी है।"
            if language == "hi"
            else f"No worries — {consecutive_wrong} consecutive misses point to root cause '{root_cause}'. Let's rebuild the basics step by step."
        )
        next_step = (
            "अब आपको एक आसान (step-by-step) प्रश्न दिया जाएगा।"
            if language == "hi"
            else "Switching to an easier foundational question next."
        )
    else:
        tone = (
            f"आपका उत्तर ({student_answer}) गलत है (संभावित कारण: {root_cause})।"
            if language == "hi"
            else f"Your answer ({student_answer}) is incorrect (likely cause: {root_cause})."
        )
        next_step = (
            "इस explanation को पढ़कर अगला प्रश्न सावधानी से हल करें।"
            if language == "hi"
            else "Review the solving method below and attempt the next question."
        )

    style_note = {
        "beginner": "आसान भाषा और उदाहरण के साथ" if language == "hi" else "Simple language with everyday analogy",
        "intermediate": "Concept और application पर आधारित" if language == "hi" else "Concept + practical application",
        "advanced": "Exam-level shortcut और nuance के साथ" if language == "hi" else "Exam-level precision and edge cases",
    }.get(level, "Step-by-step explanation")

    return {
        "student_answer": student_answer,
        "correct_answer": correct_key,
        "is_correct": is_correct,
        "explanation_level": level,
        "language": language,
        "root_cause": root_cause,
        "mistake_explanation": tone,
        "correct_solving_method": base_exp,
        "important_concept": f"{question.topic.chapter.subject.name} -> {question.topic.chapter.name} -> {question.topic.name}",
        "style_note": style_note,
        "memory_trick": f"Key hook: remember core rule of {question.topic.name} before picking an option.",
        "suggested_next_practice": next_step,
        "text": f"{tone} {base_exp} [{style_note}]",
    }


def submit_teaching_answer(
    user,
    session: TeachingSession,
    student_answer: str,
    *,
    time_taken_seconds: int = 0,
    hint_used: bool = False,
    declared_reason: str = "",
) -> dict[str, Any]:
    """Evaluate current single question, log immutable TeachingAttempt, adapt difficulty & serve next 1 question."""
    if session.owner_id != user.id:
        raise PermissionError("Forbidden")
    q = session.current_question
    if not q:
        raise ValueError("No active question in this teaching session.")

    ans_norm = (student_answer or "").strip().upper()
    is_correct = ans_norm == str(q.correct_option_key).strip().upper()

    with transaction.atomic():
        session.answered_count += 1
        if is_correct:
            session.correct_count += 1
            session.consecutive_wrong = 0
        else:
            session.consecutive_wrong += 1

        root_cause = classify_wrong_answer_root_cause(
            is_correct=is_correct,
            time_taken_seconds=time_taken_seconds,
            consecutive_wrong=session.consecutive_wrong,
            subject_name=q.topic.chapter.subject.name,
            hint_used=hint_used,
            declared_reason=declared_reason,
        )

        # Adaptive difficulty shift (step down after 2 wrong, step up after 2+ correct streak)
        if session.consecutive_wrong >= 2:
            session.level = "beginner"
            next_diff = "easy"
            outcome = "needs_relearn"
        elif is_correct and session.correct_count >= 2:
            next_diff = "hard" if session.level == "advanced" else "medium"
            outcome = "mastering"
        else:
            next_diff = "easy" if session.level == "beginner" else "medium"
            outcome = "reinforce" if is_correct else "retry_concept"

        explanation = build_adaptive_explanation(
            q,
            student_answer=student_answer,
            is_correct=is_correct,
            level=session.level,
            language=session.language,
            root_cause=root_cause,
            consecutive_wrong=session.consecutive_wrong,
        )

        prev_attempts = TeachingAttempt.objects.filter(session=session, question=q).count()
        attempt = TeachingAttempt.objects.create(
            session=session,
            question=q,
            student_answer=student_answer,
            is_correct=is_correct,
            time_taken_seconds=max(0, int(time_taken_seconds)),
            hint_used=bool(hint_used),
            explanation_viewed=True,
            attempt_number=prev_attempts + 1,
            root_cause=root_cause,
            learning_outcome=outcome,
            explanation_text=explanation["text"],
            mastery_delta_note=(
                "Single wrong answer logged (not marked permanently weak)."
                if (not is_correct and session.consecutive_wrong == 1)
                else f"Outcome: {outcome}"
            ),
        )

        # Safe integration with Part B ChapterMastery (never permanently flags weak from 1 miss)
        cm, _ = ChapterMastery.objects.get_or_create(
            user=user,
            subject_name=q.topic.chapter.subject.name,
            chapter_name=q.topic.chapter.name,
        )
        cm.attempts += 1
        if is_correct:
            cm.correct += 1
        if cm.attempts > 0:
            cm.accuracy_pct = Decimal(str(round((cm.correct / cm.attempts) * 100, 2)))
        if cm.attempts >= 2 and float(cm.accuracy_pct) < 50:
            cm.classification = "weak"
        elif float(cm.accuracy_pct) >= 80:
            cm.classification = "strong"
        cm.save()

        # Select next single question (or complete session)
        exclude_ids = list(session.attempts.values_list("question_id", flat=True))
        if session.answered_count >= session.total_questions:
            session.current_question = None
            session.status = "completed"
            next_q = None
        else:
            next_q = select_next_question(
                user,
                exam_slug=session.exam_slug,
                topic=session.topic,
                difficulty=next_diff,
                exclude_ids=exclude_ids,
            )
            session.current_question = next_q
            if not next_q:
                session.status = "completed"
        session.save()

    return {
        "attempt_id": str(attempt.id),
        "marks_obtained": str(q.marks) if (is_correct and q.marks is not None) else ("1.00" if is_correct else "0.00"),
        "total_marks": str(q.marks) if q.marks is not None else "1.00",
        "explanation": explanation,
        "session_status": session.status,
        "answered_count": session.answered_count,
        "total_questions": session.total_questions,
        "correct_count": session.correct_count,
        "current_level": session.level,
        "next_question": serialize_single_question(next_q) if next_q else None,
    }


def evaluate_descriptive_answer(
    student_text: str,
    expected_keywords: list[str],
    max_marks: float = 10.0,
    *,
    formula_terms: list[str] | None = None,
    ocr_confidence: float | None = None,
) -> dict[str, Any]:
    """Deterministic rubric evaluation for descriptive / handwritten answers. NEVER guesses marks on low OCR confidence."""
    if ocr_confidence is not None and float(ocr_confidence) < 0.75:
        return {
            "needs_ocr_confirmation": True,
            "ocr_confidence": float(ocr_confidence),
            "marks_awarded": None,
            "max_marks": str(round(float(max_marks), 2)),
            "message": "OCR confidence is low — please confirm or edit the extracted text before marking.",
        }

    text_l = (student_text or "").strip().lower()
    if not text_l:
        return {
            "needs_ocr_confirmation": False,
            "marks_awarded": "0.00",
            "max_marks": str(round(float(max_marks), 2)),
            "matched_keywords": [],
            "missing_keywords": list(expected_keywords or []),
            "feedback": "Answer text is empty.",
        }

    kws = [k.strip().lower() for k in (expected_keywords or []) if k.strip()]
    matched = [k for k in kws if k in text_l]
    missing = [k for k in kws if k not in text_l]
    kw_ratio = (len(matched) / len(kws)) if kws else 0.0

    forms = [f.strip().lower() for f in (formula_terms or []) if f.strip()]
    matched_forms = [f for f in forms if f in text_l]
    form_ratio = (len(matched_forms) / len(forms)) if forms else None

    word_count = len(text_l.split())
    completeness_ratio = min(1.0, word_count / 30.0)

    if form_ratio is not None:
        final_ratio = 0.50 * kw_ratio + 0.30 * form_ratio + 0.20 * completeness_ratio
    else:
        final_ratio = 0.75 * kw_ratio + 0.25 * completeness_ratio

    awarded = round(float(max_marks) * final_ratio, 2)
    return {
        "needs_ocr_confirmation": False,
        "marks_awarded": f"{awarded:.2f}",
        "max_marks": f"{float(max_marks):.2f}",
        "matched_keywords": matched,
        "missing_keywords": missing,
        "matched_formulas": matched_forms,
        "word_count": word_count,
        "is_ai_estimate": True,
        "disclaimer": "Automated educational rubric estimate only; not an official examiner mark.",
        "feedback": (
            f"Covered {len(matched)}/{len(kws)} key concepts."
            + (f" Missing: {', '.join(missing[:5])}." if missing else " All expected keywords covered.")
        ),
    }
