from django.urls import path
from . import views

urlpatterns = [
    path("", views.my_notifications, name="notifications-list"),
    path("<uuid:pk>/read/", views.mark_read, name="notifications-mark-read"),
    path("preferences/", views.my_preferences, name="notifications-preferences"),
]
