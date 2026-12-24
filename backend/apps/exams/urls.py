from django.urls import path
from .views import exam_syllabus, list_categories, list_exams

urlpatterns = [
    path("categories/", list_categories, name="exams-categories"),
    path("", list_exams, name="exams-list"),
    path("<slug:slug>/syllabus/", exam_syllabus, name="exams-syllabus"),
]
