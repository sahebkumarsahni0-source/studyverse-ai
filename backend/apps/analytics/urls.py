from django.urls import path
from . import views
from .leaderboard_scopes import multi_scope_leaderboard_view

urlpatterns = [
    # Existing routes (preserved)
    path("mastery/", views.my_mastery, name="analytics-my-mastery"),
    path("reports/", views.my_reports, name="analytics-my-reports"),
    # Part F unified dashboard, recommendations, periodic reports & admin health
    path("dashboard/", views.student_dashboard, name="analytics-dashboard"),
    path("recommendations/", views.student_recommendations, name="analytics-recommendations"),
    path("reports/weekly/", views.create_weekly_report, name="analytics-report-weekly"),
    path("reports/monthly/", views.create_monthly_report, name="analytics-report-monthly"),
    path("admin/health/", views.admin_system_health, name="analytics-admin-health"),
    path("leaderboard-scopes/", multi_scope_leaderboard_view, name="analytics-leaderboard-scopes"),
]
