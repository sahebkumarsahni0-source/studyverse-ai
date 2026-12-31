from django.urls import path
from .reminders import study_reminders_view
from . import views

urlpatterns = [
    path("study-reminders/", study_reminders_view, name="notifications-study-reminders"),
    path("", views.my_notifications, name="notifications-list"),
    path("<uuid:pk>/read/", views.mark_read, name="notifications-mark-read"),
    path("preferences/", views.my_preferences, name="notifications-preferences"),
]
