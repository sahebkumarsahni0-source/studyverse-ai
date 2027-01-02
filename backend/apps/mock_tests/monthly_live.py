"""Monthly Live Mega Prize Test + Mandatory 1-Day Advance Registration Form Gate.

Rules enforced strictly server-side:
1. Monthly Live Test runs every month with Admin-configurable cash prizes (default ₹50,000 / ₹25,000 / ₹10,000).
2. Students MUST submit the Exam Registration Form BEFORE `registration_closes_at` (1 day before exam start).
3. ONLY students who filled the registration form see `can_join_live_test=True` and are allowed to call `/join/`.
4. Answers are NEVER sent to the client before submission; scoring & ranking are 100% server-authoritative.
"""
from __future__ import annotations

import re
import uuid
from datetime import timedelta
from decimal import Decimal

from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.dateparse import parse_datetime
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import MonthlyLiveAttempt, MonthlyLiveRegistration, MonthlyLiveTest

INDIAN_PHONE_RE = re.compile(r"^[6-9]\d{9}$")

DEFAULT_MONTHLY_QUESTIONS = [
    {
        "id": "mlq_1",
        "subject": "Polity & Constitution",
        "question": "Bhartiya Samvidhan ke kis Article me 'Right to Equality' (Samanta ka Adhikar) shuru hota hai?",
        "options": {"A": "Article 12", "B": "Article 14", "C": "Article 19", "D": "Article 21"},
        "answer": "B",
    },
    {
        "id": "mlq_2",
        "subject": "General Science",
        "question": "Human body me blood ko purify (filter) karne wala mukhya ang kaun sa hai?",
        "options": {"A": "Heart", "B": "Liver", "C": "Kidney", "D": "Lungs"},
        "answer": "C",
    },
    {
        "id": "mlq_3",
        "subject": "Mathematics",
        "question": "Agar ek vastu ₹800 me kharid kar ₹1000 me bechi jaye, to profit percentage kitna hoga?",
        "options": {"A": "20%", "B": "25%", "C": "15%", "D": "30%"},
        "answer": "B",
    },
    {
        "id": "mlq_4",
        "subject": "Indian History",
        "question": "1917 ka Champaran Satyagraha Bihar me kisne shuru kiya tha?",
        "options": {"A": "Subhas Chandra Bose", "B": "Mahatma Gandhi", "C": "Sardar Patel", "D": "Dr. Rajendra Prasad"},
        "answer": "B",
    },
    {
        "id": "mlq_5",
        "subject": "Geography",
        "question": "Bharat ki sabse lambi nadi (India ke andar bahne wali) kaun si hai?",
        "options": {"A": "Yamuna", "B": "Godavari", "C": "Ganga", "D": "Narmada"},
        "answer": "C",
    },
    {
        "id": "mlq_6",
        "subject": "Reasoning",
        "question": "Number series complete karein: 2, 6, 12, 20, 30, ?",
        "options": {"A": "40", "B": "42", "C": "44", "D": "38"},
        "answer": "B",
    },
    {
        "id": "mlq_7",
        "subject": "General Science",
        "question": "SI unit of Electric Current (Vidyut Dhara) kya hoti hai?",
        "options": {"A": "Volt", "B": "Ohm", "C": "Ampere", "D": "Watt"},
        "answer": "C",
    },
    {
        "id": "mlq_8",
        "subject": "Indian Economy",
        "question": "Reserve Bank of India (RBI) ki sthapna kis varsh hui thi?",
        "options": {"A": "1935", "B": "1947", "C": "1950", "D": "1929"},
        "answer": "A",
    },
    {
        "id": "mlq_9",
        "subject": "Mathematics",
        "question": "15% of 400 + 25% of 200 ka maan kitna hoga?",
        "options": {"A": "100", "B": "110", "C": "120", "D": "90"},
        "answer": "B",
    },
    {
        "id": "mlq_10",
        "subject": "Polity & GK",
        "question": "Bharat ke pehle Rashtrapati (First President of India) kaun the?",
        "options": {"A": "Dr. S. Radhakrishnan", "B": "Pt. Jawaharlal Nehru", "C": "Dr. Rajendra Prasad", "D": "Dr. B.R. Ambedkar"},
        "answer": "C",
    },
]


def _is_admin(user) -> bool:
    from apps.accounts.models import UserRole

    return bool(
        user.is_staff
        or user.is_superuser
        or UserRole.objects.filter(user=user, role__in=("super_admin", "admin", "SUPER_ADMIN", "ADMIN")).exists()
    )


def ensure_current_monthly_live_test() -> MonthlyLiveTest:
    """Return latest active MonthlyLiveTest, auto-creating the current month's mega prize test if none exists."""
    existing = MonthlyLiveTest.objects.filter(is_active=True).order_by("-exam_starts_at").first()
    if existing:
        return existing

    now = timezone.now()
    month_label = now.strftime("%Y-%m")
    month_name = now.strftime("%B %Y")
    # Registration open right now and closes strictly 1 day before exam starts (exam 3 days from now)
    reg_opens = now - timedelta(hours=1)
    reg_closes = now + timedelta(days=2)
    exam_starts = reg_closes + timedelta(days=1)  # 1-day mandatory gap after form closes
    exam_ends = exam_starts + timedelta(hours=2)

    return MonthlyLiveTest.objects.create(
        title=f"{month_name} Monthly Live Mega Prize Test",
        month_label=month_label,
        exam_scope="ALL",
        prize_rank_1_inr=Decimal("50000.00"),
        prize_rank_2_inr=Decimal("25000.00"),
        prize_rank_3_inr=Decimal("10000.00"),
        duration_minutes=20,
        marks_per_correct=Decimal("4.00"),
        negative_marks=Decimal("1.00"),
        registration_opens_at=reg_opens,
        registration_closes_at=reg_closes,
        exam_starts_at=exam_starts,
        exam_ends_at=exam_ends,
        questions_json=DEFAULT_MONTHLY_QUESTIONS,
        is_active=True,
    )


def _serialize_live_test_state(test: MonthlyLiveTest, user) -> dict:
    now = timezone.now()
    reg = MonthlyLiveRegistration.objects.filter(live_test=test, user=user).first()
    attempt = MonthlyLiveAttempt.objects.filter(live_test=test, user=user).first()

    reg_open = test.registration_opens_at <= now <= test.registration_closes_at
    exam_live = test.exam_starts_at <= now <= test.exam_ends_at
    exam_ended = now > test.exam_ends_at
    is_registered = reg is not None
    has_submitted = attempt is not None and attempt.status == "submitted"

    # STRICT GATE: ONLY registered students get `can_join_live_test = True`
    can_register = (not is_registered) and reg_open
    can_join_live_test = is_registered and exam_live and (not has_submitted)

    if has_submitted:
        phase = "submitted"
        phase_message = "Aapne Monthly Live Mega Test submit kar diya hai! Niche apna Live Rank aur Score dekhein."
    elif can_join_live_test:
        phase = "live_ready_to_join"
        phase_message = "Monthly Live Test LIVE hai! Aap registered hain — turant 'Join Live Test' par click karke exam dein."
    elif is_registered and now < test.exam_starts_at:
        phase = "registered_waiting_exam"
        phase_message = "Aapka Exam Form successfully submit ho gaya hai! Exam start hote hi yahi 'Join Live Test' button active ho jayega."
    elif (not is_registered) and reg_open:
        phase = "registration_open"
        phase_message = "Exam se 1 din pehle Registration Form bharna zaroori hai. Form bharne par hi Live Test join karne ka option milega."
    elif (not is_registered) and (not reg_open) and (not exam_ended):
        phase = "registration_closed_unregistered"
        phase_message = "Is mahine ka 1-Day Advance Registration Form band ho chuka hai. Sirf registered students hi Live Test join kar sakte hain."
    else:
        phase = "ended"
        phase_message = "Is mahine ka Monthly Live Test samapt ho chuka hai. Winners leaderboard niche dekhein!"

    # Live Prize Leaderboard (100% real submitted attempts only)
    submitted_attempts = list(
        MonthlyLiveAttempt.objects.select_related("user", "registration")
        .filter(live_test=test, status="submitted")
        .order_by("-score", "time_taken_seconds", "submitted_at")[:25]
    )
    prizes_map = {1: test.prize_rank_1_inr, 2: test.prize_rank_2_inr, 3: test.prize_rank_3_inr}
    leaderboard = []
    my_rank = None
    for idx, att in enumerate(submitted_attempts, start=1):
        if att.user_id == user.id:
            my_rank = idx
        leaderboard.append(
            {
                "rank": idx,
                "student_name": att.registration.full_name or att.user.full_name or "Student",
                "admit_card_no": att.registration.admit_card_no,
                "target_exam": att.registration.target_exam,
                "score": str(att.score),
                "max_score": str(att.max_score),
                "percentage": str(att.percentage),
                "time_taken_seconds": att.time_taken_seconds,
                "prize_inr": str(prizes_map[idx]) if idx in prizes_map else "0.00",
                "is_me": att.user_id == user.id,
            }
        )

    return {
        "live_test": {
            "id": str(test.id),
            "title": test.title,
            "month_label": test.month_label,
            "exam_scope": test.exam_scope,
            "duration_minutes": test.duration_minutes,
            "total_questions": len(test.questions_json or []),
            "marks_per_correct": str(test.marks_per_correct),
            "negative_marks": str(test.negative_marks),
            "prize_rank_1_inr": str(test.prize_rank_1_inr),
            "prize_rank_2_inr": str(test.prize_rank_2_inr),
            "prize_rank_3_inr": str(test.prize_rank_3_inr),
            "registration_opens_at": test.registration_opens_at.isoformat(),
            "registration_closes_at": test.registration_closes_at.isoformat(),
            "exam_starts_at": test.exam_starts_at.isoformat(),
            "exam_ends_at": test.exam_ends_at.isoformat(),
            "total_registered": test.registrations.count(),
        },
        "phase": phase,
        "phase_message": phase_message,
        "is_registered": is_registered,
        "can_register": can_register,
        "can_join_live_test": can_join_live_test,
        "has_submitted": has_submitted,
        "registration": (
            {
                "id": str(reg.id),
                "admit_card_no": reg.admit_card_no,
                "full_name": reg.full_name,
                "phone": reg.phone,
                "target_exam": reg.target_exam,
                "state_district": reg.state_district,
                "registered_at": reg.created_at.isoformat(),
            }
            if reg
            else None
        ),
        "my_result": (
            {
                "score": str(attempt.score),
                "max_score": str(attempt.max_score),
                "percentage": str(attempt.percentage),
                "correct_count": attempt.correct_count,
                "wrong_count": attempt.wrong_count,
                "unanswered_count": attempt.unanswered_count,
                "time_taken_seconds": attempt.time_taken_seconds,
                "rank": my_rank,
            }
            if has_submitted and attempt
            else None
        ),
        "leaderboard": leaderboard,
    }


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def current_monthly_live_test_view(request):
    """Fetch active Monthly Live Mega Prize Test, student's 1-day registration gate status, and live leaderboard."""
    test = ensure_current_monthly_live_test()
    return api_response(_serialize_live_test_state(test, request.user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def register_monthly_live_test_view(request, test_id):
    """Submit mandatory 1-day advance Exam Registration Form to unlock Live Test Join access."""
    test = get_object_or_404(MonthlyLiveTest, id=test_id, is_active=True)
    now = timezone.now()

    if MonthlyLiveRegistration.objects.filter(live_test=test, user=request.user).exists():
        return api_response(
            success=False,
            error={"code": "ALREADY_REGISTERED", "message": "Aap is Monthly Live Test ke liye pehle se registered hain."},
            status=400,
        )

    if now < test.registration_opens_at or now > test.registration_closes_at:
        return api_response(
            success=False,
            error={
                "code": "REGISTRATION_CLOSED",
                "message": "Registration form band ho chuka hai (Exam se 1 din pehle form bharna zaroori hota hai).",
            },
            status=400,
        )

    full_name = str(request.data.get("full_name") or request.user.full_name or "").strip()[:150]
    raw_phone = re.sub(r"\D", "", str(request.data.get("phone") or ""))
    if len(raw_phone) == 12 and raw_phone.startswith("91"):
        raw_phone = raw_phone[2:]
    target_exam = str(request.data.get("target_exam") or "").strip()[:120]
    state_district = str(request.data.get("state_district") or "").strip()[:120]

    if not full_name or not INDIAN_PHONE_RE.match(raw_phone) or not target_exam:
        return api_response(
            success=False,
            error={
                "code": "VALIDATION_ERROR",
                "message": "Poora Naam, sahi 10-digit Mobile Number aur Target Exam bharna zaroori hai.",
            },
            status=400,
        )

    seq = test.registrations.count() + 1
    month_code = re.sub(r"[^0-9]", "", test.month_label)[:6] or timezone.now().strftime("%Y%m")
    admit_no = f"SV{month_code}-{seq:04d}-{uuid.uuid4().hex[:3].upper()}"

    reg = MonthlyLiveRegistration.objects.create(
        live_test=test,
        user=request.user,
        full_name=full_name,
        phone=raw_phone,
        target_exam=target_exam,
        state_district=state_district,
        admit_card_no=admit_no,
    )
    data = _serialize_live_test_state(test, request.user)
    data["message"] = f"Registration successful! Aapka Admit Card No: {reg.admit_card_no}. Exam start hote hi 'Join Live Test' active ho jayega."
    return api_response(data, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def join_monthly_live_test_view(request, test_id):
    """STRICT GATE: Only registered students can join during live exam window; returns questions WITHOUT answer keys."""
    test = get_object_or_404(MonthlyLiveTest, id=test_id, is_active=True)
    reg = MonthlyLiveRegistration.objects.filter(live_test=test, user=request.user).first()
    if not reg:
        return api_response(
            success=False,
            error={
                "code": "REGISTRATION_REQUIRED",
                "message": "Aapne 1-day advance Exam Registration Form nahi bhara hai. Sirf registered students hi Live Test join kar sakte hain.",
            },
            status=403,
        )

    now = timezone.now()
    if now < test.exam_starts_at:
        return api_response(
            success=False,
            error={"code": "EXAM_NOT_LIVE_YET", "message": "Monthly Live Test abhi shuru nahi hua hai. Scheduled time par join karein."},
            status=400,
        )
    if now > test.exam_ends_at:
        return api_response(
            success=False,
            error={"code": "EXAM_ENDED", "message": "Monthly Live Test ka samay samapt ho chuka hai."},
            status=400,
        )

    attempt, created = MonthlyLiveAttempt.objects.get_or_create(
        live_test=test,
        user=request.user,
        defaults={
            "registration": reg,
            "started_at": now,
            "status": "in_progress",
            "total_questions": len(test.questions_json or []),
        },
    )
    if attempt.status == "submitted":
        return api_response(
            success=False,
            error={"code": "ALREADY_SUBMITTED", "message": "Aap ye Monthly Live Test pehle hi submit kar chuke hain."},
            status=400,
        )

    # Sanitize questions: NEVER send answer keys to client
    safe_questions = [
        {
            "id": str(q.get("id") or f"q_{i}"),
            "subject": q.get("subject", "General"),
            "question": q.get("question", ""),
            "options": q.get("options", {}),
        }
        for i, q in enumerate(test.questions_json or [], start=1)
    ]
    return api_response(
        {
            "attempt_id": str(attempt.id),
            "admit_card_no": reg.admit_card_no,
            "title": test.title,
            "duration_minutes": test.duration_minutes,
            "started_at": attempt.started_at.isoformat(),
            "questions": safe_questions,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_monthly_live_test_view(request, test_id):
    """Server-authoritative grading for Monthly Live Mega Prize Test."""
    test = get_object_or_404(MonthlyLiveTest, id=test_id, is_active=True)
    attempt = MonthlyLiveAttempt.objects.filter(live_test=test, user=request.user).first()
    if not attempt:
        return api_response(
            success=False,
            error={"code": "ATTEMPT_NOT_FOUND", "message": "Pehle Live Test join karein."},
            status=400,
        )
    if attempt.status == "submitted":
        return api_response(_serialize_live_test_state(test, request.user))

    submitted_answers = request.data.get("answers") or {}
    if not isinstance(submitted_answers, dict):
        submitted_answers = {}

    questions = test.questions_json or []
    correct = 0
    wrong = 0
    unanswered = 0
    for i, q in enumerate(questions, start=1):
        qid = str(q.get("id") or f"q_{i}")
        chosen = str(submitted_answers.get(qid) or "").strip().upper()
        actual = str(q.get("answer") or "").strip().upper()
        if not chosen:
            unanswered += 1
        elif chosen == actual:
            correct += 1
        else:
            wrong += 1

    total_q = len(questions)
    raw_score = (Decimal(correct) * test.marks_per_correct) - (Decimal(wrong) * test.negative_marks)
    max_score = Decimal(total_q) * test.marks_per_correct
    pct = ((raw_score / max_score) * Decimal("100")).quantize(Decimal("0.01")) if max_score > 0 else Decimal("0.00")
    if pct < 0:
        pct = Decimal("0.00")

    now = timezone.now()
    elapsed = max(1, int((now - attempt.started_at).total_seconds()))

    attempt.answers_json = submitted_answers
    attempt.total_questions = total_q
    attempt.correct_count = correct
    attempt.wrong_count = wrong
    attempt.unanswered_count = unanswered
    attempt.score = raw_score.quantize(Decimal("0.01"))
    attempt.max_score = max_score.quantize(Decimal("0.01"))
    attempt.percentage = pct
    attempt.time_taken_seconds = elapsed
    attempt.submitted_at = now
    attempt.status = "submitted"
    attempt.save()

    return api_response(_serialize_live_test_state(test, request.user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_create_monthly_live_test_view(request):
    """Admin-only: Schedule a new Monthly Live Mega Prize Test with custom cash prizes & 1-day advance form cutoff."""
    if not _is_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)

    now = timezone.now()
    title = str(request.data.get("title") or f"{now.strftime('%B %Y')} Monthly Live Mega Prize Test").strip()[:180]
    month_label = str(request.data.get("month_label") or now.strftime("%Y-%m")).strip()[:32]
    exam_scope = str(request.data.get("exam_scope") or "ALL").strip()[:64]
    p1 = Decimal(str(request.data.get("prize_rank_1_inr") or "50000.00"))
    p2 = Decimal(str(request.data.get("prize_rank_2_inr") or "25000.00"))
    p3 = Decimal(str(request.data.get("prize_rank_3_inr") or "10000.00"))
    duration = int(request.data.get("duration_minutes") or 30)

    exam_starts = parse_datetime(str(request.data.get("exam_starts_at") or "")) or (now + timedelta(days=3))
    exam_ends = parse_datetime(str(request.data.get("exam_ends_at") or "")) or (exam_starts + timedelta(hours=2))
    reg_opens = parse_datetime(str(request.data.get("registration_opens_at") or "")) or now
    reg_closes = parse_datetime(str(request.data.get("registration_closes_at") or "")) or (exam_starts - timedelta(days=1))

    questions = request.data.get("questions") or DEFAULT_MONTHLY_QUESTIONS
    MonthlyLiveTest.objects.filter(is_active=True).update(is_active=False)
    created = MonthlyLiveTest.objects.create(
        title=title,
        month_label=month_label,
        exam_scope=exam_scope,
        prize_rank_1_inr=p1,
        prize_rank_2_inr=p2,
        prize_rank_3_inr=p3,
        duration_minutes=duration,
        registration_opens_at=reg_opens,
        registration_closes_at=reg_closes,
        exam_starts_at=exam_starts,
        exam_ends_at=exam_ends,
        questions_json=questions,
        is_active=True,
    )
    return api_response(
        {
            "id": str(created.id),
            "title": created.title,
            "prize_rank_1_inr": str(created.prize_rank_1_inr),
            "registration_closes_at": created.registration_closes_at.isoformat(),
            "exam_starts_at": created.exam_starts_at.isoformat(),
        },
        status=201,
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_monthly_live_registrations_view(request, test_id):
    """Admin-only: View all registered students and live winners for a Monthly Live Test."""
    if not _is_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    test = get_object_or_404(MonthlyLiveTest, id=test_id)
    regs = MonthlyLiveRegistration.objects.select_related("user").filter(live_test=test)
    return api_response(
        {
            "test_title": test.title,
            "total_registered": regs.count(),
            "registrations": [
                {
                    "admit_card_no": r.admit_card_no,
                    "full_name": r.full_name,
                    "email": r.user.email,
                    "phone": r.phone,
                    "target_exam": r.target_exam,
                    "state_district": r.state_district,
                    "registered_at": r.created_at.isoformat(),
                }
                for r in regs
            ],
        }
    )
