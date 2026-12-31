from django.urls import path
from .auth_extras import google_oauth_login, phone_instant_device_login, phone_request_otp
from .views import (
    delete_account_request,
    export_my_data,
    login_view,
    logout_view,
    me_view,
    register_view,
)

urlpatterns = [
    path("register/", register_view, name="accounts-register"),
    path("login/", login_view, name="accounts-login"),
    path("logout/", logout_view, name="accounts-logout"),
    path("me/", me_view, name="accounts-me"),
    path("export/", export_my_data, name="accounts-export"),
    path("delete-request/", delete_account_request, name="accounts-delete-request"),
    path("phone/request-otp/", phone_request_otp, name="accounts-phone-request-otp"),
    path("phone/instant-login/", phone_instant_device_login, name="accounts-phone-instant-login"),
    path("google/", google_oauth_login, name="accounts-google-login"),
]
