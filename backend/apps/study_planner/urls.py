from django.urls import path
from . import views
from .auto_reschedule import auto_reschedule_missed_tasks_view

urlpatterns = [
    # Existing routes (preserved)
    path("plans/", views.my_plans, name="study-planner-plans"),
    path("plans/<uuid:pk>/tasks/", views.add_task, name="study-planner-add-task"),
    path("tasks/<uuid:pk>/toggle/", views.toggle_task, name="study-planner-toggle-task"),
    path("revisions/", views.revision_due, name="study-planner-revisions"),
    # Part C adaptive planner routes
    path("today/", views.today_plan, name="study-planner-today"),
    path("weekly/", views.weekly_plan, name="study-planner-weekly"),
    path("monthly/", views.monthly_plan, name="study-planner-monthly"),
    path("generate/", views.generate_plan_view, name="study-planner-generate"),
    path("tasks/", views.list_tasks, name="study-planner-tasks-list"),
    path("tasks/<uuid:pk>/start/", views.start_task, name="study-planner-task-start"),
    path("tasks/<uuid:pk>/complete/", views.complete_task, name="study-planner-task-complete"),
    path("tasks/<uuid:pk>/skip/", views.skip_task, name="study-planner-task-skip"),
    path("tasks/<uuid:pk>/reschedule/", views.reschedule_task, name="study-planner-task-reschedule"),
    # Part C spaced-repetition revision routes
    path("revisions/due/", views.revisions_due_list, name="study-planner-revisions-due"),
    path("revisions/history/", views.revisions_history, name="study-planner-revisions-history"),
    path("revisions/schedule/", views.schedule_revision_view, name="study-planner-revisions-schedule"),
    path("revisions/<uuid:pk>/complete/", views.complete_revision_view, name="study-planner-revisions-complete"),
    # Part C progress & admin config
    path("progress/", views.planner_progress, name="study-planner-progress"),
    path("admin/config/", views.admin_planner_config, name="study-planner-admin-config"),
    path("auto-reschedule/", auto_reschedule_missed_tasks_view, name="study-planner-auto-reschedule"),
]
