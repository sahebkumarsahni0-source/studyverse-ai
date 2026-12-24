from django.urls import path
from .views import (
    activate_student_profile,
    admin_list_documents,
    admin_list_sources,
    admin_review_candidate,
    admin_stats,
    admin_toggle_source,
    my_filtered_content,
    student_profiles_view,
)

urlpatterns = [
    path("sources/", admin_list_sources, name="ingestion-sources"),
    path("sources/<uuid:pk>/toggle/", admin_toggle_source, name="ingestion-source-toggle"),
    path("documents/", admin_list_documents, name="ingestion-documents"),
    path("stats/", admin_stats, name="ingestion-stats"),
    path("candidates/<uuid:pk>/review/", admin_review_candidate, name="ingestion-candidate-review"),
    path("profiles/", student_profiles_view, name="ingestion-student-profiles"),
    path("profiles/<uuid:pk>/activate/", activate_student_profile, name="ingestion-student-profile-activate"),
    path("my-content/", my_filtered_content, name="ingestion-my-content"),
]
