from django.urls import path

from . import views

urlpatterns = [
    path("profile/", views.profile_view, name="personalization-profile"),
    path("diagnostic/start/", views.diagnostic_start_view, name="personalization-diagnostic-start"),
    path("diagnostic/<uuid:pk>/answer/", views.diagnostic_answer_view, name="personalization-diagnostic-answer"),
    path("diagnostic/<uuid:pk>/complete/", views.diagnostic_complete_view, name="personalization-diagnostic-complete"),
    path("diagnostic/<uuid:pk>/result/", views.diagnostic_result_view, name="personalization-diagnostic-result"),
    path("mastery/subjects/", views.subject_mastery_view, name="personalization-subject-mastery"),
    path("mastery/chapters/", views.chapter_mastery_view, name="personalization-chapter-mastery"),
    path("learning-speed/", views.learning_speed_view, name="personalization-learning-speed"),
    path("weaknesses/", views.weaknesses_view, name="personalization-weaknesses"),
    path("strengths/", views.strengths_view, name="personalization-strengths"),
    path("recommendations/", views.recommendations_view, name="personalization-recommendations"),
    path("history/", views.progress_history_view, name="personalization-history"),
    path("admin/rules/", views.admin_intelligence_rules_view, name="personalization-admin-rules"),
]
