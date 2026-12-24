from django.urls import path
from . import views

urlpatterns = [
    path("courses/", views.courses, name="video-learning-courses"),
]
