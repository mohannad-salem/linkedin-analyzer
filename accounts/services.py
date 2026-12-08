"""Who may sign in (D-013, D-031)."""

from allauth.account.models import EmailAddress
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AbstractBaseUser
from django.db import transaction

from accounts.models import AllowedEmail, normalize_email


def is_allowed(email: str) -> bool:
    return AllowedEmail.objects.filter(email__iexact=normalize_email(email)).exists()


def get_or_create_user_for_allowed_email(email: str) -> AbstractBaseUser | None:
    """Return the active user for an allowed email, creating it on first request.

    Returns None when the email isn't on the allowed list or its user is switched off.
    Users never get a password: the emailed code is the only way in.
    """
    email = normalize_email(email)
    if not is_allowed(email):
        return None
    User = get_user_model()
    with transaction.atomic():
        user = User.objects.filter(email__iexact=email).order_by("pk").first()
        if user is None:
            user = User(username=email, email=email)
            user.set_unusable_password()
            user.save()
        # allauth finds the user and sends reauthentication codes through this record.
        EmailAddress.objects.get_or_create(
            user=user, email=email, defaults={"primary": True, "verified": True}
        )
    return user if user.is_active else None
