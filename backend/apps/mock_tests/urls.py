from django.urls import path
from .monthly_live import (
    admin_create_monthly_live_test_view,
    admin_monthly_live_registrations_view,
    current_monthly_live_test_view,
    join_monthly_live_test_view,
    register_monthly_live_test_view,
    submit_monthly_live_test_view,
)
from .views import (
    admin_bulk_import_mcqs,
    list_mock_tests,
    mock_test_leaderboard,
    recover_attempt_view,
    start_attempt_view,
    submit_attempt_view,
)

urlpatterns = [
    path("", list_mock_tests, name="mock-tests-list"),
    path("leaderboard/", mock_test_leaderboard, name="mock-tests-leaderboard"),
    path("admin/bulk-import-mcqs/", admin_bulk_import_mcqs, name="mock-tests-admin-bulk-import"),
    path("monthly-live/current/", current_monthly_live_test_view, name="monthly-live-current"),
    path("monthly-live/<uuid:test_id>/register/", register_monthly_live_test_view, name="monthly-live-register"),
    path("monthly-live/<uuid:test_id>/join/", join_monthly_live_test_view, name="monthly-live-join"),
    path("monthly-live/<uuid:test_id>/submit/", submit_monthly_live_test_view, name="monthly-live-submit"),
    path("admin/monthly-live/create/", admin_create_monthly_live_test_view, name="monthly-live-admin-create"),
    path("admin/monthly-live/<uuid:test_id>/registrations/", admin_monthly_live_registrations_view, name="monthly-live-admin-regs"),
    path("<uuid:pk>/start/", start_attempt_view, name="mock-tests-start"),
    path("attempts/<uuid:attempt_id>/recover/", recover_attempt_view, name="mock-tests-recover"),
    path("attempts/<uuid:attempt_id>/submit/", submit_attempt_view, name="mock-tests-submit"),
]
