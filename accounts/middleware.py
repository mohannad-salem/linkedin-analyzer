from collections.abc import Callable

from allauth.account.internal.flows.login import get_authentication_records
from allauth.mfa.models import Authenticator
from django.contrib import messages
from django.contrib.auth import logout
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.urls import reverse

ADMIN_PREFIX = "/admin/"
ACCOUNT_PREFIX = "/accounts/"


class NoIndexMiddleware:
    """Ask search engines not to list sign-in pages (D-015)."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        if request.path.startswith((ACCOUNT_PREFIX, ADMIN_PREFIX)):
            response["X-Robots-Tag"] = "noindex, nofollow"
        return response


class AdminTwoFactorMiddleware:
    """The admin needs the authenticator step (D-031, D-047).

    A staff user without an authenticator is sent to set one up. A staff user whose session
    did not pass the second step (authenticator code or recovery code) is signed out.
    """

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        if request.path.startswith(ADMIN_PREFIX):
            user = request.user
            if user.is_authenticated and user.is_staff:
                has_totp = Authenticator.objects.filter(
                    user=user, type=Authenticator.Type.TOTP
                ).exists()
                if not has_totp:
                    messages.info(request, "Set up an authenticator app to use the admin area.")
                    return redirect(reverse("mfa_activate_totp"))
                records = get_authentication_records(request, user)
                if not any(r.get("method") == "mfa" for r in records):
                    logout(request)
                    return redirect(reverse("account_login"))
        return self.get_response(request)
