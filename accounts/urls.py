"""Sign-in URLs. Only the code flow and the authenticator step exist: no sign-up, no
passwords, no email changes (D-013, D-031)."""

from allauth.account import urls as account_urls
from django.urls import URLPattern, include, path
from django.views.generic import RedirectView

KEEP = {
    "account_logout",
    "account_request_login_code",
    "account_confirm_login_code",
    "account_reauthenticate",
    "account_request_reauthentication_code",
    "account_confirm_reauthentication_code",
}

urlpatterns: list[URLPattern | object] = [
    # The one front door is the "send me a code" page.
    path(
        "login/",
        RedirectView.as_view(pattern_name="account_request_login_code", query_string=True),
        name="account_login",
    ),
]
urlpatterns += [p for p in account_urls.urlpatterns if getattr(p, "name", None) in KEEP]
urlpatterns += [path("2fa/", include("allauth.mfa.urls"))]
