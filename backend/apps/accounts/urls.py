from django.urls import path
from .auth_extras import google_oauth_callback, google_oauth_config, google_oauth_login, google_oauth_start, phone_instant_device_login, phone_request_otp, phone_verify_otp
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
    path("phone/verify-otp/", phone_verify_otp, name="accounts-phone-verify-otp"),
    path("phone/instant-login/", phone_instant_device_login, name="accounts-phone-instant-login"),
    path("google/", google_oauth_login, name="accounts-google-login"),
    path("google/config/", google_oauth_config, name="accounts-google-config"),
    path("google/start/", google_oauth_start, name="accounts-google-start"),
    path("google/callback/", google_oauth_callback, name="accounts-google-callback"),
]
