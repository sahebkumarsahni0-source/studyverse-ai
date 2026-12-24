"""Autonomous AI Topper Coach — personalized curriculum lessons & AI-generated practice.

Rules enforced:
- Uses the student's saved StudentLearningProfile (class_or_board, selected_exam, selected_subjects).
- Never fabricates demo questions when no live AI provider key is configured.
- Keeps AI-generated practice strictly separated from official PYQs with explicit provenance labels.
- Never leaks correct answers before the student submits an answer (server-side cache scoped to user).
- Automatically updates real SubjectMastery & StudentProgressHistory on every practice answer.
"""
from __future__ import annotations

import json
import re
import uuid
from decimal import Decimal
from typing import Any

from django.core.cache import cache

from apps.ai_core.router import get_candidate_providers, route_ai_request
from apps.ai_core.unified_engine import answer_question_unified
from apps.notes.models import Note
from apps.personalization.models import StudentProgressHistory, SubjectMastery
from apps.personalization.services import get_or_create_profile
from apps.study_planner.models import RevisionSchedule, StudyPlan

QUIZ_CACHE_TTL_SECONDS = 3600
AI_PRACTICE_SOURCE_LABEL = "AI-Generated Practice (Not Official PYQ)"


def _has_live_ai_provider() -> tuple[bool, str]:
    """Checks if at least one active AI LLM provider has an implemented adapter and active secret."""
    candidates = get_candidate_providers("ai_llm")
    for cfg in candidates:
        if cfg.provider.adapter_implemented and cfg.secrets.filter(is_active=True).exists():
            return True, cfg.provider.slug
    return False, ""


def get_coach_overview(user) -> dict[str, Any]:
    """Builds the student's autonomous AI Topper Coach dashboard state."""
    profile = get_or_create_profile(user)
    ai_ready, active_provider = _has_live_ai_provider()

    subjects = list(profile.selected_subjects_json or [])
    mastery_qs = SubjectMastery.objects.filter(user=user).order_by("accuracy_pct", "subject_name")
    mastery_rows = [
        {
            "subject_name": m.subject_name,
            "attempts": m.attempts,
            "correct": m.correct,
            "accuracy_pct": float(m.accuracy_pct),
            "classification": m.classification,
        }
        for m in mastery_qs[:12]
    ]
    weak_subjects = [m["subject_name"] for m in mastery_rows if m["classification"] == "weak" or m["accuracy_pct"] < 60.0]

    latest_plan = StudyPlan.objects.filter(user=user).order_by("-created_at").first()
    plan_summary = None
    if latest_plan:
        total_t = latest_plan.tasks.count()
        done_t = latest_plan.tasks.filter(status="completed").count()
        plan_summary = {
            "id": str(latest_plan.id),
            "title": latest_plan.title,
            "total_tasks": total_t,
            "completed_tasks": done_t,
        }

    due_revisions = RevisionSchedule.objects.filter(user=user).exclude(status="completed").count()

    has_profile = bool((profile.class_or_board or "").strip() or (profile.selected_exam or "").strip())
    focus_subject = weak_subjects[0] if weak_subjects else (subjects[0] if subjects else "General Studies")

    if not has_profile:
        next_step = {
            "action": "complete_profile",
            "title": "Apni Class / Board aur Target Exam set karein",
            "description": "Ek baar apni class (jaise Class 10 - Bihar Board) aur subjects choose karein taaki AI Coach aapke hisaab se padha sake.",
        }
    elif weak_subjects:
        next_step = {
            "action": "study_weak_subject",
            "subject": weak_subjects[0],
            "title": f"Weak Subject improve karein: {weak_subjects[0]}",
            "description": f"AI Coach se {weak_subjects[0]} ka basic lesson padhein aur 5 practice questions solve karein.",
        }
    else:
        next_step = {
            "action": "start_lesson",
            "subject": focus_subject,
            "title": f"Aaj ka Topper Session shuru karein: {focus_subject}",
            "description": f"{profile.class_or_board or profile.selected_exam} ke liye AI Teacher se lesson padhein aur practice quiz dein.",
        }

    return {
        "profile": {
            "class_or_board": profile.class_or_board,
            "selected_exam": profile.selected_exam,
            "selected_subjects": subjects,
            "daily_study_minutes": profile.daily_study_minutes,
            "exam_date": str(profile.exam_date) if profile.exam_date else None,
            "is_complete": has_profile,
        },
        "ai_provider_ready": ai_ready,
        "active_ai_provider": active_provider or None,
        "recommended_subject": focus_subject,
        "next_step": next_step,
        "subject_mastery": mastery_rows,
        "weak_subjects": weak_subjects,
        "due_revisions_count": due_revisions,
        "today_plan": plan_summary,
    }


def generate_personalized_lesson(
    user,
    *,
    subject: str = "",
    chapter: str = "",
    topic: str = "",
    language: str = "hi",
    level: str = "beginner",
    save_to_notes: bool = False,
) -> dict[str, Any]:
    """Generates a structured, personalized lesson using student's Class/Board/Exam + AI + Live Search."""
    profile = get_or_create_profile(user)
    subjects = list(profile.selected_subjects_json or [])
    chosen_subject = (subject or "").strip() or (subjects[0] if subjects else "Core Subject")
    goal = " · ".join(x for x in [profile.class_or_board, profile.selected_exam] if x) or "General Student"
    focus_topic = (topic or chapter or "Important Exam Concepts").strip()

    lang_instruction = (
        "Simple Hindi / Hinglish mein samjhao jaise ek friendly topper teacher samjhata hai."
        if language == "hi"
        else "Explain clearly in simple English like a friendly topper teacher."
    )
    prompt = (
        f"Student Profile: {goal}. Subject: {chosen_subject}. Chapter/Topic: {focus_topic}. Level: {level}.\n"
        f"{lang_instruction}\n"
        "Structure your lesson strictly in these 5 short sections:\n"
        "1. Simple Explanation (Basic se)\n"
        "2. Key Formulas / Facts / Dates to Remember\n"
        "3. Real-Life Example\n"
        "4. Top 3 Exam-Focused Short Questions & Answers\n"
        "5. Common Mistake to Avoid in Exam\n"
    )

    unified = answer_question_unified(
        user,
        prompt,
        language=language,
        level=level,
        allow_live_search=True,
        use_rag=True,
    )

    saved_note_id = None
    if save_to_notes and unified.get("answer"):
        note = Note.objects.create(
            owner=user,
            title=f"{chosen_subject}: {focus_topic}"[:180],
            body=unified["answer"],
        )
        saved_note_id = str(note.id)

    return {
        "goal": goal,
        "subject": chosen_subject,
        "topic": focus_topic,
        "language": language,
        "level": level,
        "lesson_text": unified.get("answer", ""),
        "citations": unified.get("citations", []),
        "model_name": unified.get("model_name", "mock-local-adapter"),
        "is_simulated": bool(unified.get("is_simulated", True)),
        "source_label": "AI-Generated Lesson (Verify with official textbook/syllabus)",
        "saved_note_id": saved_note_id,
    }


def _extract_json_array(raw_text: str) -> list[dict[str, Any]]:
    """Extracts a JSON list of MCQ objects from an LLM response safely."""
    if not raw_text:
        return []
    text = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*(\[[\s\S]*?\])\s*```", text, re.IGNORECASE)
    if fence_match:
        text = fence_match.group(1)
    else:
        bracket_match = re.search(r"\[[\s\S]*\]", text)
        if bracket_match:
            text = bracket_match.group(0)
    try:
        parsed = json.loads(text)
    except (ValueError, TypeError):
        return []
    if not isinstance(parsed, list):
        return []

    cleaned: list[dict[str, Any]] = []
    for item in parsed:
        if not isinstance(item, dict):
            continue
        q_text = str(item.get("prompt") or item.get("question") or "").strip()
        raw_opts = item.get("options")
        correct_key = str(item.get("correct_key") or item.get("answer") or "").strip().upper()
        explanation = str(item.get("explanation") or "").strip()
        hint = str(item.get("hint") or "").strip()

        opts: list[dict[str, str]] = []
        if isinstance(raw_opts, dict):
            for k, v in raw_opts.items():
                opts.append({"key": str(k).strip().upper(), "text": str(v).strip()})
        elif isinstance(raw_opts, list):
            for idx, v in enumerate(raw_opts[:4]):
                if isinstance(v, dict):
                    opts.append({
                        "key": str(v.get("key") or chr(65 + idx)).strip().upper(),
                        "text": str(v.get("text") or v.get("label") or "").strip(),
                    })
                else:
                    opts.append({"key": chr(65 + idx), "text": str(v).strip()})

        valid_keys = {o["key"] for o in opts if o["text"]}
        if q_text and len(valid_keys) >= 2 and correct_key in valid_keys:
            cleaned.append({
                "prompt": q_text,
                "options": opts,
                "correct_key": correct_key,
                "explanation": explanation or "Review this concept in your lesson notes.",
                "hint": hint or "Eliminate the clearly wrong options first.",
            })
    return cleaned


def generate_ai_practice_quiz(
    user,
    *,
    subject: str = "",
    topic: str = "",
    count: int = 5,
    language: str = "hi",
    level: str = "beginner",
) -> dict[str, Any]:
    """Generates a live AI practice quiz tailored to the student's Class/Board/Exam.

    Never invents dummy questions when no live AI provider key is configured.
    Never exposes correct_key or explanation before the student submits an answer.
    """
    profile = get_or_create_profile(user)
    subjects = list(profile.selected_subjects_json or [])
    chosen_subject = (subject or "").strip() or (subjects[0] if subjects else "General Studies")
    chosen_topic = (topic or "Important Chapter Concepts").strip()
    goal = " · ".join(x for x in [profile.class_or_board, profile.selected_exam] if x) or "General Student"
    safe_count = max(1, min(10, int(count or 5)))

    lang_label = "Hindi/Hinglish" if language == "hi" else "English"
    prompt = (
        f"Generate exactly {safe_count} multiple-choice practice questions for a student preparing for {goal}, "
        f"Subject: {chosen_subject}, Topic: {chosen_topic}, Difficulty: {level}, Language: {lang_label}.\n"
        "Return ONLY a valid JSON array with no extra commentary. Each item must have:\n"
        '{"prompt":"...","options":[{"key":"A","text":"..."},{"key":"B","text":"..."},{"key":"C","text":"..."},{"key":"D","text":"..."}],"correct_key":"A","hint":"...","explanation":"..."}'
    )

    routed = route_ai_request(
        "important_questions",
        prompt,
        language=language,
        level=level,
        allow_paid_fallback=False,
    )

    if routed.get("is_simulated"):
        return {
            "quiz_id": None,
            "provider_configured": False,
            "is_simulated": True,
            "provider_status": routed.get("provider_status", "NOT_CONFIGURED"),
            "source_type_label": AI_PRACTICE_SOURCE_LABEL,
            "subject": chosen_subject,
            "topic": chosen_topic,
            "questions": [],
            "message": (
                "Live AI Practice questions generate karne ke liye Admin Panel -> Centralized API Manager "
                "mein ek active AI API key (jaise Gemini ya OpenAI) save karein. Koi dummy/fake question nahi dikhaya gaya hai."
            ),
        }

    parsed_questions = _extract_json_array(routed.get("text", ""))
    if not parsed_questions:
        return {
            "quiz_id": None,
            "provider_configured": True,
            "is_simulated": False,
            "provider_status": routed.get("provider_status", "OK"),
            "source_type_label": AI_PRACTICE_SOURCE_LABEL,
            "subject": chosen_subject,
            "topic": chosen_topic,
            "questions": [],
            "message": "AI provider se structured MCQ JSON nahi mila. Dobara try karein ya topic ko thoda specific likhein.",
        }

    quiz_id = str(uuid.uuid4())
    cache_payload = {
        "user_id": str(user.id),
        "subject": chosen_subject,
        "topic": chosen_topic,
        "goal": goal,
        "questions": parsed_questions,
        "answered": {},
    }
    cache.set(f"coach_quiz:{quiz_id}", cache_payload, timeout=QUIZ_CACHE_TTL_SECONDS)

    # Strip correct_key and explanation from client response!
    public_questions = [
        {
            "index": idx,
            "prompt": q["prompt"],
            "options": q["options"],
            "hint": q["hint"],
            "source_type_label": AI_PRACTICE_SOURCE_LABEL,
        }
        for idx, q in enumerate(parsed_questions)
    ]

    return {
        "quiz_id": quiz_id,
        "provider_configured": True,
        "is_simulated": False,
        "provider_status": routed.get("provider_status", "OK"),
        "model_name": routed.get("model_name"),
        "source_type_label": AI_PRACTICE_SOURCE_LABEL,
        "subject": chosen_subject,
        "topic": chosen_topic,
        "total_questions": len(public_questions),
        "questions": public_questions,
    }


def submit_ai_practice_answer(user, quiz_id: str, question_index: int, answer: str) -> dict[str, Any] | None:
    """Checks a student's answer against the server-side quiz cache and updates SubjectMastery."""
    cache_key = f"coach_quiz:{quiz_id}"
    payload = cache.get(cache_key)
    if not payload or payload.get("user_id") != str(user.id):
        return None

    questions = payload.get("questions") or []
    if question_index < 0 or question_index >= len(questions):
        raise ValueError("Invalid question_index.")

    q = questions[question_index]
    student_ans = (answer or "").strip().upper()
    is_correct = student_ans == q["correct_key"]

    answered = dict(payload.get("answered") or {})
    already_answered = str(question_index) in answered
    if not already_answered:
        answered[str(question_index)] = {"answer": student_ans, "is_correct": is_correct}
        payload["answered"] = answered
        cache.set(cache_key, payload, timeout=QUIZ_CACHE_TTL_SECONDS)

        # Update real SubjectMastery so Analytics, Weak Topics & Planner reflect AI practice!
        subject_name = payload.get("subject") or "General Studies"
        mastery, _ = SubjectMastery.objects.get_or_create(
            user=user,
            subject_name=subject_name[:120],
            defaults={"attempts": 0, "correct": 0, "accuracy_pct": Decimal("0.00")},
        )
        mastery.attempts += 1
        if is_correct:
            mastery.correct += 1
        acc = (Decimal(mastery.correct) * Decimal("100") / Decimal(mastery.attempts)).quantize(Decimal("0.01"))
        mastery.accuracy_pct = acc
        if acc < Decimal("50.00"):
            mastery.classification = "weak"
        elif acc >= Decimal("80.00"):
            mastery.classification = "strong"
        else:
            mastery.classification = "developing"
        mastery.save()

        StudentProgressHistory.objects.create(
            user=user,
            event_type="ai_practice_attempt",
            summary=f"AI Practice ({subject_name} - {payload.get('topic')}): {'Correct' if is_correct else 'Incorrect'}",
            snapshot_json={"subject": subject_name, "is_correct": is_correct, "accuracy_pct": float(acc)},
        )

    correct_total = sum(1 for v in answered.values() if v.get("is_correct"))
    total_q = len(questions)
    is_complete = len(answered) >= total_q

    return {
        "quiz_id": quiz_id,
        "question_index": question_index,
        "student_answer": student_ans,
        "is_correct": is_correct,
        "correct_key": q["correct_key"],
        "explanation": q["explanation"],
        "source_type_label": AI_PRACTICE_SOURCE_LABEL,
        "answered_count": len(answered),
        "correct_count": correct_total,
        "total_questions": total_q,
        "is_complete": is_complete,
        "next_index": question_index + 1 if question_index + 1 < total_q else None,
    }
