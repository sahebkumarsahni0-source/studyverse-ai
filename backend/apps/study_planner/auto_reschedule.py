"""1-Tap Auto-Reschedule Missed Study Tasks to Tomorrow (Adaptive AI Study Planner)."""
from __future__ import annotations

from datetime import date, timedelta
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import StudyTask


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def auto_reschedule_missed_tasks_view(request):
    today = date.today()
    tomorrow = today + timedelta(days=1)
    missed = StudyTask.objects.filter(
        plan__user=request.user,
        is_completed=False,
        scheduled_date__lt=today,
    )
    count = missed.update(scheduled_date=tomorrow)
    return api_response(
        {
            "rescheduled_count": count,
            "new_date": tomorrow.isoformat(),
            "message": (
                f"{count} chhoota hua study task kal ({tomorrow.isoformat()}) ke timetable me adjust ho gaya!"
                if count
                else "Aapka koi bhi task missed nahi hai — sab on-track hai!"
            ),
        }
    )
