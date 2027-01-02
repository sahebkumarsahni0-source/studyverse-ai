from django.urls import path
from .views import (
    admin_support_config_view,
    admin_support_ticket_reply_view,
    admin_support_tickets_list_view,
    student_support_tickets_view,
    support_config_view,
)

urlpatterns = [
    path("config/", support_config_view, name="support-config"),
    path("tickets/", student_support_tickets_view, name="support-tickets"),
    path("admin/config/", admin_support_config_view, name="support-admin-config"),
    path("admin/tickets/", admin_support_tickets_list_view, name="support-admin-tickets"),
    path("admin/tickets/<uuid:ticket_id>/reply/", admin_support_ticket_reply_view, name="support-admin-ticket-reply"),
]
