"""Sign-in by emailed code, the allowed list and the admin authenticator step (D-013, D-031)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING
from unittest import mock

import pytest
from allauth.mfa.models import Authenticator
from allauth.mfa.recovery_codes.internal.auth import RecoveryCodes
from allauth.mfa.totp.internal.auth import TOTP, format_hotp_value, generate_totp_secret, hotp_value
from django.contrib.auth import get_user_model
from django.core import mail
from django.core.cache import cache
from django.test import Client
from django.urls import reverse

from accounts.models import AllowedEmail

if TYPE_CHECKING:
    from django.test.client import _MonkeyPatchedWSGIResponse

pytestmark = pytest.mark.django_db

User = get_user_model()
NEUTRAL = "If this email is allowed, a code is on its way."


def request_code(client: Client, email: str) -> _MonkeyPatchedWSGIResponse:
    return client.post(reverse("account_request_login_code"), {"email": email}, follow=True)


def sent_code() -> str:
    assert len(mail.outbox) == 1
    found = re.search(r"^(\d{6})$", str(mail.outbox[0].body), re.MULTILINE)
    assert found, mail.outbox[0].body
    return found.group(1)


def confirm(client: Client, code: str) -> _MonkeyPatchedWSGIResponse:
    return client.post(reverse("account_confirm_login_code"), {"code": code}, follow=True)


def totp_now(secret: str) -> str:
    return format_hotp_value(hotp_value(secret, int(time.time() // 30)))


@pytest.fixture(autouse=True)
def fresh_cache() -> None:
    cache.clear()  # allauth's rate limits live in the cache


@pytest.fixture
def allowed() -> str:
    AllowedEmail.objects.create(email="Me@Example.com")
    return "me@example.com"


# Criterion 1: 6-digit codes, same neutral message for every email.
def test_allowed_email_gets_a_six_digit_code(client: Client, allowed: str) -> None:
    response = request_code(client, allowed)
    assert NEUTRAL in response.content.decode()
    assert re.fullmatch(r"\d{6}", sent_code())


def test_email_match_ignores_case(client: Client, allowed: str) -> None:
    request_code(client, "ME@EXAMPLE.COM")
    assert len(mail.outbox) == 1


def test_unlisted_email_gets_no_email_and_the_same_page(client: Client, allowed: str) -> None:
    listed = request_code(client, allowed)
    mail.outbox.clear()
    other = Client()
    unlisted = request_code(other, "stranger@example.com")
    assert mail.outbox == []
    assert not User.objects.filter(email="stranger@example.com").exists()
    assert NEUTRAL in unlisted.content.decode()
    assert listed.redirect_chain[-1][0] == unlisted.redirect_chain[-1][0]
    assert listed.status_code == unlisted.status_code == 200


def test_removed_email_no_longer_gets_a_code(client: Client, allowed: str) -> None:
    request_code(client, allowed)  # creates the user
    mail.outbox.clear()
    AllowedEmail.objects.all().delete()
    request_code(Client(), allowed)
    assert mail.outbox == []


def test_correct_code_signs_in(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    confirm(client, sent_code())
    assert "_auth_user_id" in client.session
    assert User.objects.get(email=allowed).has_usable_password() is False


# Criterion 2: expiry and wrong tries.
def test_code_expires_after_ten_minutes(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    code = sent_code()
    with mock.patch("time.time", return_value=time.time() + 11 * 60):
        confirm(client, code)
    assert "_auth_user_id" not in client.session


def test_code_still_works_after_nine_minutes(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    code = sent_code()
    with mock.patch("time.time", return_value=time.time() + 9 * 60):
        confirm(client, code)
    assert "_auth_user_id" in client.session


def test_code_stops_working_after_five_wrong_tries(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    code = sent_code()
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(5):
        confirm(client, wrong)
    confirm(client, code)
    assert "_auth_user_id" not in client.session


def test_four_wrong_tries_then_the_right_code_works(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    code = sent_code()
    wrong = "000000" if code != "000000" else "111111"
    for _ in range(4):
        confirm(client, wrong)
    confirm(client, code)
    assert "_auth_user_id" in client.session


# Criterion 3: the admin needs the authenticator step.
def make_admin() -> tuple[str, str]:
    AllowedEmail.objects.create(email="admin@example.com")
    user = User.objects.create_superuser("admin@example.com", "admin@example.com", None)
    user.set_unusable_password()
    user.save()
    return "admin@example.com", ""


def test_admin_redirects_signed_out_visitors_to_the_code_page(client: Client) -> None:
    response = client.get("/admin/", follow=True)
    assert response.redirect_chain[-1][0].startswith(reverse("account_request_login_code"))


def test_admin_user_without_an_authenticator_must_set_one_up(client: Client) -> None:
    email, _ = make_admin()
    request_code(client, email)
    confirm(client, sent_code())
    response = client.get("/admin/")
    assert response.status_code == 302
    assert response["Location"] == reverse("mfa_activate_totp")


def test_admin_needs_the_authenticator_code_at_sign_in(client: Client) -> None:
    email, _ = make_admin()
    user = User.objects.get(email=email)
    secret = generate_totp_secret()
    TOTP.activate(user, secret)
    RecoveryCodes.activate(user)

    request_code(client, email)
    response = confirm(client, sent_code())
    assert response.redirect_chain[-1][0].startswith(reverse("mfa_authenticate"))
    # Not through yet: the admin refuses.
    assert client.get("/admin/").status_code in (302, 403)
    assert client.get("/admin/").status_code != 200

    response = client.post(reverse("mfa_authenticate"), {"code": totp_now(secret)}, follow=True)
    assert response.status_code == 200
    assert client.get("/admin/").status_code == 200


def test_recovery_code_works_in_place_of_the_authenticator(client: Client) -> None:
    email, _ = make_admin()
    user = User.objects.get(email=email)
    TOTP.activate(user, generate_totp_secret())
    recovery = RecoveryCodes.activate(user)
    code = recovery.get_unused_codes()[0]

    request_code(client, email)
    confirm(client, sent_code())
    client.post(reverse("mfa_authenticate"), {"code": code}, follow=True)
    assert client.get("/admin/").status_code == 200

    # A recovery code works once.
    other = Client()
    mail.outbox.clear()
    request_code(other, email)
    confirm(other, sent_code())
    other.post(reverse("mfa_authenticate"), {"code": code}, follow=True)
    assert other.get("/admin/").status_code != 200


def test_session_without_the_second_step_is_signed_out_of_the_admin(client: Client) -> None:
    email, _ = make_admin()
    user = User.objects.get(email=email)
    TOTP.activate(user, generate_totp_secret())
    client.force_login(user, backend="django.contrib.auth.backends.ModelBackend")
    response = client.get("/admin/")
    assert response.status_code == 302
    assert "_auth_user_id" not in client.session


def test_setting_up_the_authenticator_shows_recovery_codes(client: Client) -> None:
    email, _ = make_admin()
    request_code(client, email)
    confirm(client, sent_code())
    # Changing security settings asks for a fresh code first.
    mail.outbox.clear()
    response = client.get(reverse("mfa_activate_totp"), follow=True)
    assert response.redirect_chain[-1][0].startswith(
        reverse("account_request_reauthentication_code")
    )
    client.post(reverse("account_request_reauthentication_code"), {"recipient": email}, follow=True)
    client.post(
        reverse("account_confirm_reauthentication_code"), {"code": sent_code()}, follow=True
    )
    page = client.get(reverse("mfa_activate_totp"))
    assert page.status_code == 200
    secret = client.session["mfa.totp.secret"]
    response = client.post(reverse("mfa_activate_totp"), {"code": totp_now(secret)}, follow=True)
    body = response.content.decode()
    assert response.redirect_chain
    assert re.search(r"\b\d{8}\b", body), body
    # Setting up leaves a working authenticator and recovery codes behind.
    user = User.objects.get(email=email)
    assert Authenticator.objects.filter(user=user, type="totp").exists()
    assert Authenticator.objects.filter(user=user, type="recovery_codes").exists()


# Criterion 4: allowed emails are managed in the admin.
def test_allowed_emails_can_be_added_and_removed_in_the_admin(client: Client) -> None:
    email, _ = make_admin()
    user = User.objects.get(email=email)
    TOTP.activate(user, generate_totp_secret())
    request_code(client, email)
    confirm(client, sent_code())
    secret_row = Authenticator.objects.get(user=user, type="totp")
    client.post(
        reverse("mfa_authenticate"),
        {"code": totp_now(secret_row.data["secret"])},
        follow=True,
    )
    add = client.post(
        reverse("admin:accounts_allowedemail_add"), {"email": "New@Example.com"}, follow=True
    )
    assert add.status_code == 200
    assert AllowedEmail.objects.filter(email="new@example.com").exists()
    row = AllowedEmail.objects.get(email="new@example.com")
    client.post(
        reverse("admin:accounts_allowedemail_delete", args=[row.pk]), {"post": "yes"}, follow=True
    )
    assert not AllowedEmail.objects.filter(email="new@example.com").exists()


def test_the_same_email_cannot_be_listed_twice() -> None:
    AllowedEmail.objects.create(email="a@example.com")
    with pytest.raises(Exception):  # noqa: B017
        AllowedEmail.objects.create(email="A@example.com")


# Criterion 5: email destination by mode.
ROOT = Path(__file__).resolve().parent.parent
PRODUCTION_ENV = {
    "DJANGO_SECRET_KEY": "x",
    "DATABASE_URL": "postgres://u:p@localhost/db",
    "ALLOWED_HOSTS": "example.com",
    "ANTHROPIC_API_KEY": "k",
    "ANTHROPIC_MODEL": "m",
    "RESEND_API_KEY": "resend-key-for-test",
}


def email_settings(env: dict[str, str]) -> dict[str, object]:
    code = (
        "import json, config.settings as s;"
        "print(json.dumps({k: getattr(s, k, None) for k in "
        "('EMAIL_BACKEND','EMAIL_HOST','EMAIL_HOST_PASSWORD')}))"
    )
    clean = {"PATH": os.environ["PATH"], "ENV_FILE": str(ROOT / "no-such-env-file")}
    out = subprocess.run(
        [sys.executable, "-c", code],
        cwd=ROOT,
        env={**clean, **env},
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(out.stdout)


def test_development_prints_email_to_the_terminal() -> None:
    cfg = email_settings({"DJANGO_ENV": "development"})
    assert str(cfg["EMAIL_BACKEND"]).endswith("console.EmailBackend")


def test_production_sends_through_resend() -> None:
    cfg = email_settings({"DJANGO_ENV": "production", **PRODUCTION_ENV})
    assert str(cfg["EMAIL_BACKEND"]).endswith("smtp.EmailBackend")
    assert cfg["EMAIL_HOST"] == "smtp.resend.com"
    assert cfg["EMAIL_HOST_PASSWORD"] == "resend-key-for-test"


# Criterion 6: placeholder name, noindex, no "LinkedIn".
def test_sign_in_pages_use_the_placeholder_name_and_noindex(client: Client, allowed: str) -> None:
    pages = [client.get(reverse("account_request_login_code"))]
    pages.append(request_code(client, allowed))
    for response in pages:
        body = response.content.decode()
        assert "Profile Benchmark" in body
        assert '<meta name="robots" content="noindex, nofollow">' in body
        assert "linkedin" not in body.lower()
        assert "noindex" in response["X-Robots-Tag"]


def test_the_email_uses_the_placeholder_name(client: Client, allowed: str) -> None:
    request_code(client, allowed)
    message = mail.outbox[0]
    assert "Profile Benchmark" in str(message.subject) + message.body
    assert "linkedin" not in (str(message.subject) + message.body).lower()


def test_nobody_can_sign_up_or_use_a_password(client: Client) -> None:
    assert client.get("/accounts/signup/").status_code == 404
    assert client.get("/accounts/password/reset/").status_code == 404
    assert client.get("/accounts/login/").status_code == 302
