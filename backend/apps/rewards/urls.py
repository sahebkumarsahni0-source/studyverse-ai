from django.urls import path
from . import views
from .achievements import student_achievements_view

urlpatterns = [
    path("wallet/", views.my_wallet, name="rewards-wallet"),
    path("referral/dashboard/", views.referral_dashboard, name="rewards-referral-dashboard"),
    path("referral/apply/", views.apply_referral_view, name="rewards-referral-apply"),
    path("referral/withdraw/", views.withdraw_view, name="rewards-referral-withdraw"),
    path("admin/referrals/<uuid:pk>/qualify/", views.admin_qualify_referral_view, name="rewards-admin-qualify"),
    path("admin/withdrawals/<uuid:pk>/process/", views.admin_process_withdrawal_view, name="rewards-admin-withdraw"),
    path("achievements/", student_achievements_view, name="rewards-achievements"),
]
