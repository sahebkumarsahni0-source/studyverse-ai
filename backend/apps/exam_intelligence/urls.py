from django.urls import path
from . import views

urlpatterns = [
    # Existing route (preserved)
    path("priorities/", views.topic_priorities, name="exam-intelligence-priorities"),
    # Part D student-facing exam, syllabus & verified question routes
    path("exams/", views.exam_list, name="exam-intel-exams-list"),
    path("exams/<slug:slug>/", views.exam_detail, name="exam-intel-exam-detail"),
    path("exams/<slug:slug>/syllabus/", views.exam_syllabus_tree, name="exam-intel-syllabus"),
    path("exams/<slug:slug>/versions/", views.exam_versions_list, name="exam-intel-versions"),
    path("exams/<slug:slug>/questions/important/", views.important_questions_list, name="exam-intel-important-questions"),
    path("exams/<slug:slug>/questions/pyq/", views.verified_pyq_list, name="exam-intel-verified-pyqs"),
    path("questions/<uuid:pk>/source/", views.question_source_detail, name="exam-intel-question-source"),
    path("notifications/syllabus/", views.syllabus_notifications, name="exam-intel-syllabus-notifications"),
    # Part D admin-only routes
    path("admin/exams/", views.admin_create_exam, name="exam-intel-admin-create-exam"),
    path("admin/syllabus/compare/", views.admin_compare_syllabus, name="exam-intel-admin-compare-syllabus"),
    path("admin/syllabus/<uuid:pk>/approve/", views.admin_approve_syllabus, name="exam-intel-admin-approve-syllabus"),
    path("admin/sources/validate/", views.admin_validate_source, name="exam-intel-admin-validate-source"),
    path("admin/verification-queue/", views.admin_verification_queue, name="exam-intel-admin-verification-queue"),
    path("admin/questions/<uuid:pk>/verify/", views.admin_verify_question, name="exam-intel-admin-verify-question"),
    path("admin/duplicates/scan/", views.admin_scan_duplicates, name="exam-intel-admin-scan-duplicates"),
    path("admin/priorities/recompute/", views.admin_recompute_priority, name="exam-intel-admin-recompute-priority"),
    path("admin/ingestion-jobs/", views.admin_ingestion_jobs, name="exam-intel-admin-ingestion-jobs"),
]
