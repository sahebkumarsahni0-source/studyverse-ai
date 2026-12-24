from django.urls import path

from . import views

urlpatterns = [
    path("retrieve/", views.student_retrieve, name="kb-student-retrieve"),
    path("rag-ask/", views.student_rag_ask, name="kb-student-rag-ask"),
    path("admin/overview/", views.admin_overview, name="kb-admin-overview"),
    path("admin/items/", views.admin_items, name="kb-admin-items"),
    path("admin/items/<uuid:pk>/", views.admin_update_item, name="kb-admin-update-item"),
    path("admin/items/<uuid:pk>/check-conflict/", views.admin_check_answer_conflict, name="kb-admin-check-conflict"),
    path("admin/migrations/reembed/", views.admin_start_reembed, name="kb-admin-start-reembed"),
    path("admin/migrations/<uuid:pk>/cutover/", views.admin_cutover_reembed, name="kb-admin-cutover-reembed"),
    path("admin/migrations/<uuid:pk>/rollback/", views.admin_rollback_reembed, name="kb-admin-rollback-reembed"),
    path("admin/pgvector-sql/", views.admin_pgvector_sql, name="kb-admin-pgvector-sql"),
]
