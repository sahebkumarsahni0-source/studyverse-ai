from django.urls import path
from .views import create_razorpay_order, list_plans, my_subscription_view, razorpay_webhook_view

urlpatterns = [
    path("plans/", list_plans, name="billing-plans"),
    path("my-subscription/", my_subscription_view, name="billing-my-subscription"),
    path("razorpay/create-order/", create_razorpay_order, name="billing-razorpay-create-order"),
    path("razorpay/webhook/", razorpay_webhook_view, name="billing-razorpay-webhook"),
]
