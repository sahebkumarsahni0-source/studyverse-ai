from django.urls import path
from .views import (
    admin_fee_refund_claims_view,
    admin_live_class_enrollments,
    admin_review_fee_refund_claim_view,
    create_razorpay_order,
    fee_refund_status_view,
    list_plans,
    my_subscription_view,
    razorpay_webhook_view,
    submit_fee_refund_claim_view,
)

urlpatterns = [
    path("plans/", list_plans, name="billing-plans"),
    path("my-subscription/", my_subscription_view, name="billing-my-subscription"),
    path("razorpay/create-order/", create_razorpay_order, name="billing-razorpay-create-order"),
    path("razorpay/webhook/", razorpay_webhook_view, name="billing-razorpay-webhook"),
    path("admin/live-class-enrollments/", admin_live_class_enrollments, name="billing-admin-live-enrollments"),
    path("fee-refund/status/", fee_refund_status_view, name="billing-fee-refund-status"),
    path("fee-refund/claim/", submit_fee_refund_claim_view, name="billing-fee-refund-claim"),
    path("admin/fee-refund/claims/", admin_fee_refund_claims_view, name="billing-admin-fee-refund-claims"),
    path("admin/fee-refund/claims/<uuid:claim_id>/review/", admin_review_fee_refund_claim_view, name="billing-admin-fee-refund-review"),
]
