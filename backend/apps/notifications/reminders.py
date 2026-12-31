"""Smart Syllabus-Scoped Study Reminder Notifications ('Aaiye padhai kijiye!')."""
from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.billing.plans_catalog import get_user_ticket_status
from apps.core.responses import api_response
from apps.personalization.services import get_or_create_profile


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def study_reminders_view(request):
    """Generate personalized, syllabus-scoped Hinglish study nudges for in-app & push notifications."""
    profile = get_or_create_profile(request.user)
    ticket_status = get_user_ticket_status(request.user)
    exam_label = (profile.class_or_board or profile.selected_exam or "apne exam").replace("-", " ").title()
    subjects = profile.selected_subjects_json or []
    first_sub = subjects[0] if subjects else "aaj ke important topic"
    name = (request.user.full_name or "Student").split()[0]

    reminders = [
        {
            "id": "daily-study-nudge",
            "title": f"📚 Aaiye padhai kijiye, {name}!",
            "body": f"Aapke {exam_label} ke '{first_sub}' ka aaj ka target ready hai. 15 minute AI Teacher ke saath revise karein!",
            "action_screen": "ai",
            "priority": "high",
        },
        {
            "id": "mock-rank-nudge",
            "title": "🏆 Leaderboard me Rank 1 banne ka mauka!",
            "body": f"{exam_label} ka quick Mock Test dein aur apna real All-India Rank check karein.",
            "action_screen": "practice",
            "priority": "medium",
        },
    ]

    if ticket_status["upgrade_required"]:
        reminders.insert(
            0,
            {
                "id": "upgrade-nudge",
                "title": "⚡ Aaj ka Free AI Quota Poora Hua!",
                "body": "Sirf ₹99/month Starter Plan lekar roz bina rukawat AI Teacher + Mock Tests unlock karein.",
                "action_screen": "subscription",
                "priority": "urgent",
            },
        )

    return api_response(
        {
            "reminders": reminders,
            "ai_tickets_remaining": ticket_status["daily_ai_tickets_remaining"],
            "plan_name": ticket_status["plan_name"],
        }
    )
