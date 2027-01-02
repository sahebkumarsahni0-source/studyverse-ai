"""AI Teacher API views (existing ask/conversation preserved + Part E interactive teaching sessions)."""
from __future__ import annotations

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.ai_core.unified_engine import answer_question_unified
from apps.core.responses import api_response
from apps.exams.models import Topic
from apps.billing.plans_catalog import get_user_ticket_status
from apps.personalization.services import get_or_create_profile
from .models import AIConversation, AIMessage, RAGCitation, TeachingSession
from .cost_saver import (
    check_zero_cost_prefilter,
    get_trimmed_history_context,
    lookup_cached_answer,
    store_cached_answer,
)
from .services import (
    evaluate_descriptive_answer,
    select_next_question,
    serialize_single_question,
    submit_teaching_answer,
)


# ── EXISTING ENDPOINTS (PRESERVED) ───────────────────────────────────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def ask_ai_teacher(request):
    prompt = (request.data.get("prompt") or "").strip()
    if not prompt:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "prompt is required."}, status=400)

    # Server-side profit-protected AI Ticket Quota Gate (Free -> Upgrade prompt; Paid -> FUP cap)
    ticket_status = get_user_ticket_status(request.user)
    if ticket_status["upgrade_required"]:
        return api_response(
            success=False,
            data={"ticket_status": ticket_status},
            error={
                "code": "UPGRADE_REQUIRED",
                "message": ticket_status["upgrade_message"] or "Daily AI quota reached. Please upgrade your plan.",
            },
            status=402,
        )
    conv_id = request.data.get("conversation_id")
    if conv_id:
        conv = get_object_or_404(AIConversation, pk=conv_id, owner=request.user)
    else:
        conv = AIConversation.objects.create(
            owner=request.user,
            title=prompt[:80],
            level=request.data.get("level", "beginner"),
            language=request.data.get("language", "hi"),
        )
    AIMessage.objects.create(conversation=conv, role="user", content=prompt)

    explicit_rag = request.data.get("use_rag")
    allow_live_search = bool(request.data.get("allow_live_search", True))

    # Strict Syllabus Isolation: bind student's State + Exam/Board + Class + Subjects
    scope_parts = []
    try:
        prof = get_or_create_profile(request.user)
        if prof.selected_state:
            scope_parts.append(f"State={prof.selected_state}")
        if prof.selected_exam:
            scope_parts.append(f"Exam/Board={prof.selected_exam}")
        if prof.class_or_board:
            scope_parts.append(f"Class/Level={prof.class_or_board}")
        if prof.selected_subjects_json:
            scope_parts.append(f"Subjects={', '.join(str(s) for s in prof.selected_subjects_json[:8])}")
    except Exception:
        pass
    scope_label = " | ".join(scope_parts)

    # COST SAVER #1: Zero-cost Chitchat & Off-Syllabus Pre-Filter (0 API calls)
    prefilter_reply = check_zero_cost_prefilter(prompt, language=conv.language, scope_label=scope_label)
    if prefilter_reply:
        assistant_msg = AIMessage.objects.create(
            conversation=conv,
            role="assistant",
            content=prefilter_reply,
            is_simulated=False,
            model_name="zero-cost-prefilter",
        )
        return api_response(
            {
                "conversation_id": str(conv.id),
                "message_id": str(assistant_msg.id),
                "reply": assistant_msg.content,
                "is_simulated": False,
                "served_from_cache": True,
                "cost_saver_mode": "prefilter",
                "citations": [],
            }
        )

    # COST SAVER #2: Smart Scoped DB Answer Cache (₹0 repeat-question reply)
    cached = lookup_cached_answer(scope_label, conv.language, prompt)
    if cached:
        assistant_msg = AIMessage.objects.create(
            conversation=conv,
            role="assistant",
            content=cached.answer_text,
            is_simulated=False,
            model_name="db-answer-cache",
        )
        return api_response(
            {
                "conversation_id": str(conv.id),
                "message_id": str(assistant_msg.id),
                "reply": assistant_msg.content,
                "is_simulated": False,
                "served_from_cache": True,
                "cost_saver_mode": "db_cache",
                "cache_hit_count": cached.hit_count,
                "citations": [],
            }
        )

    # COST SAVER #3: Last-4-Message History Trimming + Plan Output Token Cap
    max_tokens = int(ticket_status.get("max_output_tokens") or 350)
    history_ctx = get_trimmed_history_context(conv, max_messages=4)
    scoped_prompt = prompt
    if scope_parts:
        scoped_prompt = (
            f"[STRICT STUDENT SYLLABUS SCOPE: {scope_label}. "
            f"Teach ONLY at this exact level/board; NEVER mix unrelated exams. Keep answer concise within ~{max_tokens} tokens.]"
            f"{history_ctx}\nStudent Question: {prompt}"
        )
    elif history_ctx:
        scoped_prompt = f"[Keep answer concise within ~{max_tokens} tokens.]{history_ctx}\nStudent Question: {prompt}"

    unified = answer_question_unified(
        request.user,
        scoped_prompt,
        language=conv.language,
        level=conv.level,
        allow_live_search=allow_live_search,
        use_rag=(explicit_rag is not False),
    )

    assistant_msg = AIMessage.objects.create(
        conversation=conv,
        role="assistant",
        content=unified["answer"],
        is_simulated=unified.get("is_simulated", True),
        model_name=unified.get("model_name", "mock-local-adapter"),
    )
    # Auto-populate Smart DB Answer Cache for future students (strictly scoped)
    if unified.get("answer"):
        store_cached_answer(scope_label, conv.language, prompt, unified["answer"], model_name=assistant_msg.model_name)

    for c in unified.get("citations", []):
        RAGCitation.objects.create(
            message=assistant_msg,
            source_title=c.get("title", ""),
            source_ref=c.get("source_url") or c.get("source_name") or c.get("item_id", ""),
        )
    return api_response(
        {
            "conversation_id": str(conv.id),
            "message_id": str(assistant_msg.id),
            "reply": assistant_msg.content,
            "is_simulated": assistant_msg.is_simulated,
            "served_from_cache": False,
            "grounded": unified.get("grounded", False),
            "verification_status": unified.get("verification_status"),
            "source_priority_used": unified.get("source_priority_used"),
            "conflict_detected": unified.get("conflict_detected", False),
            "live_search_status": unified.get("live_search_status"),
            "builtin_pack_version": unified.get("builtin_pack_version"),
            "citations": unified.get("citations", []),
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_conversation(request, pk):
    # Strict owner-only enforcement
    conv = get_object_or_404(AIConversation, pk=pk, owner=request.user)
    msgs = list(conv.messages.order_by("created_at").values("role", "content", "is_simulated"))
    return api_response({"id": str(conv.id), "title": conv.title, "messages": msgs})


# ── PART E: ONE-QUESTION-AT-A-TIME INTERACTIVE TEACHING ENDPOINTS ────────────

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def start_teaching_session(request):
    exam_slug = (request.data.get("exam_slug") or "").strip()
    topic_id = request.data.get("topic_id")
    topic = get_object_or_404(Topic, pk=topic_id) if topic_id else None
    level = (request.data.get("level") or "beginner").strip().lower()
    if level not in ("beginner", "intermediate", "advanced"):
        level = "beginner"
    language = (request.data.get("language") or "hi").strip().lower()
    total_q = max(1, min(25, int(request.data.get("total_questions") or 5)))

    first_q = select_next_question(
        request.user,
        exam_slug=exam_slug,
        topic=topic,
        difficulty="easy" if level == "beginner" else "medium",
    )
    if not first_q:
        return api_response(
            success=False,
            error={"code": "NO_PUBLISHED_QUESTIONS", "message": "No published syllabus-valid questions available."},
            status=404,
        )
    session = TeachingSession.objects.create(
        owner=request.user,
        exam_slug=exam_slug,
        topic=topic,
        level=level,
        language=language,
        current_question=first_q,
        total_questions=total_q,
    )
    return api_response(
        {
            "session_id": str(session.id),
            "status": session.status,
            "level": session.level,
            "language": session.language,
            "total_questions": session.total_questions,
            "current_question": serialize_single_question(first_q),
        },
        status=201,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_teaching_session(request, pk):
    session = get_object_or_404(TeachingSession.objects.select_related("current_question__topic__chapter__subject"), pk=pk, owner=request.user)
    return api_response(
        {
            "session_id": str(session.id),
            "status": session.status,
            "level": session.level,
            "language": session.language,
            "answered_count": session.answered_count,
            "correct_count": session.correct_count,
            "total_questions": session.total_questions,
            "current_question": serialize_single_question(session.current_question) if session.current_question else None,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def get_session_hint(request, pk):
    session = get_object_or_404(TeachingSession, pk=pk, owner=request.user)
    q = session.current_question
    if not q:
        return api_response(success=False, error={"code": "NO_ACTIVE_QUESTION", "message": "Session has no active question."}, status=400)
    hint = (
        f"संकेत: {q.topic.chapter.name} के '{q.topic.name}' नियम को याद करें।"
        if session.language == "hi"
        else f"Hint: Recall the core concept of '{q.topic.name}' in {q.topic.chapter.name}."
    )
    return api_response({"question_id": str(q.id), "hint": hint})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def answer_session_question(request, pk):
    session = get_object_or_404(TeachingSession, pk=pk, owner=request.user)
    student_answer = str(request.data.get("answer") or "").strip()
    if not student_answer:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "answer is required."}, status=400)
    try:
        result = submit_teaching_answer(
            request.user,
            session,
            student_answer,
            time_taken_seconds=int(request.data.get("time_taken_seconds") or 0),
            hint_used=bool(request.data.get("hint_used", False)),
            declared_reason=(request.data.get("declared_reason") or "").strip(),
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "NO_ACTIVE_QUESTION", "message": str(exc)}, status=400)
    return api_response(result)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def get_session_history(request, pk):
    session = get_object_or_404(TeachingSession, pk=pk, owner=request.user)
    items = [
        {
            "attempt_id": str(a.id),
            "question_id": str(a.question_id),
            "student_answer": a.student_answer,
            "is_correct": a.is_correct,
            "time_taken_seconds": a.time_taken_seconds,
            "hint_used": a.hint_used,
            "attempt_number": a.attempt_number,
            "root_cause": a.root_cause,
            "learning_outcome": a.learning_outcome,
            "mastery_delta_note": a.mastery_delta_note,
            "created_at": a.created_at.isoformat(),
        }
        for a in session.attempts.order_by("created_at")
    ]
    return api_response({"session_id": str(session.id), "history": items})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def evaluate_descriptive_view(request):
    student_text = request.data.get("student_text") or request.data.get("student_answer") or ""
    expected_keywords = request.data.get("expected_keywords") or []
    if not isinstance(expected_keywords, list):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "expected_keywords must be a list."}, status=400)
    max_marks = float(request.data.get("max_marks") or 10.0)
    formula_terms = request.data.get("formula_terms")
    ocr_confidence = request.data.get("ocr_confidence")
    res = evaluate_descriptive_answer(
        student_text,
        expected_keywords,
        max_marks=max_marks,
        formula_terms=formula_terms if isinstance(formula_terms, list) else None,
        ocr_confidence=float(ocr_confidence) if ocr_confidence is not None else None,
    )
    return api_response(res)


# ── Autonomous AI Topper Coach Endpoints ────────────────────────────────────
from .coach import (
    generate_ai_practice_quiz,
    generate_personalized_lesson,
    get_coach_overview,
    submit_ai_practice_answer,
)


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def coach_overview_view(request):
    return api_response(get_coach_overview(request.user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def coach_lesson_view(request):
    data = generate_personalized_lesson(
        request.user,
        subject=(request.data.get("subject") or "").strip(),
        chapter=(request.data.get("chapter") or "").strip(),
        topic=(request.data.get("topic") or "").strip(),
        language=(request.data.get("language") or "hi").strip(),
        level=(request.data.get("level") or "beginner").strip(),
        save_to_notes=bool(request.data.get("save_to_notes", False)),
    )
    return api_response(data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def coach_practice_generate_view(request):
    try:
        count = int(request.data.get("count") or 5)
    except (ValueError, TypeError):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "count must be an integer."}, status=400)
    data = generate_ai_practice_quiz(
        request.user,
        subject=(request.data.get("subject") or "").strip(),
        topic=(request.data.get("topic") or "").strip(),
        count=count,
        language=(request.data.get("language") or "hi").strip(),
        level=(request.data.get("level") or "beginner").strip(),
    )
    return api_response(data)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def coach_practice_answer_view(request, quiz_id):
    try:
        q_idx = int(request.data.get("question_index"))
    except (ValueError, TypeError):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "question_index is required."}, status=400)
    ans = (request.data.get("answer") or "").strip()
    if not ans:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "answer is required."}, status=400)
    try:
        res = submit_ai_practice_answer(request.user, str(quiz_id), q_idx, ans)
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    if res is None:
        return api_response(success=False, error={"code": "NOT_FOUND", "message": "Practice quiz not found or expired."}, status=404)
    return api_response(res)
