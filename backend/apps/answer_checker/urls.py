from django.urls import path
from . import views

urlpatterns = [
    path("submissions/", views.submissions, name="answer-checker-submissions"),
    path("submissions/<uuid:pk>/", views.submission_detail, name="answer-checker-detail"),
    path("submissions/<uuid:pk>/evaluate/", views.evaluate_submission, name="answer-checker-evaluate"),
]
