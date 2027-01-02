from django.urls import path
from .english_skills import skills_hub_view, speaking_partner_view
from .photo_doubt import solve_photo_doubt_view
from .views import (
    answer_session_question,
    ask_ai_teacher,
    coach_lesson_view,
    coach_overview_view,
    coach_practice_answer_view,
    coach_practice_generate_view,
    evaluate_descriptive_view,
    get_conversation,
    get_session_hint,
    get_session_history,
    get_teaching_session,
    start_teaching_session,
)

urlpatterns = [
    # Existing routes (preserved)
    path("ask/", ask_ai_teacher, name="ai-teacher-ask"),
    path("photo-doubt/", solve_photo_doubt_view, name="ai-teacher-photo-doubt"),
    path("conversations/<uuid:pk>/", get_conversation, name="ai-teacher-conversation"),
    # Part E interactive teaching & assessment routes
    path("sessions/start/", start_teaching_session, name="ai-teacher-session-start"),
    path("sessions/<uuid:pk>/", get_teaching_session, name="ai-teacher-session-detail"),
    path("sessions/<uuid:pk>/hint/", get_session_hint, name="ai-teacher-session-hint"),
    path("sessions/<uuid:pk>/answer/", answer_session_question, name="ai-teacher-session-answer"),
    path("sessions/<uuid:pk>/history/", get_session_history, name="ai-teacher-session-history"),
    path("evaluate-descriptive/", evaluate_descriptive_view, name="ai-teacher-evaluate-descriptive"),
    # Autonomous AI Topper Coach routes
    path("coach/overview/", coach_overview_view, name="ai-teacher-coach-overview"),
    path("coach/lesson/", coach_lesson_view, name="ai-teacher-coach-lesson"),
    path("coach/practice/generate/", coach_practice_generate_view, name="ai-teacher-coach-practice-generate"),
    path("coach/practice/<uuid:quiz_id>/answer/", coach_practice_answer_view, name="ai-teacher-coach-practice-answer"),
    path("skills/hub/", skills_hub_view, name="ai-teacher-skills-hub"),
    path("skills/speaking-partner/", speaking_partner_view, name="ai-teacher-speaking-partner"),
]
