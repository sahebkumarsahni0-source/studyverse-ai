from django.urls import path
from . import views

urlpatterns = [
    path("student/library/", views.student_scoped_pdf_library, name="pdf-student-library"),
    path("admin/documents/", views.admin_pdf_list, name="pdf-admin-list"),
    path("admin/library-folders/", views.admin_pdf_folders_view, name="pdf-admin-library-folders"),
    path("admin/library-resources/", views.admin_add_pdf_resource_view, name="pdf-admin-add-resource"),
    path("admin/library-resources/<uuid:pk>/", views.admin_delete_pdf_resource_view, name="pdf-admin-delete-resource"),
    path("admin/extracted-questions/", views.admin_pdf_extracted_questions, name="pdf-admin-extracted-questions"),
    path("admin/documents/<uuid:pk>/failed-pages/", views.admin_pdf_failed_pages, name="pdf-admin-failed-pages"),
    path("admin/questions/<uuid:pk>/publish/", views.admin_publish_question, name="pdf-admin-publish-question"),
    path("study/<uuid:pk>/resume/", views.student_pdf_resume, name="pdf-student-resume"),
]
