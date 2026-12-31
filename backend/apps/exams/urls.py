from django.urls import path
from .views import all_india_catalog, exam_subjects_view, exam_syllabus, list_categories, list_exams

urlpatterns = [
    path("categories/", list_categories, name="exams-categories"),
    path("catalog/", all_india_catalog, name="exams-all-india-catalog"),
    path("catalog/subjects/", exam_subjects_view, name="exams-catalog-subjects"),
    path("", list_exams, name="exams-list"),
    path("<slug:slug>/syllabus/", exam_syllabus, name="exams-syllabus"),
]
