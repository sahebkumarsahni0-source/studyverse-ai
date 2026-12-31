from django.urls import path
from .views import (
    list_mock_tests,
    mock_test_leaderboard,
    recover_attempt_view,
    start_attempt_view,
    submit_attempt_view,
)

urlpatterns = [
    path("", list_mock_tests, name="mock-tests-list"),
    path("leaderboard/", mock_test_leaderboard, name="mock-tests-leaderboard"),
    path("<uuid:pk>/start/", start_attempt_view, name="mock-tests-start"),
    path("attempts/<uuid:attempt_id>/recover/", recover_attempt_view, name="mock-tests-recover"),
    path("attempts/<uuid:attempt_id>/submit/", submit_attempt_view, name="mock-tests-submit"),
]
